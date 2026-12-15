            key, intensity = state
            registered = self.transforms.get(key)
            if registered is None:
                return

            transform, supports_intensity = registered

            me = message.guild.me
            if me is None:
                return
            permissions = channel.permissions_for(me)
            if not permissions.manage_messages or not parent.permissions_for(me).manage_webhooks:
                log.warning("Missing permissions in channel %s", channel.id)
                return

            try:
                result = (
                    transform(message.content, intensity)
                    if supports_intensity
                    else transform(message.content)
                )
            except Exception:
                log.exception("Speech transformer failed")
                return

            if result == message.content or not result or len(result) > 2000:
                return

            # A second event might already have processed this message.
            try:
                current = await channel.fetch_message(message.id)
            except discord.HTTPException:
                return
            if current.content != message.content:
                return

            files = []
            sent = None
            try:
                for attachment in message.attachments:
                    files.append(await attachment.to_file(use_cached=True))
                hook = await self.get_webhook(parent)
                options = {"thread": thread} if thread else {}
                if files:
                    options["files"] = files
                sent = await hook.send(
                    result,
                    username=message.author.display_name[:80],
                    avatar_url=str(message.author.display_avatar.url),
                    allowed_mentions=discord.AllowedMentions.none(),
                    wait=True,
                    **options,
                )
                await message.delete()
            except discord.HTTPException:
                # Preserve the original on a failed repost; undo duplicates
                # if the repost succeeded but deleting the original failed.
                if sent is not None:
                    try:
                        await sent.delete()
                    except discord.HTTPException:
                        log.exception("Could not remove duplicate webhook message")
                self.webhooks.pop(parent.id, None)
                log.exception("Could not rewrite message %s", message.id)
            finally:
                for file in files:
                    file.close()

bot = SpeechBot()

@bot.tree.command(name="unlock", description="Remove a member's speech lock")
@app_commands.guild_only()
async def unlock(interaction: discord.Interaction, member: discord.Member):
    guild = interaction.guild
    removed = bot.db.remove(guild.id, member.id)
    await interaction.response.send_message(
        f"**{member.display_name}** has been unlocked." if removed else "That member is not locked.",
        allowed_mentions=discord.AllowedMentions.none(),
    )

@bot.tree.error
async def command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CheckFailure):
        reply = "You do not have permission to use this command."
    else:
        log.error("Command failed", exc_info=(type(error), error, error.__traceback__))
        reply = "An error occurred. Check the bot logs."
    if interaction.response.is_done():
        await interaction.followup.send(reply, ephemeral=True)
    else:
        await interaction.response.send_message(reply, ephemeral=True)

if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("Set DISCORD_TOKEN in your .env file.")
    bot.run(token)
