import random
import re


PROTECTED = re.compile(
    r"(```[\s\S]*?```|`[^`]*`|https?://[^\s<>]+|"
    r"<(?:@!?\d+|@&\d+|#\d+|a?:\w+:\d+|t:\d+(?::\w)?|/[^>]+:\d+)>|"
    r"@[Ee]veryone|@[Hh]ere)"
)

EXPRESSIONS = (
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
    "૮₍ ˃ ⤙ ˂ ₎ა"
)


def uwu_word(word):

    # Random TH replacement
    if random.random() < 0.25:
        word = re.sub(
            r"th",
            lambda m: "D" if m[0][0].isupper() else "d",
            word,
            flags=re.IGNORECASE
        )

    def replace(match):

        letters = match[0]

        if len(letters) == 2:
            y = "Y" if letters.isupper() else "y"
            return letters[0] + y + letters[1]

        return {
            "r": "w",
            "R": "W",
            "l": "w",
            "L": "W",
            "o": "yo",
            "O": "YO"
        }[letters]

    word = re.sub(
        r"[nN][aAeEiIoOuU]|[rRlLoO]",
        replace,
        word
    )

    # Random stuttering
    if len(word) >= 3 and random.random() < 0.06:
        word = word[0] + "-" + word

    # Random word elongation
    if len(word) >= 3 and random.random() < 0.07:
        word += word[-1] * random.randint(2, 4)

    return word


def transform(text):

    parts = PROTECTED.split(text)

    # Transform text without breaking links or mentions
    for i in range(0, len(parts), 2):

        parts[i] = re.sub(
            r"[A-Za-z]+",
            lambda m: uwu_word(m[0]),
            parts[i]
        )

        # Random punctuation
        if random.random() < 0.20:
            parts[i] = re.sub(
                r"!+",
                "!!! ♡",
                parts[i]
            )

    if not any(
        parts[i].strip()
        for i in range(0, len(parts), 2)
    ):
        return text

    base = "".join(parts)

    # Random expressions in the middle of messages
    if random.random() < 0.35:

        candidates = []

        for i in range(0, len(parts), 2):

            for match in re.finditer(
                r"(?<=\S)[ \t]+(?=\S)",
                parts[i]
            ):
                candidates.append((i, match.start()))

        if candidates:

            i, position = random.choice(candidates)

            parts[i] = (
                parts[i][:position]
                + " "
                + random.choice(EXPRESSIONS)
                + parts[i][position:]
            )

    result = "".join(parts)

    # Random expressions at the end
    if random.random() < 0.85:
        result += " " + random.choice(EXPRESSIONS)

    if len(result) <= 2000:
        return result

    if len(base) <= 2000:
        return base

    return text


async def setup(bot):

    bot.register_lock(
        key="uwu",
        name="uwuify",
        description="get uwuified bitch",
        transform=transform
    )
