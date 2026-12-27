import inspect
import asyncio
import logging
import os
import pkgutil

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

import locks
from database import LockDatabase

load_dotenv()

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("speech-locks")

WEBHOOK_NAME = "Speech Lock Relay"


class SpeechBot(commands.Bot):

    def __init__(self):

        intents = discord.Intents.default()
        intents.message_content = True

        super().__init__(
            command_prefix="!",
            intents=intents,
            allowed_mentions=discord.AllowedMentions.none(),
        )

        self.db = LockDatabase()
        self.transforms = {}
        self.webhooks = {}
        self.channel_locks = {}

    async def setup_hook(self):

        for module in pkgutil.iter_modules(locks.__path__):

            if not module.name.startswith("_"):

                await self.load_extension(
                    f"locks.{module.name}"
                )

        guild_id = os.getenv("TEST_GUILD_ID")

        if guild_id:

            guild = discord.Object(id=int(guild_id))

            self.tree.copy_global_to(guild=guild)

            synced = await self.tree.sync(guild=guild)

        else:

            synced = await self.tree.sync()

        log.info("Synced %d commands", len(synced))

    def register_lock(
        self,
        key,
        name,
        description,
        transform,
        supports_intensity=False
    ):

        if key in self.transforms:

            raise ValueError(f"Duplicate lock: {key}")

        self.transforms[key] = (
            transform,
            supports_intensity
        )

        async def activate(
            interaction,
            member,
            intensity=3
        ):

            if member.bot:

                await interaction.response.send_message(
                    "You cannot lock a bot.",
                    ephemeral=True
                )

                return

            if not 1 <= intensity <= 5:

                await interaction.response.send_message(
                    "Choose an intensity from 1 to 5.",
                    ephemeral=True
                )

                return

            self.db.set(
                interaction.guild_id,
                member.id,
                key,
                intensity
            )

            display = discord.utils.escape_markdown(
                member.display_name
            )

            level = (
                f" (intensity {intensity}/5)"
                if supports_intensity
                else ""
            )

            await interaction.response.send_message(
                f"**{display}** now has the **{key} lock**{level}.",
                allowed_mentions=discord.AllowedMentions.none()
            )

        if supports_intensity:

            @app_commands.command(
                name=name,
                description=description
            )
            @app_commands.guild_only()
            @app_commands.describe(
                member="The member to lock",
                intensity="Choose how intense the transformation is"
            )
            @app_commands.choices(intensity=[
                app_commands.Choice(
                    name="1 - Subtle",
                    value=1
                ),
                app_commands.Choice(
                    name="2 - Cute",
                    value=2
                ),
                app_commands.Choice(
                    name="3 - UwUified",
                    value=3
                ),
                app_commands.Choice(
                    name="4 - Unbearable",
                    value=4
                ),
                app_commands.Choice(
                    name="5 - Absolutely deranged",
                    value=5
                ),
            ])
            async def apply_level(
                interaction: discord.Interaction,
                member: discord.Member,
                intensity: int = 3
            ):

                await activate(
                    interaction,
                    member,
                    intensity
                )

            self.tree.add_command(apply_level)

        else:

            @app_commands.command(
                name=name,
                description=description
            )
            @app_commands.guild_only()
            async def apply_basic(
                interaction: discord.Interaction,
                member: discord.Member
            ):

                await activate(
                    interaction,
                    member
                )

            self.tree.add_command(apply_basic)

    async def get_webhook(self, channel):

        hook = self.webhooks.get(channel.id)

        if hook is not None:

            return hook

        for hook in await channel.webhooks():

            if hook.name == WEBHOOK_NAME and hook.user and (
                hook.user.id == self.user.id
                and hook.token
                and hook.type == discord.WebhookType.incoming
            ):

                self.webhooks[channel.id] = hook

                return hook

        hook = await channel.create_webhook(
            name=WEBHOOK_NAME
        )

        self.webhooks[channel.id] = hook

        return hook

    async def on_ready(self):

        log.info("Online as %s", self.user)

    async def on_message(self, message):

        await self.rewrite_message(message)

    async def on_message_edit(self, before, after):

        if before.content != after.content:

            await self.rewrite_message(after)

    async def rewrite_message(self, message):

        if (
            not message.guild
            or message.author.bot
            or message.webhook_id
            or not message.content
            or message.stickers
            or message.poll
            or message.type not in (
                discord.MessageType.default,
                discord.MessageType.reply
            )
        ):

            return

        channel = message.channel

        thread = (
            channel
            if isinstance(channel, discord.Thread)
            else None
        )

        parent = thread.parent if thread else channel

        if not isinstance(parent, discord.TextChannel):

            return

        guild_id = message.guild.id

        user_id = message.author.id

        if not self.db.get(guild_id, user_id):

            return

        mutex = self.channel_locks.setdefault(
            parent.id,
            asyncio.Lock()
        )

        async with mutex:

            state = self.db.get(guild_id, user_id)

            if state is None:

                return

            key, intensity = state

            registered = self.transforms.get(key)

            if registered is None:

                return

            transform, supports_intensity = registered

            me = message.guild.me

            if me is None:

                return

            permissions = channel.permissions_for(me)

            if (
                not permissions.manage_messages
                or not parent.permissions_for(me).manage_webhooks
            ):

                log.warning(
                    "Missing permissions in channel %s",
                    channel.id
                )

                           return

            try:

                result = (
                    transform(message.content, intensity)
                    if supports_intensity
                    else transform(message.content)
                )

                if inspect.isawaitable(result):
                    result = await result

            except Exception:

                log.exception("Speech transformer failed")

                return

            if (
                result == message.content
                or not result
                or len(result) > 2000
            ):

                return

            try:

                current = await channel.fetch_message(
                    message.id
                )

            except discord.HTTPException:

                return

            if current.content != message.content:

                return

            files = []

            sent = None

            try:

                for attachment in message.attachments:

                    files.append(
                        await attachment.to_file(
                            use_cached=True
                        )
                    )

                hook = await self.get_webhook(parent)

                options = (
                    {"thread": thread}
                    if thread
                    else {}
                )

                if files:

                    options["files"] = files

                sent = await hook.send(
                    result,
                    username=message.author.display_name[:80],
                    avatar_url=str(
                        message.author.display_avatar.url
                    ),
                    allowed_mentions=discord.AllowedMentions.none(),
                    wait=True,
                    **options
                )

                await message.delete()

            except discord.HTTPException:

                if sent is not None:

                    try:

                        await sent.delete()

                    except discord.HTTPException:

                        log.exception(
                            "Could not remove duplicate webhook message"
                        )

                self.webhooks.pop(parent.id, None)

                log.exception(
                    "Could not rewrite message %s",
                    message.id
                )

            finally:

                for file in files:

                    file.close()


bot = SpeechBot()


@bot.tree.command(
    name="unlock",
    description="Remove a member's speech lock"
)
@app_commands.guild_only()
async def unlock(
    interaction: discord.Interaction,
    member: discord.Member
):

    guild = interaction.guild

    removed = bot.db.remove(
        guild.id,
        member.id
    )

    await interaction.response.send_message(
        f"**{member.display_name}** has been unlocked."
        if removed
        else "That member is not locked.",
        allowed_mentions=discord.AllowedMentions.none()
    )


@bot.tree.error
async def command_error(
    interaction: discord.Interaction,
    error: app_commands.AppCommandError
):

    if isinstance(error, app_commands.CheckFailure):

        reply = "You do not have permission to use this command."

    else:

        log.error(
            "Command failed",
            exc_info=(
                type(error),
                error,
                error.__traceback__
            )
        )

        reply = "An error occurred. Check the bot logs."

    if interaction.response.is_done():

        await interaction.followup.send(
            reply,
            ephemeral=True
        )

    else:

        await interaction.response.send_message(
            reply,
            ephemeral=True
        )


if __name__ == "__main__":

    token = os.getenv("DISCORD_TOKEN")

    if not token:

        raise RuntimeError(
            "Set DISCORD_TOKEN in your .env file."
        )

    bot.run(token)
