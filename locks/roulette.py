import asyncio
import logging
import random
import sqlite3
from contextlib import closing

log = logging.getLogger("speech-roulette")


class RouletteStore:

    def __init__(self, path):

        self.path = path

        with closing(sqlite3.connect(path)) as conn, conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS channel_roulette (
                    guild_id INTEGER NOT NULL,
                    channel_id INTEGER NOT NULL,
                    mode TEXT NOT NULL,
                    remaining INTEGER NOT NULL,
                    role_id INTEGER,
                    PRIMARY KEY (guild_id, channel_id)
                )
            """)

            self.active = {
                (guild_id, channel_id): (
                    mode, remaining, role_id
                )
                for guild_id, channel_id, mode, remaining, role_id
                in conn.execute(
                    "SELECT * FROM channel_roulette"
                )
            }

    def get(self, guild_id, channel_id):

        return self.active.get(
            (guild_id, channel_id)
        )

    def save(
        self,
        guild_id,
        channel_id,
        mode,
        remaining,
        role_id=None
    ):

        with closing(sqlite3.connect(self.path)) as conn, conn:

            conn.execute("""
                INSERT INTO channel_roulette VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(guild_id, channel_id)
                DO UPDATE SET
                    mode = excluded.mode,
                    remaining = excluded.remaining,
                    role_id = excluded.role_id
            """, (
                guild_id,
                channel_id,
                mode,
                remaining,
                role_id
            ))

        self.active[(guild_id, channel_id)] = (
            mode,
            remaining,
            role_id
        )

    def enable(
        self,
        guild_id,
        channel_id,
        mode,
        role_id=None
    ):

        current = self.get(guild_id, channel_id)

        if current and current[0] == mode and current[2] == role_id:

            return False

        self.save(
            guild_id,
            channel_id,
            mode,
            random.randint(10, 40),
            role_id
        )

        return True

    def disable(self, guild_id, channel_id, mode):

        current = self.get(guild_id, channel_id)

        if current is None or current[0] != mode:

            return False

        with closing(sqlite3.connect(self.path)) as conn, conn:

            conn.execute("""
                DELETE FROM channel_roulette
                WHERE guild_id = ? AND channel_id = ?
            """, (
                guild_id,
                channel_id
            ))

        self.active.pop(
            (guild_id, channel_id),
            None
        )

        return True

    def tick(self, guild_id, channel_id):

        current = self.get(guild_id, channel_id)

        if current is None:

            return False

        mode, remaining, role_id = current

        triggered = remaining <= 1

        remaining = (
            random.randint(10, 40)
            if triggered
            else remaining - 1
        )

        self.save(
            guild_id,
            channel_id,
            mode,
            remaining,
            role_id
        )

        return triggered


async def setup(bot):

    import discord
    from discord import app_commands
    from discord.ext import commands

    class Roulette(commands.Cog):

        def __init__(self):

            self.store = RouletteStore(bot.db.path)

        async def configure(
            self,
            interaction,
            mode,
            enabled
        ):

            channel = interaction.channel

            if not isinstance(channel, discord.TextChannel):

                await interaction.response.send_message(
                    "Use roulette in a regular server text channel.",
                    ephemeral=True
                )

                return

            guild_id = interaction.guild_id

            if mode == "freak" and enabled:

                if not interaction.permissions.manage_channels:

                    await interaction.response.send_message(
                        "Manage Channels is required to start Freakify roulette.",
                        ephemeral=True
                    )

                    return

                if not channel.is_nsfw():

                    await interaction.response.send_message(
                        "Freakify roulette requires an age-restricted channel.",
                        ephemeral=True
                    )

                    return

                if channel.permissions_for(
                    interaction.guild.default_role
                ).view_channel:

                    await interaction.response.send_message(
                        "Use a private age-restricted channel reserved for participating adults.",
                        ephemeral=True
                    )

                    return

            if enabled and mode not in bot.transforms:

                await interaction.response.send_message(
                    "That speech lock is not loaded.",
                    ephemeral=True
                )

                return

            await interaction.response.defer()

            label = (
                "Freakify"
                if mode == "freak"
                else "UwUify"
            )

            mutex = bot.channel_locks.setdefault(
                channel.id,
                asyncio.Lock()
            )

            async with mutex:

                if enabled:

                    self.store.enable(
                        guild_id,
                        channel.id,
                        mode
                    )

                    text = (
                        f"**{label} roulette is enabled in this channel.**\n"
                        "One eligible message every 10–40 messages. "
                        "Intensity is randomized."
                    )

                else:

                    removed = self.store.disable(
                        guild_id,
                        channel.id,
                        mode
                    )

                    text = (
                        f"**{label} roulette is disabled.**"
                        if removed
                        else f"{label} roulette is not active here."
                    )

            await interaction.followup.send(
                text,
                allowed_mentions=discord.AllowedMentions.none()
            )

        @app_commands.command(
            name="uwuifyroulette",
            description="Randomly UwUify one message every 10-40 messages"
        )
        @app_commands.guild_only()
        @app_commands.describe(
            enabled="True to start, false to stop"
        )
        async def uwuifyroulette(
            self,
            interaction: discord.Interaction,
            enabled: bool = True
        ):

            await self.configure(
                interaction,
                "uwu",
                enabled
            )

        @app_commands.command(
            name="freakifyroulette",
            description="Randomly Freakify one eligible message every 10-40 messages"
        )
        @app_commands.guild_only()
        @app_commands.describe(
            enabled="True to start, false to stop"
        )
        async def freakifyroulette(
            self,
            interaction: discord.Interaction,
            enabled: bool = True
        ):

            await self.configure(
                interaction,
                "freak",
                enabled
            )

        @commands.Cog.listener("on_message")
        async def roulette_message(self, message):

            if (
                not message.guild
                or not isinstance(
                    message.channel,
                    discord.TextChannel
                )
                or message.author.bot
                or message.webhook_id
                or not message.content.strip()
                or message.stickers
                or message.poll
                or message.type not in (
                    discord.MessageType.default,
                    discord.MessageType.reply
                )
            ):

                return

            channel = message.channel

            guild_id = message.guild.id

            if self.store.get(guild_id, channel.id) is None:

                return

            mutex = bot.channel_locks.setdefault(
                channel.id,
                asyncio.Lock()
            )

            async with mutex:

                state = self.store.get(
                    guild_id,
                    channel.id
                )

                if state is None:

                    return

                mode, remaining, role_id = state

                if bot.db.get(
                    guild_id,
                    message.author.id
                ):

                    return

                if mode == "freak":

                    if (
                        not channel.is_nsfw()
                        or channel.permissions_for(
                            message.guild.default_role
                        ).view_channel
                    ):

                        return

                    # Preserve previous settings until re-enabled.
                    if role_id is not None:

                        roles = getattr(
                            message.author,
                            "roles",
                            ()
                        )

                        if not any(
                            role.id == role_id
                            for role in roles
                        ):

                            return

                me = message.guild.me

                if me is None:

                    return

                permissions = channel.permissions_for(me)

                if not (
                    permissions.manage_messages
                    and permissions.manage_webhooks
                    and permissions.read_message_history
                ):

                    return

                registered = bot.transforms.get(mode)

                if registered is None:

                    return

                if not self.store.tick(
                    guild_id,
                    channel.id
                ):

                    return

                intensity = random.randint(1, 5)

                transform, supports_intensity = registered

                try:

                    result = (
                        transform(message.content, intensity)
                        if supports_intensity
                        else transform(message.content)
                    )

                    if (
                        not result
                        or result == message.content
                        or len(result) > 2000
                    ):

                        return

                    await self.relay(
                        message,
                        result
                    )

                except Exception:

                    log.exception(
                        "Roulette could not rewrite message %s",
                        message.id
                    )

        async def relay(self, message, result):

            channel = message.channel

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

                for attachment in current.attachments:

                    files.append(
                        await attachment.to_file(
                            use_cached=True
                        )
                    )

                hook = await bot.get_webhook(channel)

                options = (
                    {"files": files}
                    if files
                    else {}
                )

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

                await current.delete()

            except discord.HTTPException:

                if sent is not None:

                    try:

                        await sent.delete()

                    except discord.HTTPException:

                        log.exception(
                            "Could not remove duplicate roulette relay"
                        )

                bot.webhooks.pop(
                    channel.id,
                    None
                )

                log.exception("Roulette relay failed")

            finally:

                for file in files:

                    file.close()

    await bot.add_cog(Roulette())
