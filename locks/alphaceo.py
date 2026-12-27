
import random
import re

LIMIT = 2000

PROTECTED = re.compile(
    r"(```[\s\S]*?```|`[^`]*`|https?://[^\s<>]+|"
    r"<(?:@!?\d+|@&\d+|#\d+|a?:\w+:\d+|t:\d+(?::\w)?|/[^>]+:\d+)>|"
    r"@everyone|@here)",
    re.IGNORECASE
)


LEVEL_1 = (
    "*adjusts tie*",
    "don't waste my time.",
    "interesting.",
    "*raises eyebrow*",
    "i don't repeat myself.",
    "you're testing my patience.",
    "*loosens tie*",
    "how amusing.",
    "*smirks*",
    "look at me.",
    "time is money.",
    "back to business.",
    "stay focused.",
    "*checks watch*",
    "how predictable.",
    "very well.",
    "*crosses arms*",
    "noted.",
    "you have my attention.",
    "*sighs impatiently*",
)


LEVEL_2 = (
    "*runs hand through perfectly tousled hair*",
    "*chuckles darkly*",
    "you're quite bold.",
    "careful, sweetheart.",
    "*jaw clenches*",
    "nobody speaks to me like that.",
    "*takes off expensive suit jacket*",
    "you're playing a dangerous game.",
    "*leans against the doorway*",
    "don't mistake my kindness for weakness.",
    "*stares with piercing grey eyes*",
    "you're lucky i find you amusing.",
    "the grind never stops.",
    "another day another million.",
    "*adjusts rolex*",
    "*sips expensive espresso*",
    "*his expression hardens*",
    "i'll have my secretary handle that.",
    "you wouldn't understand my lifestyle.",
    "*lets out a deep sigh*",
    "*his eyes narrow*",
    "how intriguing.",
    "*smiles mysteriously*",
    "i have a reputation to maintain.",
    "*steps out of private jet*",
)


LEVEL_3 = (
    "*growls under his breath*",
    "my inner wolf is getting restless.",
    "*eyes darken*",
    "you're testing the wrong man, princess.",
    "*lets out a low, dangerous chuckle*",
    "my wolf doesn't approve.",
    "*flexes muscular jaw*",
    "you're making it difficult to remain professional.",
    "*towering 6'7 frame*",
    "nobody challenges the alpha.",
    "*his expensive cologne fills the room*",
    "i'm not like other men.",
    "*his voice drops an octave*",
    "careful. my patience has limits.",
    "you're thinking like an employee.",
    "that's a poor man's mentality.",
    "the wolf doesn't follow the sheep. 🐺",
    "my competitors are sleeping.",
    "that's why i'm the CEO.",
    "i see potential in you, intern.",
    "my presence increases shareholder value.",
    "that's not very alpha of you.",
    "*his icy grey orbs narrow*",
    "*his muscles tense beneath his suit*",
    "my wolf senses weakness.",
    "*growls in financial independence*",
    "you wouldn't understand the burden of being alpha.",
    "*his mysterious past haunts him*",
    "i don't take orders. i give them.",
    "the alpha has spoken.",
    "*stares into the distance broodingly*",
    "*his secretary watches nervously*",
    "another successful acquisition.",
    "i smell financial incompetence.",
    "*his inner wolf stirs*",
)


LEVEL_4 = (
    "*growls possessively in billionaire*",
    "MY INNER WOLF IS RESTLESS.",
    "*his icy blue orbs turn pitch black*",
    "*clenches perfectly sculpted 12-pack*",
    "*his jawline sharpens dangerously*",
    "*his 7'2 frame towers over everyone*",
    "don't awaken the beast within me, sweetheart.",
    "*his wolf paces impatiently*",
    "*rips expensive italian suit with sheer muscularity*",
    "*lets out a dangerously attractive growl*",
    "nobody has ever made me feel this way.",
    "*his billion-dollar watch trembles with rage*",
    "*his alpha pheromones fill the boardroom*",
    "*smirks in generational wealth*",
    "my wolf demands attention.",
    "*his secretary gasps at his intimidating aura*",
    "Y/N... you're different from the others.",
    "ATTENTION, EMPLOYEES.",
    "KNOW YOUR PLACE, INTERN.",
    "another day another million. 💸",
    "*calls personal assistant*",
    "SILENCE, SHAREHOLDERS.",
    "THE ALPHA HAS SPOKEN. 🐺",
    "i could buy this entire establishment.",
    "*signs multimillion-dollar contract*",
    "DO NOT QUESTION MY AUTHORITY.",
    "*his wolf senses betrayal*",
    "*his tragic past resurfaces*",
    "*his muscular arms flex beneath his suit*",
    "*growls in fluent italian*",
    "*his icy orbs soften momentarily*",
    "I DON'T CLOCK IN. I OWN THE CLOCK.",
    "*his secretary cancels every meeting*",
    "*his alpha instincts intensify*",
    "YOU HAVE BEEN DEMOTED.",
    "*his jaw clenches with suppressed emotion*",
    "*his billionaire aura intensifies*",
    "i haven't smiled since the incident.",
    "*his inner wolf howls impatiently*",
    "YOU ARE TESTING THE ALPHA. 🐺",
    "*his expensive cologne becomes overwhelming*",
    "*his designer suit struggles to contain his muscles*",
    "Y/N... why are you making me feel things?",
    "*stares broodingly from his penthouse*",
    "*his mafia connections become increasingly relevant*",
)


LEVEL_5 = (
    "*GROWLS IN 47 DIFFERENT OCTAVES*",
    "MY WOLF. MY EMPIRE. MY DESTINY.",
    "*his orbs cycle through all seven colors of the rainbow*",
    "*his 9'7 frame casts a shadow over the entire city*",
    "AWOOOOOOOOOOOOOO 🐺🌕",
    "*his 32-pack flexes through his tailored italian suit*",
    "*his jawline slices through the atmosphere*",
    "Y/N... WHAT HAVE YOU DONE TO ME?!",
    "*his inner wolf begins scratching at his ribcage*",
    "*his alpha aura causes the stock market to crash*",
    "THE BEAST WITHIN ME CANNOT BE CONTAINED.",
    "*his secretary faints from his overwhelming masculinity*",
    "*his designer shirt explodes from sheer testosterone*",
    "*his icy crimson emerald blue orbs darken*",
    "I HAVE NEVER FELT AN EMOTION BEFORE.",
    "*growls in fluent italian*",
    "*his wolf purchases another multinational corporation*",
    "*his tragic childhood flashes before his eyes*",
    "MY FATHER NEVER LOVED ME, Y/N.",
    "*his singular tear costs $4 million*",
    "*his jaw clenches so hard the building shakes*",
    "I AM THE ALPHA OF ALL ALPHAS.",
    "*his mysterious mafia connections intensify*",
    "*his 97 brothers sense a disturbance in the pack*",
    "*his inner wolf files for bankruptcy*",
    "*his muscular muscles flex muscularly*",
    "SILENCE. THE CEO IS SPEAKING. 🐺🐺🐺",
    "*slams fist on mahogany desk*",
    "*aggressively acquires another company*",
    "I AM NOT IN THE MARKET. I AM THE MARKET.",
    "📈📈📈 STOCKS ONLY GO UP 📈📈📈",
    "MY NET WORTH IS YOUR NATIONAL DEBT.",
    "*throws briefcase across boardroom*",
    "CANCEL ALL MY MEETINGS.",
    "SECRETARY!!! GET IN HERE!!!",
    "YOU ARE ALL REPLACEABLE ASSETS.",
    "*adjusts $500,000 diamond rolex*",
    "NEVER INTERRUPT THE ALPHA.",
    "MY BLOOD TYPE IS CAPITALISM.",
    "*howls at the stock market*",
    "I CAN SMELL YOUR NEGATIVE CASH FLOW.",
    "I WAS BORN IN A BOARDROOM.",
    "MY FIRST WORD WAS ACQUISITION.",
    "*buys another private jet out of boredom*",
    "THIS IS WHY YOU WILL NEVER BE CEO.",
    "I DON'T BREATHE AIR. I BREATHE REVENUE.",
    "*aggressively signs termination papers*",
    "THE WOLF OF WALL STREET FEARS ME.",
    "YOUR ENTIRE BLOODLINE IS ON MY PAYROLL.",
    "*growls in billionaire*",
    "WHO AUTHORIZED YOU TO SPEAK???",
    "MY MORNING ROUTINE GENERATES GDP.",
    "*asserts corporate dominance*",
    "I JUST MADE ANOTHER MILLION TYPING THIS.",
    "🐺💸📈🐺💸📈🐺",
    "THE ECONOMY REVOLVES AROUND ME.",
    "*checks net worth for the 47th time*",
    "I OWN THE BUILDING YOU ARE BREATHING IN.",
    "MY TESTOSTERONE IS TAX DEDUCTIBLE.",
    "*begins emergency shareholder meeting*",
    "YOU HAVE BEEN ACQUIRED.",
    "*violently opens spreadsheet*",
    "THE ALPHA NEVER CLOCKS OUT.",
    "*howls in financial independence*",
    "I OUTSOURCE MY EMOTIONS.",
    "I HAVE MONETIZED MY EXISTENCE.",
    "AWOOOOOOO THE QUARTERLY PROFITS ARE IN. 🐺📈💸",
    "*his wolf demands an emergency board meeting*",
    "*his 64-pack flexes in alphabetical order*",
    "Y/N... YOU'VE AWAKENED SOMETHING INSIDE ME.",
    "*his muscular eyebrows flex aggressively*",
    "*his alpha aura reaches a neighboring continent*",
    "*his mafia uncle arrives in a helicopter*",
    "*his wolf takes control of the company*",
    "*his 14-foot shadow consumes the boardroom*",
    "I HAVEN'T SMILED SINCE 1847.",
    "*his tragic backstory gets another chapter*",
    "*his tears evaporate from sheer masculinity*",
    "MY WOLF DOES NOT UNDERSTAND TAXES.",
    "*his secretary resigns for the seventh time*",
    "*his emotional walls become a gated community*",
    "*his jawline receives its own zip code*",
    "Y/N... YOU ARE MY ONLY WEAKNESS.",
    "*his inner wolf commits to a hostile takeover*",
    "*his orbs darken to an impossible shade of darkness*",
    "*his alpha ancestors howl approvingly*",
    "I AM NOT A MAN. I AM A MULTINATIONAL CORPORATION.",
    "*his muscles file their own tax returns*",
    "*his wolf growls in cursive*",
    "*his billionaire aura violates the laws of physics*",
)


def transform(text, intensity=3):

    level = max(1, min(5, int(intensity)))

    if not text.strip() or len(text) >= LIMIT:
        return text

    parts = PROTECTED.split(text)

    if not any(
        re.search(r"\w", parts[i])
        for i in range(0, len(parts), 2)
    ):
        return text

    remaining = LIMIT - len(text)

    used = set()

    def choose_phrase():

        if level == 1:
            pool = LEVEL_1

        elif level == 2:
            pool = LEVEL_1 + LEVEL_2 * 3

        elif level == 3:
            pool = LEVEL_2 + LEVEL_3 * 3

        elif level == 4:
            pool = LEVEL_3 + LEVEL_4 * 4

        else:
            pool = LEVEL_3 + LEVEL_4 * 2 + LEVEL_5 * 6

        available = [
            phrase
            for phrase in pool
            if phrase not in used
        ]

        if not available:
            used.clear()
            available = list(pool)

        phrase = random.choice(available)

        used.add(phrase)

        return phrase

    def burst(count):

        nonlocal remaining

        chosen = []

        for _ in range(count):

            phrase = choose_phrase()

            cost = len(phrase) + 1

            if cost <= remaining:

                chosen.append(phrase)

                remaining -= cost

        return " ".join(chosen)

    # Random capitalization at higher intensities.
    # URLs, mentions and code blocks are protected.

    if level >= 4:

        chance = 0.12 if level == 4 else 0.35

        for i in range(0, len(parts), 2):

            parts[i] = re.sub(
                r"[a-zA-Z]+",
                lambda match: (
                    match.group().upper()
                    if random.random() < chance
                    else match.group()
                ),
                parts[i]
            )

    # Find spaces between original words.

    candidates = [
        (i, match.start())

        for i in range(0, len(parts), 2)

        for match in re.finditer(
            r"(?<=\S)[ \t]+(?=\S)",
            parts[i]
        )
    ]

    insertions = []

    # Insert random phrases throughout messages.

    if level >= 3:

        if level == 3:

            position = random.randint(1, 3)

        else:

            position = 0

        while position < len(candidates):

            i, offset = candidates[position]

            if level == 3:

                count = 1
                step = random.randint(4, 7)

            elif level == 4:

                count = random.randint(1, 2)
                step = random.randint(2, 3)

            else:

                count = random.randint(1, 3)
                step = random.randint(1, 2)

            addition = burst(count)

            if addition:

                insertions.append(
                    (i, offset, " " + addition)
                )

            position += step

    # Apply insertions backwards to preserve positions.

    for i, offset, addition in reversed(insertions):

        parts[i] = (
            parts[i][:offset]
            + addition
            + parts[i][offset:]
        )

    result = "".join(parts)

    prefix = ""
    suffix = ""

    if level == 1:

        suffix = burst(1)

    elif level == 2:

        prefix = burst(random.randint(0, 1))
        suffix = burst(random.randint(1, 2))

    elif level == 3:

        prefix = burst(random.randint(1, 2))
        suffix = burst(random.randint(2, 3))

    elif level == 4:

        prefix = burst(random.randint(2, 3))
        suffix = burst(random.randint(3, 5))

    else:

        prefix = burst(random.randint(3, 5))
        suffix = burst(random.randint(6, 10))

    if prefix:

        result = prefix + " " + result

    if suffix:

        result += " " + suffix

    return result if len(result) <= LIMIT else text


async def setup(bot):

    bot.register_lock(
        key="alphaceo",
        name="alphaceo",
        description="a true leader never follows.",
        transform=transform,
        supports_intensity=True
    )
