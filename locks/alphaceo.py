
import random
import re

from ai import rewrite_alpha


PROTECTED = re.compile(
    r"\x60|https?://|<[^>]+>|@everyone|@here",
    re.IGNORECASE
)


PHRASES = {

    1: (
        "as a CEO",
        "naturally",
        "executive decision",
        "business as usual",
        "alpha mentality",
        "noted",
    ),

    2: (
        "*adjusts tie*",
        "my inner wolf agrees",
        "as the alpha",
        "the board will hear about this",
        "CEO privileges",
        "Y/N, please",
        "*leans back in my leather chair*",
        "another day at the top",
    ),

    3: (
        "*growls in alpha*",
        "*my icy blue orbs narrow*",
        "Y/N, you're distracting me from my empire",
        "my inner wolf is getting restless",
        "*straightens my tailored suit*",
        "this is CEO business",
        "*lets out a deep billionaire chuckle*",
        "the other alphas could never",
        "another executive decision",
        "*checks my billion-dollar portfolio*",
    ),

    4: (
        "*my jaw clenches as my inner wolf takes over*",
        "*the entire boardroom falls silent at my presence*",
        "Y/N, clear my schedule. The alpha has spoken.",
        "*my piercing crimson orbs flash with CEO authority*",
        "*adjusts my custom Armani suit over my muscular frame*",
        "my seven corporations can wait",
        "*growls so intensely my shareholders tremble*",
        "I didn't build this empire to be a beta",
        "*signs another billion-dollar acquisition*",
    ),

    5: (
        "*SLAMS my diamond-encrusted fist onto the mahogany desk*",
        "*my 12-pack flexes beneath my custom billionaire suit*",
        "*the alpha wolf within me HOWLS across Wall Street*",
        "*my heterochromatic orbs glow with hostile takeover energy*",
        "Y/N, cancel every meeting. ALL SEVEN corporations can wait.",
        "*my private helicopter lands outside the boardroom*",
        "*every beta CEO in a 50-mile radius begins trembling*",
        "*growls in generational wealth and quarterly profits*",
        "*my secretary drops the earnings report in absolute shock*",
        "*sips espresso while purchasing a competing corporation*",
        "*my inner wolf acquires controlling shares in the company*",
        "*the stock market halts as my jawline enters the room*",
        "*my designer tie cannot contain this alpha aura*",
        "MY PACK. MY EMPIRE. MY EXECUTIVE DECISION.",
        "*chuckles darkly in tax brackets you cannot comprehend*",
        "*the moon itself bows to my billionaire alpha presence*",
    ),
}


def transform(text, intensity=3):

    if not text.strip():
        return text

    level = max(1, min(5, int(intensity)))

    count = random.randint(*{
        1: (1, 1),
        2: (1, 2),
        3: (2, 3),
        4: (3, 5),
        5: (6, 9),
    }[level])

    pool = PHRASES[level]

    additions = random.sample(
        pool,
        min(count, len(pool))
    )

    output = text

    if level >= 3:

        prefix = additions.pop(0) + " "

        if len(prefix + output) <= 2000:
            output = prefix + output

    for phrase in additions:

        if len(output) + len(phrase) + 1 <= 2000:
            output += " " + phrase

    return output


async def transform_ai(text, intensity=3):

    if not text.strip() or PROTECTED.search(text):
        return transform(text, intensity)

    result = await rewrite_alpha(
        text,
        intensity
    )

    return result or transform(
        text,
        intensity
    )


async def setup(bot):

    bot.register_lock(
        key="alphaceo",
        name="alphaceo",
        description="Become the ultimate alpha CEO. Gemini AI test on yourself.",
        transform=transform_ai,
        supports_intensity=True,
    )
