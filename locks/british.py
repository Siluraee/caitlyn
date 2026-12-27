
import random
import re

LIMIT = 2000

PROBABILITIES = {
    1: 0.50,
    2: 0.70,
    3: 0.80,
    4: 0.95,
    5: 1.00,
}

PROTECTED = re.compile(
    r"(```[\s\S]*?```|`[^`]*`|https?://[^\s<>]+|"
    r"<(?:@!?\d+|@&\d+|#\d+|a?:\w+:\d+|t:\d+(?::\w)?|/[^>]+:\d+)>|"
    r"@everyone|@here)",
    re.IGNORECASE
)


# ==========================================
# BRITISH VOCABULARY
# ==========================================

REPLACEMENTS = {
    "hello": "ello",
    "hi": "alright mate",
    "hey": "oi",
    "goodbye": "cheerio",
    "bye": "cheerio",
    "dude": "bruv",
    "bro": "mate",
    "buddy": "mate",
    "friend": "mate",
    "friends": "mates",
    "guy": "bloke",
    "guys": "lads",
    "y'all": "you lot",
    "everyone": "the lot of ya",
    "what": "wot",
    "your": "yer",
    "you": "ya",
    "my": "me",
    "mom": "mum",
    "grandma": "nan",
    "nothing": "nowt",
    "something": "summat",
    "isn't it": "innit",
    "isn't": "ain't",
    "license": "loicense",
    "licence": "loicense",
    "bottle": "bo'oh",
    "water": "wa'er",
    "bottle of water": "bo'oh o' wa'er",
    "better": "betta",
    "little": "likkle",
    "trash": "rubbish",
    "garbage": "rubbish",
    "fries": "chips",
    "french fries": "chips",
    "chips": "crisps",
    "apartment": "flat",
    "elevator": "lift",
    "bathroom": "loo",
    "restroom": "loo",
    "money": "quid",
    "dollars": "quid",
    "dollar": "quid",
    "tired": "knackered",
    "exhausted": "absolutely knackered",
    "crazy": "mental",
    "drunk": "pissed",
    "angry": "fuming",
    "candy": "sweets",
    "awesome": "proper brilliant",
    "suspicious": "dodgy",
    "stupid": "daft",
    "very": "bloody",
    "really": "proper",
    "food": "scran",
    "thanks": "cheers",
    "thank you": "cheers mate",
    "sneakers": "trainers",
    "flashlight": "torch",
    "cigarette": "ciggy",
    "police": "coppers",
    "idiot": "numpty",
    "annoying": "doing me head in",
    "disgusting": "mingin",
    "delicious": "proper lush",
    "sandwich": "sarnie",
    "breakfast": "brekkie",
    "cookies": "biscuits",
    "cookie": "biscuit",
    "soccer": "football",
    "vacation": "holiday",
    "store": "shop",
    "line": "queue",
    "sidewalk": "pavement",
    "gasoline": "petrol",
    "truck": "lorry",
    "sweater": "jumper",
    "umbrella": "brolly",
    "television": "telly",
    "mosquito": "mozzie",
    "parking lot": "car park",
    "movie theater": "cinema",
    "movie": "film",
    "cell phone": "mobile",
    "mailman": "postie",
    "mail": "post",
    "pants": "trousers",
    "underwear": "pants",
    "diaper": "nappy",
    "pacifier": "dummy",
    "stroller": "pram",
    "eraser": "rubber",
    "soccer field": "football pitch",
    "yard": "garden",
    "highway": "motorway",
    "crosswalk": "zebra crossing",
    "takeout": "takeaway",
    "takeout food": "takeaway",
    "faucet": "tap",
    "zip code": "postcode",
    "airplane": "aeroplane",
    "math": "maths",
    "favorite": "favourite",
    "color": "colour",
    "neighbor": "neighbour",
    "center": "centre",
    "theater": "theatre",
    "honor": "honour",
    "humor": "humour",
    "flavor": "flavour",
    "behavior": "behaviour",
    "organize": "organise",
    "realize": "realise",
    "apologize": "apologise",
    "analyze": "analyse",
    "okay": "alright",
    "yes": "yeah mate",
    "no": "nah mate",
    "great": "brilliant",
    "weird": "dodgy",
    "cool": "sound",
    "bad": "rubbish",
    "mess": "shambles",
    "hungry": "proper peckish",
    "sad": "gutted",
    "happy": "chuffed",
    "surprised": "gobsmacked",
    "rich": "minted",
    "broke": "skint",
    "ugly": "clapped",
    "joke": "banter",
    "joking": "taking the piss",
    "talking": "chatting",
    "nonsense": "waffle",
    "fight": "scrap",
    "kiss": "snog",
    "steal": "nick",
    "leave": "sod off",
    "quickly": "sharpish",
    "stop": "pack it in",
    "wow": "cor blimey",
    "oh my god": "bloody hell",
    "shut up": "give it a rest",
    "shut the fuck up": "pack it in you absolute muppet",
    "are you serious": "you having a laugh",
    "what the fuck": "what the bloody hell",
    "i don't care": "couldn't be arsed",
    "i don't know": "haven't got a bloody clue",
    "i'm leaving": "right then i'm off",
    "i am leaving": "right then i'm off",
    "$": "£",
}


# Longest phrases are matched first.
# Replacements happen once, preventing chained replacements.

REPLACEMENT_PATTERN = re.compile(
    r"(?<!\w)(?:"
    + "|".join(
        re.escape(word)
        for word in sorted(
            REPLACEMENTS,
            key=len,
            reverse=True
        )
        if word != "$"
    )
    + r")(?!\w)|\$",
    re.IGNORECASE
)


# ==========================================
# LEVEL 1 - BRITISH BLOKE
# ==========================================

LEVEL_1 = (
    "mate",
    "cheers",
    "innit",
    "bloody hell",
    "lovely",
    "fair play",
    "proper",
    "reckon",
    "brilliant",
    "blimey",
    "right then",
    "fancy that",
    "bit dodgy",
    "no worries mate",
    "sound",
    "ta",
    "quite right",
    "not too shabby",
    "you alright?",
    "good shout",
    "sorted",
    "nice one",
    "spot on",
    "bit rubbish",
    "to be fair",
    "cheers mate",
    "lovely stuff",
    "fair enough",
    "righto",
    "cracking",
)


# ==========================================
# LEVEL 2 - PROPER BRITISH
# ==========================================

LEVEL_2 = (
    "absolute rubbish",
    "proper knackered",
    "taking the piss",
    "what a muppet",
    "bloody brilliant",
    "fancy a cuppa?",
    "bit of a faff",
    "what a load of bollocks",
    "chuffed to bits",
    "absolutely gutted",
    "having a laugh",
    "don't be daft",
    "sod off",
    "you cheeky sod",
    "proper dodgy that",
    "absolute shambles",
    "sound as a pound",
    "lost the plot",
    "not my cup of tea",
    "give it a rest",
    "what a palaver",
    "doing my head in",
    "you're having me on",
    "couldn't be arsed",
    "bit mental innit",
    "cheeky little git",
    "what a plonker",
    "absolutely mingin",
    "that's well lush",
    "proper gobsmacked",
    "bloody typical",
    "what a kerfuffle",
    "having a proper mare",
    "bit nippy outside",
    "that's a bit much mate",
    "what a bloody nuisance",
    "you're a funny little bloke",
    "fancy a cheeky nandos?",
    "proper good scran",
    "don't be such a prat",
)


# ==========================================
# LEVEL 3 - CERTIFIED BRIT
# ==========================================

LEVEL_3 = (
    "oi bruv",
    "allow it fam",
    "swear down",
    "safe my g",
    "man's absolutely knackered",
    "that's bare peak",
    "you're moving mad",
    "nah you're taking the absolute piss",
    "what an absolute bellend",
    "you absolute weapon",
    "you silly sausage",
    "proper banter that",
    "absolute melt",
    "you massive wally",
    "bit muggy that",
    "you're chatting absolute waffle",
    "what a bloody numpty",
    "absolute tosser",
    "you daft little muppet",
    "don't get cheeky with me sunshine",
    "having a proper mare",
    "that's well dodgy bruv",
    "you're an absolute wet wipe",
    "oi oi saveloy",
    "*puts kettle on*",
    "*sips yorkshire tea*",
    "*grabs a cheeky greggs*",
    "*complains about the weather*",
    "*queues politely*",
    "BOSH",
    "absolute scenes mate",
    "what a bloody nightmare",
    "proper scran that",
    "you having a giggle?",
    "steady on sunshine",
    "man's not impressed fam",
    "on me nan's life",
    "proper grim that",
    "you're a right div",
    "don't be a knob",
    "you absolute sausage",
    "man's absolutely skint",
    "*grabs a tesco meal deal*",
    "*checks football scores*",
    "you're chatting bare waffle",
)


# ==========================================
# LEVEL 4 - LONDON MENACE
# ==========================================

LEVEL_4 = (
    "OI OI LADS",
    "COR BLIMEY GUVNA",
    "YOU ABSOLUTE MUPPET",
    "BRUV ARE YOU MAD",
    "swear on me nan",
    "man's not having it fam",
    "you're chatting bare rubbish",
    "what in the bloody hell",
    "you absolute bloody donut",
    "YOU HAVING A LAUGH MATE?",
    "*aggressively puts kettle on*",
    "*slams pint on pub table*",
    "*grabs emergency sausage roll*",
    "*adjusts tracksuit*",
    "*complains about council tax*",
    "*misses the last train to London*",
    "proper mental scenes down at the Tesco",
    "absolute state of you mate",
    "you've got a face like a slapped arse",
    "not even taking the piss anymore bruv",
    "YOU BLOODY PLONKER",
    "that's proper clapped fam",
    "man's absolutely fuming",
    "YOU DAFT WANKER",
    "what a fucking shambles",
    "*brews an aggressive cuppa*",
    "*checks the football scores*",
    "*gets into an argument at Wetherspoons*",
    "BOSH BOSH",
    "don't mug me off sunshine",
    "absolute bloody carnage",
    "you're moving like a right knobhead",
    "fucking hell fire mate",
    "*dramatically opens packet of crisps*",
    "oi mate that's bang out of order",
    "YOU ABSOLUTE BELLEND",
    "man's had a bloody enough of this",
    "*calls me nan for advice*",
    "THAT'S BARE PEAK FAM",
    "*aggressively dunks biscuit into tea*",
    "*complains about the price of petrol*",
    "proper fucking mental mate",
    "OI YOU LITTLE GIT",
    "*gets into a scrap outside Tesco*",
    "you absolute fucking doughnut",
    "*puts on fake designer tracksuit*",
    "what a load of absolute bollocks",
    "you're doing me bloody head in",
    "GIVE IT A REST BRUV",
    "*opens another packet of hobnobs*",
)


# ==========================================
# LEVEL 5 - THE ENTIRE UNITED KINGDOM
# ==========================================

LEVEL_5 = (
    "YOU GOT A LOICENSE FOR THAT???",
    "OI BRUV WHAT THE BLOODY FUCK 🇬🇧",
    "COR BLIMEY GUVNA IT'S ALL GONE TITS UP",
    "*aggressively queues for absolutely nothing*",
    "*throws a sausage roll across the pub*",
    "*summons the entire British royal family*",
    "GOD SAVE THE KING 🇬🇧🇬🇧🇬🇧",
    "*brews tea with the rage of a thousand pensioners*",
    "MY NAN COULD DO BETTER THAN THAT",
    "YOU ABSOLUTE FUCKING MELT",
    "*gets banned from every Wetherspoons in England*",
    "OI MATE YOU CAN'T PARK THERE",
    "BOSH BOSH BOSH BOSH",
    "*files a formal complaint about the weather*",
    "*aggressively taps contactless card*",
    "IT'S COMING HOME LADS",
    "*misses another bloody train*",
    "*his British accent intensifies*",
    "*starts a football chant for no apparent reason*",
    "YOU ABSOLUTE INSUFFERABLE WET WIPE",
    "*consumes 47 Greggs sausage rolls*",
    "*apologises to a lamp post*",
    "THAT'S NOT VERY BLOODY BRITISH OF YOU",
    "*calls his nan for backup*",
    "*gets emotionally attached to a meal deal*",
    "*his blood turns into Yorkshire Tea*",
    "*declares a national tea emergency*",
    "*aggressively complains about the price of Freddos*",
    "I'M ABSOLUTELY FUCKING GOBSMACKED MATE",
    "*pays £8 for a pint and starts crying*",
    "THE ABSOLUTE STATE OF THIS COUNTRY",
    "*gets into a heated debate about biscuits*",
    "*summons 47 angry football hooligans*",
    "*his roadman vocabulary evolves*",
    "ALLOW IT FAM MAN'S HAD ENOUGH",
    "*apologises while actively starting an argument*",
    "*gets personally offended by American spelling*",
    "*aggressively eats beans on toast*",
    "OI OI SAVELOY 🇬🇧",
    "*puts the kettle on for the ninth time*",
    "*starts beef with the local council*",
    "*his nan calls him a silly sausage*",
    "*declares war on the self-checkout machine*",
    "PROPER FUCKING BRITISH THAT INNIT",
    "*Big Ben starts chiming aggressively*",
    "*gets fined for breathing in London*",
    "*politely loses his fucking mind*",
    "*the Union Jack appears behind him*",
    "*gets stuck in a roundabout for three hours*",
    "BLOODY HELL BRUV ABSOLUTE SCENES ☕🇬🇧",
    "*his accent becomes legally incomprehensible*",
    "*gets arrested for making tea in the microwave*",
    "WHERE'S ME BLOODY BO'OH O' WA'ER",
    "*summons an entire Tesco car park*",
    "*aggressively spreads marmite on toast*",
    "*complains about the weather despite being indoors*",
    "YOU ABSOLUTE FUCKING NUMPTY",
    "*starts a national debate about milk in tea*",
    "*his nan enters the chat wielding a rolling pin*",
    "*gets emotionally devastated by a broken biscuit*",
    "*declares himself prime minister of Greggs*",
    "*his tracksuit gains another stripe*",
    "OI GUVNA WHAT IN THE FUCKING FISH AND CHIPS",
    "*aggressively waves British passport*",
    "*apologises to the person who bumped into him*",
    "*starts chanting ENGLAND ENGLAND ENGLAND*",
    "*gets personally offended by iced tea*",
    "*buys another bloody meal deal*",
    "ABSOLUTE FUCKING SHAMBLES BRUV",
    "*his vocabulary becomes 90 percent innit*",
    "*his nan makes an emergency shepherd's pie*",
    "*the kettle reaches critical temperature*",
    "*gets into an argument over a parking space*",
    "OI OI OI OI OI 🇬🇧",
    "*summons the entire London Underground*",
    "*spontaneously develops a Yorkshire accent*",
    "*gets into a territorial dispute with a seagull*",
    "*his British citizenship levels up*",
    "YOU ABSOLUTE BLOODY FUCKING DONUT",
    "*aggressively complains about American biscuits*",
    "*gets fined for excessive banter*",
    "*his nan confiscates his tracksuit*",
    "*starts queuing behind himself*",
    "*gets into a scrap with a self-checkout machine*",
    "INNIT INNIT INNIT INNIT",
    "*his final remaining brain cell says cheers mate*",
    "*Big Ben explodes from excessive Britishness*",
    "*his tea reaches a new state of matter*",
    "🇬🇧☕🇬🇧☕🇬🇧☕",
    "BOSH. CHEERS. INNIT. GOD SAVE THE KING.",
)


# ==========================================
# TEXT TRANSFORMATION
# ==========================================

def transform(text, intensity=3):

    level = max(1, min(5, int(intensity)))

    if not text.strip() or len(text) >= LIMIT:
        return text

    probability = PROBABILITIES[level]

    parts = PROTECTED.split(text)

    if not any(
        re.search(r"\w", parts[i])
        for i in range(0, len(parts), 2)
    ):
        return text

    remaining = LIMIT - len(text)

    # --------------------------------------
    # Vocabulary replacement
    # --------------------------------------

    def replace_word(match):

        nonlocal remaining

        original = match.group()

        if random.random() >= probability:
            return original

        replacement = REPLACEMENTS.get(
            original.lower(),
            original
        )

        if original.isupper():

            replacement = replacement.upper()

        elif original[0].isupper():

            replacement = (
                replacement[0].upper()
                + replacement[1:]
            )

        cost = len(replacement) - len(original)

        if cost > remaining:
            return original

        remaining -= cost

        return replacement

    for i in range(0, len(parts), 2):

        parts[i] = REPLACEMENT_PATTERN.sub(
            replace_word,
            parts[i]
        )

    # --------------------------------------
    # Random capitalization
    # --------------------------------------

    if level >= 4:

        caps_chance = (
            0.12 if level == 4 else 0.35
        )

        for i in range(0, len(parts), 2):

            parts[i] = re.sub(
                r"[a-zA-Z]+",
                lambda match: (
                    match.group().upper()
                    if random.random() < caps_chance
                    else match.group()
                ),
                parts[i]
            )

    remaining = LIMIT - sum(
        len(part) for part in parts
    )

    # --------------------------------------
    # Weighted phrase pools
    # --------------------------------------

    if level == 1:

        pool = LEVEL_1

    elif level == 2:

        pool = LEVEL_1 + LEVEL_2 * 3

    elif level == 3:

        pool = LEVEL_2 + LEVEL_3 * 3

    elif level == 4:

        pool = LEVEL_3 + LEVEL_4 * 4

    else:

        pool = (
            LEVEL_3
            + LEVEL_4 * 2
            + LEVEL_5 * 6
        )

    used = set()

    def choose_phrase():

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

    # --------------------------------------
    # Insert phrases between words
    # --------------------------------------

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
            random.randint(1, 3)
            if level == 3
            else 0
        )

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

            if remaining <= 0:
                break

    # Apply insertions backwards.

    for i, offset, addition in reversed(insertions):

        parts[i] = (
            parts[i][:offset]
            + addition
            + parts[i][offset:]
        )

    result = "".join(parts)

    # --------------------------------------
    # Prefixes and suffixes
    # --------------------------------------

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


# ==========================================
# REGISTER SLASH COMMAND
# ==========================================

async def setup(bot):

    bot.register_lock(
        key="british",
        name="british",
        description="you got a loicense for that mate?",
        transform=transform,
        supports_intensity=True
    )
