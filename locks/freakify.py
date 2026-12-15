import random
import re

LIMIT = 2000

PROTECTED = re.compile(
    r"(```[\s\S]*?```|`[^`]*`|https?://[^\s<>]+|"
    r"<(?:@!?\d+|@&\d+|#\d+|a?:\w+:\d+|t:\d+(?::\w)?|/[^>]+:\d+)>|"
    r"@everyone|@here)",
    re.IGNORECASE
)

SUBTLE = (
    "mm",
    "nghh..",
    "hold on fuck...",
    "ahhh",
    "sexy",
    "keep moving",
    "say it again",
    "i-i'm so close",
    "mommy",
    "daddy",
    "it's everywhere",
    "*buzz buzz*",
)

THIRSTY = (
    "nghhh",
    "mmph",
    "mmmh fuck",
    "ahhh~",
    "fuckkk",
    "hnngg",
    "mmm yeah",
    "*moans*",
    "*whimpers*",
    "*gasps*",
    "*breathes heavily*",
    "yeah just like that",
    "keep talking",
    "fuck keep talking",
    "dont stop",
    "say that again",
    "holy fuck",
    "goddamn thats hot",
    "im so fucking horny rn",
    "keep going im listening",
    "fuck i cant concentrate",
    "nghhh my bad",
    "bro im actually so hard",
    "yeah thats doing something",
    "i need to get fucked so bad",
    "fuck im really hard",
    "keep going please",
    "ur really not helping",
    "fuck thats getting to me",
    "im actually losing it just fuck me",
    "can you help me out here?",
    "im trying to behave",
    "im trying to be so good for you",
    "ur being so good for me",
    "good girl",
    "good boy",
    "mm...",
    "mmm~",
    "mmmh~",
    "ahh...",
    "hngh",
    "hnngh~",
    "nghh~",
    "m-mmh",
    "mmph~",
    "ohhh fuck",
    "*sharp inhale*",
    "*quiet gasp*",
    "*gulps*",
    "*breath catches*",
    "*shaky sigh*",
    "*soft whimper*",
    "*exhales shakily*",
    "*stifled moan*",
    "let me grab it",
    "suck me",
    "ride me mommy",
    "open your mouth",
)

FREAKY = (
    "nghhhhhh~",
    "mmmmm fuck",
    "fuckkkkkk",
    "hnngggg",
    "mmm goddamn",
    "god im so horny",
    "im so hot and bothered",
    "that was not helping at all",
    "oh fuck me",
    "fuck im losing focus",
    "yeah yeah keep going",
    "keep talking",
    "holy shit im jerking it",
    "fuck that got me worked up",
    "fuck im such a freak",
    "*sighs heavily*",
    "*whimpers again*",
    "*moans into the void*",
    "*audibly gulps*",
    "*takes a deep breath*",
    "*fans self*",
    "nghhh fuckkk~",
    "fuck me",
    "i'll fuck you so hard",
    "bend over for me rn",
    "nghhhhhhhh fuck keep talking",
    "im so fucking horny i cant think straight",
    "goddamn im actually hard as fuck",
    "fuck dont stop talking",
    "yeah yeah just like that keep going",
    "im losing my fucking mind rn",
    "mmmmm fuck thats hot",
    "*moans uncontrollably*",
    "nghhh fuck i need a minute",
    "i need to get fucked so fucking bad",
    "im genuinely struggling to concentrate",
    "fuckkkk why am i this horny",
    "smh",
    "hnngggg~ fuck",
    "goddamn say that shit again",
    "nghhh~ yeah keep going please",
    "im actually too horny to function",
    "*whimpers desperately*",
    "fuuuck im trying so hard to behave",
    "holy fuck ur not helping",
    "be good for me",
    "*yanks on collar*",   
    "nghhhhhhhh~",
    "h-hnngggghhh",
    "mmmmm~",
    "mmmphhhh~",
    "a-ahhh...",
    "ahhhhhhh~",
    "ngh ngh nghhh",
    "mmmh fuckkkk",
    "hnngh... fuck",
    "ohhhhhh fuck",
    "f-fuckkkk~",
    "nghhhhh... mmm",
    "ah- ahhh~",
    "*lets out a long sigh*",
    "*gasps sharply*",
    "*whimpers again and again*",
    "*audibly inhales*",
    "*breath hitches*",
    "*sharp shaky exhale*",
    "*gulps audibly*",
    "*stifles a gasp*",
    "*lets out a shaky whimper*",
    "*moans again*",
    "*breathing unevenly*",
    "i think i'm gonna cum",
    "oh yeah keep going for daddy",
    "send me nudes",
    "tit pic when?",
    "dick pic when?",
    "moan for me",
    "god you're so good for me mommy",
    "im so hard for you",
    "let's fuck",
    "keep going im almost there",
    "i'm gonna fuck you so hard",
    "fuck me",
    "spread your legs for me",
    "oh yeah just keep going im so close",
    "im leaking so bad",
    "whip me",
    "im gonna cum all over your face",
    "i'm about to cum",
    "flash me",
    "i'll eat you out so good",
    "rub yourself for me",
    "stroke your cock for me",
    "god you make me cum so much",
    "nghhh~ god~ it's everywhere~",
    "swallow it",
    "send me a video i need to cum",
    "i need a blowjob so bad",
    "ill cum down your throat",
    "spread your legs for me",
    "i need you to squirt in my mouth",
    "i know you love it when i fuck you like this",
    "*buzz buzz*",
)


def transform(text, intensity=3):

    level = max(1, min(5, int(intensity)))

    if len(text) > LIMIT:
        return text

    parts = PROTECTED.split(text)

    if not any(
        re.search(r"\w", parts[i])
        for i in range(0, len(parts), 2)
    ):
        return text

    remaining = LIMIT - len(text)

    def burst(pool, count):

        nonlocal remaining

        chosen = []

        for _ in range(count):

            phrase = random.choice(pool)

            cost = len(phrase) + 1

            if cost <= remaining:

                chosen.append(phrase)

                remaining -= cost

        return " ".join(chosen)

    candidates = [
        (i, match.start())

        for i in range(0, len(parts), 2)

        for match in re.finditer(
            r"(?<=\S)[ \t]+(?=\S)",
            parts[i]
        )
    ]

    insertions = []

    if level >= 3:

        position = (
            random.randint(0, 1)
            if level == 5
            else random.randint(1, 3)
        )

        while position < len(candidates):

            i, offset = candidates[position]

            if level == 3:

                pool = THIRSTY

                count = 1

                step = random.randint(5, 8)

            elif level == 4:

                pool = THIRSTY + FREAKY

                count = random.randint(1, 2)

                step = random.randint(2, 4)

            else:

                pool = THIRSTY + FREAKY

                count = random.randint(2, 4)

                step = random.randint(1, 2)

            addition = burst(pool, count)

            if addition:

                insertions.append(
                    (i, offset, " " + addition)
                )

            position += step

    for i, offset, addition in reversed(insertions):

        parts[i] = (
            parts[i][:offset]
            + addition
            + parts[i][offset:]
        )

    result = "".join(parts)

    if level == 1:

        suffix = burst(SUBTLE, 1)

    elif level == 2:

        suffix = burst(
            THIRSTY,
            random.randint(1, 2)
        )

    elif level == 3:

        suffix = burst(
            THIRSTY,
            random.randint(1, 3)
        )

    elif level == 4:

        suffix = burst(
            THIRSTY + FREAKY,
            random.randint(2, 4)
        )

    else:

        prefix = burst(
            FREAKY,
            random.randint(1, 3)
        )

        suffix = burst(
            FREAKY + THIRSTY,
            random.randint(3, 6)
        )

        if prefix:

            result = prefix + " " + result

    if suffix:

        result += " " + suffix

    return result if len(result) <= LIMIT else text


async def setup(bot):

    import discord
    from discord import app_commands

    key = "freak"

    if key in bot.transforms:

        raise ValueError("Duplicate freakify lock")

    bot.transforms[key] = (transform, True)

    pending = set()

    class FreakifyConsent(discord.ui.View):

        def __init__(
            self,
            guild_id,
            member_id,
            intensity
        ):

            super().__init__(timeout=60)

            self.guild_id = guild_id
            self.member_id = member_id
            self.intensity = intensity
            self.message = None
            self.finished = False

        async def interaction_check(
            self,
            interaction
        ):

            if interaction.user.id != self.member_id:

                await interaction.response.send_message(
                    "Only the requested member can answer.",
                    ephemeral=True
                )

                return False

            if self.finished:

                await interaction.response.send_message(
                    "This request has already been answered.",
                    ephemeral=True
                )

                return False

            return True

        def finish(self):

            if self.finished:
                return False

            self.finished = True

            pending.discard(
                (self.guild_id, self.member_id)
            )

            self.stop()

            return True

        @discord.ui.button(
            label="Accept",
            style=discord.ButtonStyle.success
        )
        async def accept(self, interaction, button):

            if not self.finish():

                await interaction.response.send_message(
                    "This request has already been answered.",
                    ephemeral=True
                )

                return

            bot.db.set(
                self.guild_id,
                self.member_id,
                key,
                self.intensity
            )

            await interaction.response.edit_message(
                content=(
                    f"Freakify accepted. Intensity: "
                    f"**{self.intensity}/5**. "
                    "Use /unlock at any time."
                ),
                view=None
            )

        @discord.ui.button(
            label="Decline",
            style=discord.ButtonStyle.secondary
        )
        async def decline(self, interaction, button):

            if not self.finish():

                await interaction.response.send_message(
                    "This request has already been answered.",
                    ephemeral=True
                )

                return

            await interaction.response.edit_message(
                content="Freakify declined.",
                view=None
            )

        async def on_timeout(self):

            if self.finish() and self.message is not None:

                try:

                    await self.message.edit(
                        content="Freakify request expired.",
                        view=None
                    )

                except discord.HTTPException:

                    pass

    @app_commands.command(
        name="freakify",
        description="become hot and desperate."
    )
    @app_commands.guild_only()
    @app_commands.describe(
        member="The member to freakify (requires their acceptance)",
        intensity="Choose an intensity from 1 to 5"
    )
    @app_commands.choices(intensity=[
        app_commands.Choice(
            name="1 - Subtle",
            value=1
        ),
        app_commands.Choice(
            name="2 - Thirsty",
            value=2
        ),
        app_commands.Choice(
            name="3 - Down bad",
            value=3
        ),
        app_commands.Choice(
            name="4 - Freak",
            value=4
        ),
        app_commands.Choice(
            name="5 - Absolutely unhinged",
            value=5
        ),
    ])
    async def freakify(
        interaction: discord.Interaction,
        member: discord.Member,
        intensity: int = 3
    ):

        if member.bot or not 1 <= intensity <= 5:

            await interaction.response.send_message(
                "Choose a human member and an intensity from 1 to 5.",
                ephemeral=True
            )

            return

        guild_id = interaction.guild_id

        if member.id == interaction.user.id:

            bot.db.set(
                guild_id,
                member.id,
                key,
                intensity
            )

            await interaction.response.send_message(
                f"Freakify enabled at intensity **{intensity}/5**. "
                "Use /unlock at any time."
            )

            return

        request_key = (guild_id, member.id)

        if request_key in pending:

            await interaction.response.send_message(
                "That member already has a pending request.",
                ephemeral=True
            )

            return

        pending.add(request_key)

        view = FreakifyConsent(
            guild_id,
            member.id,
            intensity
        )

        try:

            await interaction.response.send_message(
                (
                    f"{member.mention}, accept a Freakify lock "
                    f"at intensity **{intensity}/5**? "
                    "Your messages in supported server text channels will "
                    "be rewritten with suggestive phrases under your name. "
                    "You can remove it using /unlock."
                ),
                view=view,
                allowed_mentions=discord.AllowedMentions(
                    users=[member],
                    roles=False,
                    everyone=False
                )
            )

            view.message = await interaction.original_response()

        except discord.HTTPException:

            view.finish()

            raise

    bot.tree.add_command(freakify)
