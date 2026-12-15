import random
import re

LIMIT = 2000

PROTECTED = re.compile(
    r"(```[\s\S]*?```|`[^`]*`|https?://[^\s<>]+|"
    r"<(?:@!?\d+|@&\d+|#\d+|a?:\w+:\d+|t:\d+(?::\w)?|/[^>]+:\d+)>|"
    r"@everyone|@here)",
    re.IGNORECASE
)

WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")

CUTE = (
    "uwu",
    "owo",
    "nya",
    "nya~",
    "nghhh~",
    ">.<",
    "(>w<)",
    "(˶˃ ᵕ ˂˶) .ᐟ.ᐟ",
    "meow",
    "meeeooowww",
    "₍₍⚞(˶ˆᗜˆ˵)⚟⁾⁾",
    "grrrrr",
    "wowie",
    ":3",
    ">:3",
    "mrrp~",
    "hewwo",
    "૮₍ ˶ᵔ ᵕ ᵔ˶ ₎ა",
    "pwease~",
    "*purrs*",
    "*blushes*",
    "teehee",
    "ehehehe~",
    "rawr XD",
    "૮₍ ˃ ⤙ ˂ ₎ა",
    "♡",
    "mew~",
    "hewp",
    "oh nyo~",
    "purr purr~",
    "nyaw~",
    "boop!"
)

CHAOS = (
    "NYAAAAAAAAAAAA~!!! ♡♡♡",
    "UWU OWO UWU OWO!!! (>w<)",
    "MEEEEMEEEEOWWWWWWW!!!",
    "NGHHHHHHHHHHHH~!!!",
    "MRRRRRRRRPPPPPPPPP~!!!",
    "GRRRRRRRRRR!!! >.<",
    "RAWRAWRRAWR XDDDDDD!!!",
    "W-W-WOWIE WOWIE WOWIEEEEEE!!!",
    "₍₍⚞(˶ˆᗜˆ˵)⚟⁾⁾",
    "(˶˃ ᵕ ˂˶) .ᐟ.ᐟ",
    "૮₍ ˃ ⤙ ˂ ₎ა",
    "MEOW MEOW MEEEEEEEOW!!!",
    "NYA NYA NYA NYAAAAAAAA!!!",
    "PWEASEEEEEEEE!!! ♡♡♡♡♡",
    "B-B-B-BWAAAAAA?!?!?!?!?",
    "TEEHEE EHEHEHEHEHEHE!!!",
    "PURR PURR PURRRRRRRRR~!!!",
    "*aggressively kneads the carpet*",
    "*explodes into a million kittens*",
    "*cartwheels into the litter box*",
    "*nuzzles*",
    "*uncontrollably vibrates at maximum velocity*",
    "*emits seventeen consecutive meows*",
    "*starts aggressively pawing at the keyboard*",
    "*hisses in lowercase*",
    "*rolls across the floor at terrifying speeds*",
    "*violently twirls tail*",
    "*dispenses an unreasonable amount of glitter*",
    "*becomes a sentient ball of yarn*",
    "*falls off the bed in slow motion*",
    "*nuzzles aggressively*",
    "*performs an unnecessarily dramatic backflip*",
    "*launches into the ceiling*",
    "*shakes like a wet cat*",
    "*purrs at maximum volume*",
    "*dramatically flops onto the floor*",
    "*sprints around in twelve consecutive circles*",
    "*bats a glass off the counter*",
    "*gets stuck inside a cardboard box*",
    "*dramatically clutches imaginary pearls*",
    "*scurries across the keyboard*",
    "*brushes all the furniture with fluffy paws*",
    "*makes incomprehensible kitten noises*",
    "*becomes an oversized fuzzy pom-pom*",
    "*initiates emergency meowing protocol*",
    "*raises paws in utter bewilderment*",
    "*screeches in fluent UwU*",
    "*teleports into a giant blanket burrito*",
    "*rolls into a pile of plushies*",
    "*unleashes the ultimate wiggle technique*",
    "*attempts to reboot the brain with a boop*",
    "*ascends into the kingdom of sparkles*",
    "*disappears beneath a mountain of cat toys*",
    "HELP MEOW HELP MEOW HELP MEOW!!!",
    "EHEHE~ NYO NYO NYOOOOO!!!",
    "WHEEEEEEEEEEE!!! ♡♡♡",
    "OH NYOOOOOOO!!! ૮₍ ˃ ⤙ ˂ ₎ა",
    "MWAH MWAH MWAHHHH~",
    "BOOP BOOP BOOOOOOOOP!!!",
    "KITTEN MODE ACTIVATED!!!",
    "NYAN NYAN NYAN NYAN NYAN!!!",
    "✧･ﾟ: *✧･ﾟ:* UWUUUUU *:･ﾟ✧*:･ﾟ✧",
    "ฅ(•ㅅ•❀)ฅ MEEEEEOWWWWW~!!!",
    "૮₍ ˶ᵔ ᵕ ᵔ˶ ₎ა EHEHEHEHE!!!"
)

SPECIAL_WORDS = {
    "hello": "hewwo",
    "hi": "hai",
    "yes": "yush",
    "okay": "okie dokie",
    "ok": "okie",
    "stop": "stahp",
    "what": "whawt",
    "why": "whyyy",
    "you": "yuu",
    "please": "pwease",
    "my": "mai",
    "the": "da",
    "really": "weawwy",
    "sorry": "sowwy"
}


def uwu_word(word, level, compact=False, no_nya=False):

    if level >= 4 and not compact and random.random() < 0.45:

        special = SPECIAL_WORDS.get(word.lower())

        if special:
            word = special

    letter_chance = (0.0, 0.22, 0.65, 1.0, 1.0, 1.0)[level]

    nya_chance = (0.0, 0.0, 0.45, 1.0, 1.0, 1.0)[level]

    th_chance = (0.0, 0.0, 0.10, 0.25, 0.5, 0.8)[level]

    if not compact and random.random() < th_chance:

        word = re.sub(
            r"th",
            lambda m: "D" if m[0][0].isupper() else "d",
            word,
            flags=re.IGNORECASE
        )

    def replace(match):

        letters = match[0]

        if len(letters) == 2:

            if no_nya or random.random() >= nya_chance:
                return letters

            y = "Y" if letters.isupper() else "y"

            return letters[0] + y + letters[1]

        if random.random() >= letter_chance:
            return letters

        return letters.translate(
            str.maketrans("rRlL", "wWwW")
        )

    word = re.sub(
        r"[nN][aAeEiIoOuU]|[rRlL]",
        replace,
        word
    )

    if compact:
        return word

    stutter = (
        0.0, 0.0, 0.02, 0.06, 0.24, 0.72
    )[level]

    stretch = (
        0.0, 0.0, 0.02, 0.07, 0.40, 0.88
    )[level]

    if len(word) >= (1 if level == 5 else 3):

        if random.random() < stutter:

            prefix = (
                word[:random.randint(1, 2)]
                if level == 5
                else word[0]
            )

            repeats = (
                random.randint(2, 5)
                if level == 5
                else (2 if level == 4 else 1)
            )

            word = (prefix + "-") * repeats + word

        if random.random() < stretch:

            extra = (
                random.randint(4, 8)
                if level == 5
                else random.randint(2, 5)
            )

            word += word[-1] * extra

    if level == 5 and random.random() < 0.92:

        word = word.upper()

    elif level == 4 and random.random() < 0.15:

        word = word.upper()

    return word


def make_base(
    original,
    level,
    compact=False,
    no_nya=False
):

    parts = original.copy()

    punctuation_chance = (
        0.0, 0.0, 0.05, 0.20, 0.55, 1.0
    )[level]

    for i in range(0, len(parts), 2):

        parts[i] = WORD.sub(
            lambda m: uwu_word(
                m[0],
                level,
                compact,
                no_nya
            ),
            parts[i]
        )

        if not compact and random.random() < punctuation_chance:

            punctuation = (
                (
                    "!!!?!?!?! ♡♡♡",
                    "?!?!?!?!?!",
                    "!!!!!!! ♡"
                )
                if level == 5
                else (
                    "!!! ♡",
                    "!!",
                    "!?"
                )
            )

            parts[i] = re.sub(
                r"[!?]+",
                lambda m: random.choice(punctuation),
                parts[i]
            )

    return parts


def transform(text, intensity=3):

    level = max(1, min(5, int(intensity)))

    original = PROTECTED.split(text)

    if not any(
        WORD.search(original[i])
        for i in range(0, len(original), 2)
    ):

        return text

    parts = make_base(original, level)

    base = "".join(parts)

    if len(base) > LIMIT:

        parts = make_base(
            original,
            level,
            compact=True
        )

        base = "".join(parts)

    if len(base) > LIMIT:

        parts = make_base(
            original,
            level,
            compact=True,
            no_nya=True
        )

        base = "".join(parts)

    if len(base) > LIMIT:
        return text

    remaining = LIMIT - len(base)

    def phrase_burst(pool, count):

        nonlocal remaining

        selected = []

        for _ in range(count):

            phrase = random.choice(pool)

            cost = len(phrase) + 1

            if cost <= remaining:

                selected.append(phrase)

                remaining -= cost

        return " ".join(selected)

    pool = CUTE + CHAOS if level >= 4 else CUTE

    candidates = [
        (i, match.start())

        for i in range(0, len(parts), 2)

        for match in re.finditer(
            r"(?<=\S)[ \t]+(?=\S)",
            parts[i]
        )
    ]

    insertions = []

    # LEVEL 5: MAXIMUM CHAOS
    if level == 5:

        position = random.randint(0, 1)

        while position < len(candidates):

            i, offset = candidates[position]

            burst = phrase_burst(
                CHAOS + CUTE,
                random.randint(3, 5)
            )

            if burst:

                insertions.append(
                    (i, offset, " " + burst)
                )

            position += random.randint(1, 3)

    # LEVEL 4: UNBEARABLE
    elif level == 4:

        position = random.randint(1, 3)

        while position < len(candidates):

            i, offset = candidates[position]

            burst = phrase_burst(
                pool,
                random.randint(1, 2)
            )

            if burst:

                insertions.append(
                    (i, offset, " " + burst)
                )

            position += random.randint(3, 6)

    # LEVEL 3: NORMAL UWU
    elif level == 3 and candidates and random.random() < 0.35:

        i, offset = random.choice(candidates)

        burst = phrase_burst(CUTE, 1)

        if burst:

            insertions.append(
                (i, offset, " " + burst)
            )

    for i, offset, addition in reversed(insertions):

        parts[i] = (
            parts[i][:offset]
            + addition
            + parts[i][offset:]
        )

    result = "".join(parts)

    if level == 5:

        prefix = phrase_burst(
            CHAOS,
            random.randint(2, 4)
        )

        suffix = phrase_burst(
            CHAOS + CUTE,
            random.randint(5, 8)
        )

        if prefix:

            result = prefix + " " + result

        if suffix:

            result += " " + suffix

    elif level == 4:

        suffix = phrase_burst(
            pool,
            random.randint(1, 3)
        )

        if suffix:

            result += " " + suffix

    else:

        chance = (
            0.0,
            0.15,
            0.50,
            0.85
        )[level]

        if result == text or random.random() < chance:

            tiny = (
                (":3", "uwu", "♡")
                if level == 1
                else CUTE
            )

            suffix = phrase_burst(tiny, 1)

            if suffix:

                result += " " + suffix

    return result if len(result) <= LIMIT else base


async def setup(bot):

    bot.register_lock(
        key="uwu",
        name="uwuify",
        description="get uwuified bitch",
        transform=transform,
        supports_intensity=True
    )
