
import os
import asyncio
import inspect
import logging
import importlib
import pkgutil

import discord

from discord import app_commands
from dotenv import load_dotenv
from database import LockDatabase

import locks


load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
TEST_GUILD_ID = os.getenv("TEST_GUILD_ID")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

log = logging.getLogger("SpeechBot")


# ==========================================
# BOT CONFIGURATION
# ==========================================

class SpeechBot(discord.Client):

    def __init__(self):

        intents = discord.Intents.default()

        intents.guilds = True
        intents.members = True
        intents.messages = True
        intents.message_content = True

        super().__init__(intents=intents)

        self.tree = app_commands.CommandTree(self)

        self.db = LockDatabase()

        self.transforms = {}

        self.webhooks = {}

        self.channel_locks = {}

        self.message_handlers = []

    # ======================================
    # STARTUP
    # ======================================

    async def setup_hook(self):

        await self.load_locks()

        self.register_unlock()

        if TEST_GUILD_ID:

            guild = discord.Object(
                id=int(TEST_GUILD_ID)
            )

            self.tree.copy_global_to(guild=guild)

            synced = await self.tree.sync(
                guild=guild
            )

        else:

            synced = await self.tree.sync()

        log.info(
            "Synced %s slash commands",
            len(synced)
        )

    async def on_ready(self):

        log.info(
            "Logged in as %s (%s)",
            self.user,
            self.user.id
        )

        log.info(
            "Loaded speech locks: %s",
            ", ".join(self.transforms.keys())
        )

    # ======================================
    # AUTOMATIC LOCK LOADER
    # ======================================

    async def load_locks(self):

        modules = list(
            pkgutil.iter_modules(locks.__path__)
        )

        modules.sort(
            key=lambda module: (
                module.name == "roulette",
                module.name
            )
        )

        for module in modules:

            if module.name.startswith("_"):
                continue

            try:

                imported = importlib.import_module(
                    f"locks.{module.name}"
                )

                setup = getattr(
                    imported,
                    "setup",
                    None
                )

                if setup is None:
                    continue

                result = setup(self)

                if inspect.isawaitable(result):
                    await result

                log.info(
                    "Loaded locks.%s",
                    module.name
                )

            except Exception:

                log.exception(
                    "Failed to load locks.%s",
                    module.name
                )

    # ======================================
    # OPTIONAL MESSAGE HANDLERS
    # ======================================

    def register_message_handler(self, handler):

        if handler not in self.message_handlers:

            self.message_handlers.append(handler)

    # ======================================
    # REGISTER SPEECH LOCK
    # ======================================

    def register_lock(
        self,
        key,
        name,
        description,
        transform,
        supports_intensity=False
    ):

        self.transforms[key] = (
            transform,
            supports_intensity
        )

        async def activate(
            interaction,
            member,
            intensity=3
        ):

            if interaction.guild is None:

                await interaction.response.send_message(
                    "This command can only be used in a server.",
                    ephemeral=True
                )

                return

            if member.bot:

                await interaction.response.send_message(
                    "You cannot speech-lock a bot.",
                    ephemeral=True
                )

                return

            # AI processing sends messages to Google.
            # During testing, Alpha CEO is self-only.

            if (
                key == "alphaceo"
                and member.id != interaction.user.id
            ):

                await interaction.response.send_message(
                    "AI Alpha CEO is currently self-only during testing.",
                    ephemeral=True
                )

                return

            await interaction.response.defer(
                thinking=True
            )

            try:

                level = max(
                    1,
                    min(5, int(intensity))
                )

                self.db.set(
                    interaction.guild.id,
                    member.id,
                    key,
                    level
                )

                response = (
                    f"{member.mention} is now "
                    f"**{name}** locked."
                )

                if supports_intensity:

                    response += (
                        f"\nIntensity: **{level}/5**"
                    )

                await interaction.followup.send(
                    response,
                    allowed_mentions=discord.AllowedMentions.none()
                )

            except Exception:

                log.exception(
                    "Failed to activate %s",
                    key
                )

                await interaction.followup.send(
                    "Failed to activate the speech lock.",
                    ephemeral=True
                )

        if supports_intensity:

            async def callback(
                interaction: discord.Interaction,
                member: discord.Member,
                intensity: int = 3
            ):

                await activate(
                    interaction,
                    member,
                    intensity
                )

            callback = app_commands.describe(
                member="Choose a member",
                intensity="Choose an intensity from 1 to 5"
            )(callback)

            callback = app_commands.choices(
                intensity=[
                    app_commands.Choice(
                        name="1",
                        value=1
                    ),
                    app_commands.Choice(
                        name="2",
                        value=2
                    ),
                    app_commands.Choice(
                        name="3",
                        value=3
                    ),
                    app_commands.Choice(
                        name="4",
                        value=4
                    ),
                    app_commands.Choice(
                        name="5",
                        value=5
                    ),
                ]
            )(callback)

        else:

            async def callback(
                interaction: discord.Interaction,
                member: discord.Member
            ):

                await activate(
                    interaction,
                    member
                )

            callback = app_commands.describe(
                member="Choose a member"
            )(callback)

        command = app_commands.Command(
            name=name,
            description=description,
            callback=callback
        )

        self.tree.add_command(command)

        log.info(
            "Registered /%s",
            name
        )

    # ======================================
    # UNLOCK COMMAND
    # ======================================

    def register_unlock(self):

        @self.tree.command(
            name="unlock",
            description="Remove a speech lock from a member."
        )

        @app_commands.describe(
            member="Choose a member to unlock"
        )

        async def unlock(
            interaction: discord.Interaction,
            member: discord.Member
        ):

            if interaction.guild is None:

                await interaction.response.send_message(
                    "This command can only be used in a server.",
                    ephemeral=True
                )

                return

            await interaction.response.defer(
                thinking=True
            )

            try:

                existing = self.db.get(
                    interaction.guild.id,
                    member.id
                )

                if not existing:

                    await interaction.followup.send(
                        f"{member.mention} is not speech-locked.",
                        allowed_mentions=discord.AllowedMentions.none()
                    )

                    return

                self.db.remove(
                    interaction.guild.id,
                    member.id
                )

                await interaction.followup.send(
                    f"{member.mention} has been unlocked.",
                    allowed_mentions=discord.AllowedMentions.none()
                )

            except Exception:

                log.exception(
                    "Failed to remove speech lock"
                )

                await interaction.followup.send(
                    "Failed to remove the speech lock.",
                    ephemeral=True
                )

    # ======================================
    # WEBHOOK MANAGEMENT
    # ======================================

    async def get_webhook(self, channel):

        if isinstance(channel, discord.Thread):

            channel = channel.parent

        if channel is None:

            return None

        if not hasattr(channel, "webhooks"):

            return None

        cached = self.webhooks.get(channel.id)

        if cached is not None:

            return cached

        webhooks = await channel.webhooks()

        for webhook in webhooks:

            if (
                webhook.name == "Speech Lock Relay"
                and webhook.user is not None
                and webhook.user.id == self.user.id
                and webhook.token is not None
            ):

                self.webhooks[channel.id] = webhook

                return webhook

        webhook = await channel.create_webhook(
            name="Speech Lock Relay",
            reason="Speech lock message relay"
        )

        self.webhooks[channel.id] = webhook

        return webhook

    # ======================================
    # ASYNC AND SYNC TRANSFORM SUPPORT
    # ======================================

    async def apply_transform(
        self,
        text,
        lock_type,
        intensity=3
    ):

        registered = self.transforms.get(lock_type)

        if registered is None:

            return None

        transform, supports_intensity = registered

        try:

            result = (
                transform(text, intensity)
                if supports_intensity
                else transform(text)
            )

            # Gemini returns an awaitable.
            # Regular locks return strings.

            if inspect.isawaitable(result):

                result = await result

            if not isinstance(result, str):

                return None

            if not result.strip():

                return None

            if len(result) > 2000:

                return None

            return result

        except Exception:

            log.exception(
                "Speech transformer failed: %s",
                lock_type
            )

            return None

    # ======================================
    # MESSAGE REWRITING
    # ======================================

    async def rewrite_message(
        self,
        message,
        lock_type,
        intensity=3
    ):

        if message.guild is None:

            return False

        if message.author.bot:

            return False

        if message.webhook_id is not None:

            return False

        if not message.content.strip():

            return False

        channel = message.channel

        if not isinstance(
            channel,
            (discord.TextChannel, discord.Thread)
        ):

            return False

        permissions = channel.permissions_for(
            message.guild.me
        )

        if not permissions.manage_messages:

            log.warning(
                "Missing Manage Messages in channel %s",
                channel.id
            )

            return False

        webhook_channel = (
            channel.parent
            if isinstance(channel, discord.Thread)
            else channel
        )

        if webhook_channel is None:

            return False

        webhook_permissions = (
            webhook_channel.permissions_for(
                message.guild.me
            )
        )

        if not webhook_permissions.manage_webhooks:

            log.warning(
                "Missing Manage Webhooks in channel %s",
                channel.id
            )

            return False

        mutex = self.channel_locks.setdefault(
            channel.id,
            asyncio.Lock()
        )

        async with mutex:

            result = await self.apply_transform(
                message.content,
                lock_type,
                intensity
            )

            if result is None:

                return False

            if result == message.content:

                return False

            # Preserve attachments.

            async def get_files():

                files = []

                for attachment in message.attachments:

                    files.append(
                        await attachment.to_file(
                            use_cached=True
                        )
                    )

                return files

            async def send_relay():

                webhook = await self.get_webhook(
                    channel
                )

                if webhook is None:

                    return None

                kwargs = {
                    "content": result,
                    "username": message.author.display_name[:80],
                    "avatar_url": str(
                        message.author.display_avatar.url
                    ),
                    "allowed_mentions": (
                        discord.AllowedMentions.none()
                    ),
                    "wait": True,
                }

                if isinstance(
                    channel,
                    discord.Thread
                ):

                    kwargs["thread"] = channel

                if message.attachments:

                    kwargs["files"] = await get_files()

                return await webhook.send(**kwargs)

            try:

                try:

                    relayed = await send_relay()

                except discord.NotFound:

                    self.webhooks.pop(
                        webhook_channel.id,
                        None
                    )

                    relayed = await send_relay()

                if relayed is None:

                    return False

            except discord.Forbidden:

                log.warning(
                    "Webhook permission denied in %s",
                    channel.id
                )

                return False

            except Exception:

                log.exception(
                    "Failed to send transformed message"
                )

                return False

            # Delete the original only after
            # the webhook successfully sends.

            try:

                await message.delete()

            except discord.NotFound:

                pass

            except Exception:

                log.exception(
                    "Failed to delete original message"
                )

                try:

                    await relayed.delete()

                except Exception:

                    pass

                return False

            return True

    # ======================================
    # INCOMING MESSAGES
    # ======================================

    async def on_message(self, message):

        if message.guild is None:

            return

        if message.author.bot:

            return

        if message.webhook_id is not None:

            return

        if not message.content.strip():

            return

        try:

            active_lock = self.db.get(
                message.guild.id,
                message.author.id
            )

            if active_lock:

                lock_type, intensity = active_lock

                await self.rewrite_message(
                    message,
                    lock_type,
                    intensity
                )

                return

            for handler in self.message_handlers:

                result = handler(message)

                if inspect.isawaitable(result):

                    result = await result

                if result:

                    return

        except Exception:

            log.exception(
                "Failed to process incoming message"
            )


# ==========================================
# CREATE BOT
# ==========================================

bot = SpeechBot()


# ==========================================
# SLASH COMMAND ERROR HANDLER
# ==========================================

@bot.tree.error
async def on_app_command_error(
    interaction,
    error
):

    log.error(
        "Slash command error: %s",
        error,
        exc_info=(
            type(error),
            error,
            error.__traceback__
        )
    )

    try:

        if interaction.response.is_done():

            await interaction.followup.send(
                "An error occurred while running this command.",
                ephemeral=True
            )

        else:

            await interaction.response.send_message(
                "An error occurred while running this command.",
                ephemeral=True
            )

    except discord.HTTPException:

        pass


# ==========================================
# RUN BOT
# ==========================================

if __name__ == "__main__":

    if not TOKEN:

        raise RuntimeError(
            "DISCORD_TOKEN environment variable is missing."
        )

    bot.run(
        TOKEN,
        log_handler=None
    )
