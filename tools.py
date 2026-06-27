"""
tools.py
--------
Local joke database (40+ jokes per category) and utility helpers.

All jokes are family-friendly and safe for all audiences.
The JokeDatabase class is the single entry-point for retrieving local jokes.
"""

import random
import re
from typing import Optional

# ---------------------------------------------------------------------------
# Raw joke data – at least 40 jokes per category
# ---------------------------------------------------------------------------

GENERAL_JOKES: list[str] = [
    "Why don't scientists trust atoms? Because they make up everything!",
    "I told my wife she was drawing her eyebrows too high. She looked surprised.",
    "What do you call cheese that isn't yours? Nacho cheese.",
    "Why can't you give Elsa a balloon? Because she'll let it go.",
    "I used to hate facial hair, but then it grew on me.",
    "Why did the scarecrow win an award? Because he was outstanding in his field.",
    "I'm reading a book about anti-gravity. It's impossible to put down.",
    "What do you call fake spaghetti? An impasta.",
    "Why did the bicycle fall over? Because it was two-tired.",
    "Did you hear about the mathematician who's afraid of negative numbers? He'll stop at nothing to avoid them.",
    "I asked my dog what 2 minus 2 is. He said nothing.",
    "Why do cows wear bells? Because their horns don't work.",
    "What do you call a fish without eyes? A fsh.",
    "I would avoid the sushi if I were you. It's a little fishy.",
    "Why can't a nose be 12 inches long? Because then it would be a foot.",
    "What do you call a sleeping dinosaur? A dino-snore.",
    "I only know 25 letters of the alphabet. I don't know y.",
    "What do you call a pony with a sore throat? A little horse.",
    "I got a job at a bakery because I kneaded dough.",
    "Why did the tomato turn red? Because it saw the salad dressing.",
    "What's the best time to go to the dentist? Tooth-hurty.",
    "Why do we tell actors to 'break a leg'? Because every play has a cast.",
    "What do lawyers wear to court? Lawsuits.",
    "How does a penguin build its house? Igloos it together.",
    "I'm on a seafood diet. I see food and I eat it.",
    "What do you call someone with no body and no nose? Nobody knows.",
    "I used to play piano by ear, but now I use my hands.",
    "Why did the golfer bring extra pants? In case he got a hole in one.",
    "What concert costs only 45 cents? 50 Cent featuring Nickelback.",
    "Why did the stadium get hot after the game? All the fans left.",
    "What do you call a lazy kangaroo? A pouch potato.",
    "Why are ghosts bad liars? Because you can see right through them.",
    "What do you call a bear with no teeth? A gummy bear.",
    "I couldn't figure out how to put my seatbelt on. Then it clicked.",
    "Why did the superhero flush the toilet? Because it was his dooty.",
    "What's orange and sounds like a parrot? A carrot.",
    "I have a joke about construction, but I'm still working on it.",
    "What do you get when you cross a snowman and a vampire? Frostbite.",
    "Why did the cookie go to the doctor? Because it was feeling crummy.",
    "What do elves learn in school? The elf-abet.",
    "I told a joke about a broken pencil. It was pointless.",
    "Why are elevators so good at making jokes? They always deliver on multiple levels.",
    "What do you call a can opener that doesn't work? A can't opener.",
    "Why did the man put his money in the blender? He wanted to make some liquid assets.",
    "What's brown and sticky? A stick.",
]

PROGRAMMING_JOKES: list[str] = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "A SQL query walks into a bar, walks up to two tables and asks… 'Can I join you?'",
    "How many programmers does it take to change a light bulb? None – that's a hardware problem.",
    "Why do Java developers wear glasses? Because they don't C#.",
    "A programmer's partner says 'Go to the store, get a gallon of milk, and if they have eggs get 12.' The programmer returns with 12 gallons of milk.",
    "There are only 10 types of people in the world: those who understand binary and those who don't.",
    "Why did the developer go broke? Because he used up all his cache.",
    "I would make a joke about UDP, but you might not get it.",
    "To understand recursion, you must first understand recursion.",
    "Why do programmers always mix up Halloween and Christmas? Because Oct 31 == Dec 25.",
    "A programmer puts two glasses on his nightstand: one full of water in case he gets thirsty, and one empty in case he doesn't.",
    "Why was the JavaScript developer sad? Because he didn't Node how to Express himself.",
    "What's a computer's favorite snack? Microchips.",
    "Why did the programmer quit his job? Because he didn't get arrays.",
    "What do you call a programmer from Finland? Nerdic.",
    "Why do Python programmers wear glasses? Because they can't C.",
    "Git commit message from a junior dev: 'Fixed stuff'.",
    "A developer's response to 'This should be simple': That comment caused 3 days of debugging.",
    "How do you comfort a JavaScript developer? You console them.",
    "The best thing about a Boolean is that even if you're wrong, you're only off by a bit.",
    "Why did the programmer break up with the internet? There were too many bugs in the relationship.",
    "// This code is self-documenting. (It is not.)",
    "What's a programmer's favorite hangout place? Foo Bar.",
    "Why did the developer go to therapy? Unresolved issues.",
    "Why is it called 'pair programming'? Because two people stare at one screen and neither knows what's wrong.",
    "99 little bugs in the code, 99 little bugs… patch one down, compile it around… 127 little bugs in the code.",
    "What's the object-oriented way to become wealthy? Inheritance.",
    "Why do programmers hate nature? It has too many bugs and no documentation.",
    "A QA engineer walks into a bar and orders 1 beer, 0 beers, 99999 beers, -1 beers, a lizard, and asdfjkl.",
    "What do you call a programmer who doesn't comment their code? A mystery novelist.",
    "Why did the function break up with the loop? It kept going on forever.",
    "Stack overflow: when a programmer's Google searches become their job.",
    "Why are agile developers bad at poker? They always show their sprint cards.",
    "A byte walks into a bar looking pale. The bartender asks 'What's wrong?' The byte replies 'I lost a bit.'",
    "The cloud is just someone else's computer.",
    "Real programmers count from 0.",
    "Why did the coder get kicked out of school? He kept breaking classes.",
    "What do you call 8 hobbits? A hobbyte.",
    "// TODO: explain this later (3 years ago)",
    "What's a programmer's least favorite movie? Cache Me If You Can.",
    "Why don't programmers like to go outside? The sun has no dark mode.",
    "How did the programmer die in the shower? He read the shampoo bottle: lather, rinse, repeat.",
    "If you put a million monkeys at a million keyboards, one of them will eventually write a Java program. The rest will write Perl.",
    "What's the difference between hardware and software? You can hit hardware with a hammer.",
    "Why did the developer break up with Git? Too many conflicts.",
]

DAD_JOKES: list[str] = [
    "I'm afraid for the calendar. Its days are numbered.",
    "Why did the dad joke cross the road? To get to the punch line on the other side.",
    "Did you hear about the restaurant on the moon? Great food, no atmosphere.",
    "What do you call a factory that makes okay products? A satisfactory.",
    "I used to work in a shoe recycling shop. It was sole destroying.",
    "Why can't the bicycle stand on its own? It's two-tired.",
    "What do you call a fish wearing a crown? King of the sea.",
    "I went to a seafood disco last night. I pulled a mussel.",
    "Why can't you trust an atom? They make up literally everything.",
    "What do you call a magic dog? A Labracadabrador.",
    "I have a joke about infinity but I don't know where to start.",
    "Why do nurses like red crayons? Sometimes they have to draw blood.",
    "What do you call 26 letters in line? The English alphabet.",
    "What's a vampire's favorite fruit? A blood orange.",
    "I bought some shoes from a drug dealer. I don't know what he laced them with, but I was tripping all day.",
    "Why does the Norway navy put bar codes on their battleships? So they can Scandinavian.",
    "What do you call a dinosaur with an extensive vocabulary? A thesaurus.",
    "Did I tell you about the time I invented autocorrect? Duck, I didn't think so.",
    "What do you call a man with no arms or legs in a pool? Bob.",
    "Why did the math book look so sad? Because it had too many problems.",
    "What do you call a nosy pepper? Jalapeño business.",
    "Knock knock. Who's there? Interrupting cow. Interrupting cow wh— MOO!",
    "I only know 3 chords on my guitar, but I've learned them well. C, D, and E.",
    "Why did the hipster burn his tongue? He drank his coffee before it was cool.",
    "What time did the man go to the dentist? Tooth hurty.",
    "I'm writing a book about hurricanes and tornadoes. It's only a matter of time before it becomes a best-seller.",
    "Why did the dad put his money in the freezer? He wanted cold hard cash.",
    "What do you call a sleeping bull? A bulldozer.",
    "Why didn't the sun go to college? Because it already had a million degrees.",
    "What did the ocean say to the shore? Nothing, it just waved.",
    "I used to be a banker, but I lost interest.",
    "What do you call cheese that belongs to someone else? Not your cheese.",
    "Why do fathers take an extra pair of socks when they golf? In case they get a hole in one.",
    "What did the janitor say when he jumped out of the closet? Supplies!",
    "Why is 'Buick' spelled that way? Because no one could figure out how to spell 'Vomit'.",
    "My wife told me to stop acting like a flamingo. I had to put my foot down.",
    "I think about what my father used to say. Then I laugh. He was a great jokester.",
    "What did one ocean say to the other ocean? Sea ya around.",
    "Why was the broom late? It overswept.",
    "I would tell you a construction joke but I'm still working on it.",
    "Why don't eggs tell jokes? They'd crack each other up.",
    "Did you hear about the claustrophobic astronaut? He just needed a little space.",
    "Why don't oysters share? Because they're shellfish.",
    "What's the difference between a poorly dressed man on a unicycle and a well-dressed man on a bicycle? Attire.",
    "I'm reading a great book about mazes. I keep getting lost in it.",
]

PUN_JOKES: list[str] = [
    "I used to hate maths, but then I realized decimals have a point.",
    "When a clock is hungry, it goes back four seconds.",
    "Sleeping comes so naturally to me, I could do it with my eyes closed.",
    "I'm terrible at archery. I've never hit the bull's eye—or the bull's anything.",
    "I'm friends with 25 letters of the alphabet. I don't know why.",
    "Did you hear about the man who got hit in the head with a can of soda? He was lucky it was a soft drink.",
    "A skeleton walks into a bar and says: 'I'll have a beer and a mop.'",
    "The shovel was a groundbreaking invention.",
    "I used to be a personal trainer. Then I gave my clients too much weight to carry.",
    "Did you know calendars have a lot of dates? That's why they're so popular.",
    "I decided to sell my vacuum cleaner—it was just collecting dust.",
    "Time flies like an arrow. Fruit flies like a banana.",
    "I'm on a whiskey diet. I've lost three days already.",
    "What do you call a cow with no legs? Ground beef.",
    "I tried to write a joke about paper, but it was tearable.",
    "A bicycle can't stand on its own because it's two-tired.",
    "What did the Buddhist say to the hot dog vendor? Make me one with everything.",
    "Why don't mountains ever catch colds? They have snowcaps.",
    "What do you call a bear with no socks? Barefoot.",
    "I wanted to become a doctor, but I didn't have the patience.",
    "Why don't scientists trust atoms? Because they make up everything.",
    "I'm reading a book about anti-gravity. It's impossible to put down.",
    "That new movie about the origin of the Internet was a great web thriller.",
    "I ate a clock yesterday. It was very time consuming.",
    "Why do we tell actors to break a leg? Because every play has a cast.",
    "What did the full glass say to the empty glass? You look drunk.",
    "I tried to catch some fog earlier. I mist.",
    "What do you call a broken can opener? A can't opener.",
    "The dentist and the manicurist had a fight. They fought tooth and nail.",
    "Two antennas met on a roof, fell in love and got married. The ceremony was OK but the reception was incredible.",
    "I was struggling to figure out how lightning works, then it struck me.",
    "What do you call a fish without eyes? A fsh.",
    "The energizer bunny was arrested and charged with battery.",
    "Why is Peter Pan always flying? Because he Neverlands.",
    "Plateaus are the highest form of flattery.",
    "She had a photographic memory but never developed it.",
    "I work at a paper shredder company. It's tearable work.",
    "When the window fell into the incinerator, it was a pane in the ash.",
    "A rule of grammar: double negatives are a no-no.",
    "What do you call a factory that sells passable products? A satisfactory.",
    "I broke my finger last week. On the other hand, I'm okay.",
    "Why did the math teacher break up with the English teacher? They had too many problems and no common ground.",
    "Wanna hear a joke about paper? Never mind, it's tearable.",
    "Becoming a vegetarian is a big missed steak.",
    "What's a gardener's favorite novel? War and Peas.",
]

KNOCK_KNOCK_JOKES: list[str] = [
    "Knock knock.\nWho's there?\nLettuce.\nLettuce who?\nLettuce in, it's cold out here!",
    "Knock knock.\nWho's there?\nBoo.\nBoo who?\nDon't cry, it's just a joke!",
    "Knock knock.\nWho's there?\nWho.\nWho who?\nAre you an owl?",
    "Knock knock.\nWho's there?\nAmos.\nAmos who?\nA mosquito bit me!",
    "Knock knock.\nWho's there?\nCows go.\nCows go who?\nNo, silly – cows go MOO!",
    "Knock knock.\nWho's there?\nNobel.\nNobel who?\nNobel, that's why I knocked!",
    "Knock knock.\nWho's there?\nIrene.\nIrene who?\nIrene and Irene but nobody answers!",
    "Knock knock.\nWho's there?\nDoris.\nDoris who?\nDoris locked, that's why I'm knocking!",
    "Knock knock.\nWho's there?\nCanoe.\nCanoe who?\nCanoe help me with my homework?",
    "Knock knock.\nWho's there?\nHatch.\nHatch who?\nBless you!",
    "Knock knock.\nWho's there?\nOrange.\nOrange who?\nOrange you glad I didn't say banana?",
    "Knock knock.\nWho's there?\nDwane.\nDwane who?\nDwane the bathtub, I'm drowning!",
    "Knock knock.\nWho's there?\nYa.\nYa who?\nI didn't know you were a cowboy!",
    "Knock knock.\nWho's there?\nIsland.\nIsland who?\nIsland on your roof if I jump from here.",
    "Knock knock.\nWho's there?\nWendy.\nWendy who?\nWendy wind blows, the cradle will rock.",
    "Knock knock.\nWho's there?\nHarry.\nHarry who?\nHarry up, it's cold out here!",
    "Knock knock.\nWho's there?\nHoward.\nHoward who?\nHoward I know?",
    "Knock knock.\nWho's there?\nAlpaca.\nAlpaca who?\nAlpaca the trunk, you pack-a the suitcase!",
    "Knock knock.\nWho's there?\nCatch.\nCatch who?\nBless you – sounds like you have a cold.",
    "Knock knock.\nWho's there?\nFig.\nFig who?\nFig Newton – I knew you'd ask!",
    "Knock knock.\nWho's there?\nOlive.\nOlive who?\nOlive you and I miss you!",
    "Knock knock.\nWho's there?\nSummer.\nSummer who?\nSummer these jokes are good and summer not.",
    "Knock knock.\nWho's there?\nBeets.\nBeets who?\nBeets me!",
    "Knock knock.\nWho's there?\nAsh.\nAsh who?\nBless you again!",
    "Knock knock.\nWho's there?\nWinner.\nWinner who?\nWinner you going to let me in?",
    "Knock knock.\nWho's there?\nNanna.\nNanna who?\nNanna your business!",
    "Knock knock.\nWho's there?\nVoodo.\nVoodo who?\nVoodo you think you are?",
    "Knock knock.\nWho's there?\nTurkey.\nTurkey who?\nTurkey to the door won't open!",
    "Knock knock.\nWho's there?\nFence.\nFence who?\nFence you went away I miss you.",
    "Knock knock.\nWho's there?\nAmish.\nAmish who?\nAmish you so much!",
    "Knock knock.\nWho's there?\nI am.\nI am who?\nYou don't know who you are?",
    "Knock knock.\nWho's there?\nWater.\nWater who?\nWater you doing? Just open up!",
    "Knock knock.\nWho's there?\nIraq.\nIraq who?\nIraq and roll all night!",
    "Knock knock.\nWho's there?\nKaren.\nKaren who?\nKaren about you and wanted to check in!",
    "Knock knock.\nWho's there?\nGhost.\nGhost who?\nGhost stand over there and I'll knock again.",
    "Knock knock.\nWho's there?\nNeedle.\nNeedle who?\nNeedle little help getting in the door!",
    "Knock knock.\nWho's there?\nTank.\nTank who?\nYou're welcome!",
    "Knock knock.\nWho's there?\nTo.\nTo who?\nActually it's 'to whom'.",
    "Knock knock.\nWho's there?\nHorse.\nHorse who?\nHorse with no name – you'd think he'd have one by now.",
    "Knock knock.\nWho's there?\nBrocolli.\nBrocolli who?\nBroccoli doesn't have a last name, silly.",
    "Knock knock.\nWho's there?\nSnap.\nSnap who?\nSnap, crackle, pop – and I'm in!",
    "Knock knock.\nWho's there?\nAlarm.\nAlarm who?\nAlarm the neighbors when I laugh too loud.",
    "Knock knock.\nWho's there?\nYou.\nYou who?\nYoo-hoo, it's me, the knocker!",
    "Knock knock.\nWho's there?\nAlpha.\nAlpha who?\nAlpha crying out loud, open the door!",
    "Knock knock.\nWho's there?\nFib.\nFib who?\nFib told you it was someone else, but it's me!",
]

ONE_LINERS: list[str] = [
    "I told my wife she should embrace her mistakes. She gave me a hug.",
    "My wife and I laugh about how competitive we are. But I laugh more.",
    "The secret to a good speech is to start with a good opening, end with a good closing, and keep both as close together as possible.",
    "Knowledge is knowing a tomato is a fruit; wisdom is not putting it in a fruit salad.",
    "Light travels faster than sound. This is why some people appear bright until you hear them speak.",
    "Change is inevitable, except from a vending machine.",
    "I asked the librarian if they had books about paranoia. She whispered: 'They're right behind you.'",
    "A clear conscience is usually the sign of a bad memory.",
    "I always take life with a grain of salt, a wedge of lime, and a shot of tequila.",
    "The early bird might get the worm, but the second mouse gets the cheese.",
    "If at first you don't succeed, skydiving is not for you.",
    "I haven't slept for ten days because that would be too long.",
    "I used to think I was indecisive, but now I'm not so sure.",
    "Behind every great man is a woman rolling her eyes.",
    "When I was born I was so surprised I didn't talk for a year and a half.",
    "I intend to live forever. So far, so good.",
    "Do not argue with an idiot. He will drag you down to his level and beat you with experience.",
    "Evening news is where they begin with 'Good evening' and then proceed to tell you why it isn't.",
    "We never really grow up; we only learn how to act in public.",
    "A bank is a place that will lend you money if you can prove that you don't need it.",
    "Some people say I have a short attention span, but whatever.",
    "My opinions may have changed, but not the fact that I am right.",
    "I used to be an atheist, but I gave it up. No holidays.",
    "I drive way too fast to worry about cholesterol.",
    "I am not young enough to know everything.",
    "Ambition is a poor excuse for not having enough sense to be lazy.",
    "Always borrow money from a pessimist – they don't expect it back.",
    "Patience is something you admire in the driver behind you but not in the one ahead.",
    "I want to die peacefully in my sleep, like my grandfather. Not screaming and yelling like the passengers in his car.",
    "Just remember: if the world didn't suck, we'd all fall off.",
    "I asked my dog what 2 minus 2 is. He said nothing.",
    "I'm reading a book about teleportation. I'll be sure to tell you when I finish—I'll be right there.",
    "I don't need a hair stylist; my pillow gives me a new style every morning.",
    "Some people think they are smart. Others actually are.",
    "I'm not lazy. I'm in energy-saving mode.",
    "An apple a day keeps the doctor away. But a garlic a day keeps everyone away.",
    "I'd tell you a chemistry joke but I know I wouldn't get a reaction.",
    "There's a fine line between a numerator and a denominator. Only a fraction of people will get this.",
    "I couldn't remember how to throw a boomerang, but eventually it came back to me.",
    "I told my doctor I broke my leg in two places. He told me to stop going to those places.",
    "Why don't scientists trust atoms? Because they make up everything.",
    "I was wondering why the ball was getting bigger. Then it hit me.",
    "My therapist says I have a preoccupation with vengeance. We'll see about that.",
    "I used to be addicted to soap. But I'm clean now.",
    "The rotation of Earth really makes my day.",
]

# ---------------------------------------------------------------------------
# Category registry – maps keyword → list of jokes
# ---------------------------------------------------------------------------

CATEGORY_MAP: dict[str, list[str]] = {
    "general":     GENERAL_JOKES,
    "programming": PROGRAMMING_JOKES,
    "dad":         DAD_JOKES,
    "pun":         PUN_JOKES,
    "knock-knock": KNOCK_KNOCK_JOKES,
    "one-liner":   ONE_LINERS,
}

# Aliases that map user-friendly terms to canonical category keys
CATEGORY_ALIASES: dict[str, str] = {
    "coding":      "programming",
    "code":        "programming",
    "tech":        "programming",
    "geek":        "programming",
    "nerd":        "programming",
    "dev":         "programming",
    "developer":   "programming",
    "software":    "programming",
    "python":      "programming",
    "java":        "programming",
    "knock knock": "knock-knock",
    "knock":       "knock-knock",
    "knockknock":  "knock-knock",
    "one liner":   "one-liner",
    "oneliner":    "one-liner",
    "liner":       "one-liner",
    "short":       "one-liner",
    "quick":       "one-liner",
    "puns":        "pun",
    "wordplay":    "pun",
    "word":        "pun",
    "dad joke":    "dad",
    "daddy":       "dad",
    "father":      "dad",
    "classic":     "dad",
    "funny":       "general",
    "random":      "random",
    "surprise":    "random",
    "mixed":       "mixed",
    "any":         "random",
    "best":        "general",
    "worst":       "general",
    "longest":     "general",
}


# ---------------------------------------------------------------------------
# JokeDatabase class
# ---------------------------------------------------------------------------

class JokeDatabase:
    """
    Provides random, non-repeating access to the local joke database.
    Supports category detection, mixed-mode distribution, and deduplication.
    """

    ALL_CATEGORIES: list[str] = list(CATEGORY_MAP.keys())

    def __init__(self):
        # Build a flat list of all jokes for random / mixed access
        self._all_jokes: list[str] = [
            joke for jokes in CATEGORY_MAP.values() for joke in jokes
        ]

    # ------------------------------------------------------------------
    # Category detection
    # ------------------------------------------------------------------

    def detect_category(self, text: str) -> str:
        """
        Return the canonical category name detected in `text`, or 'general'
        as the default fallback.
        """
        text_lower = text.lower()

        # Check direct category names first
        for cat in self.ALL_CATEGORIES:
            if cat in text_lower:
                return cat

        # Check aliases
        for alias, canonical in CATEGORY_ALIASES.items():
            if alias in text_lower:
                return canonical

        return "general"

    # ------------------------------------------------------------------
    # Joke retrieval
    # ------------------------------------------------------------------

    def get_jokes(
        self,
        count: int,
        category: str,
        exclude: list[str] | None = None,
    ) -> list[str]:
        """
        Return up to `count` unique jokes from the requested category,
        excluding any jokes in `exclude`.

        Returns as many as available (may be < count when the local DB is small).
        The caller is responsible for generating the remainder via LLM.
        """
        exclude_set: set[str] = set(exclude or [])

        if category == "random":
            category = random.choice(self.ALL_CATEGORIES)

        if category == "mixed":
            return self._get_mixed(count, exclude_set)

        pool: list[str] = CATEGORY_MAP.get(category, GENERAL_JOKES)
        return self._sample_pool(pool, count, exclude_set)

    def _get_mixed(self, count: int, exclude_set: set[str]) -> list[str]:
        """
        Distribute `count` jokes evenly across all categories.
        """
        per_cat = max(1, count // len(self.ALL_CATEGORIES))
        results: list[str] = []

        for cat in self.ALL_CATEGORIES:
            pool = CATEGORY_MAP[cat]
            results.extend(self._sample_pool(pool, per_cat, exclude_set))
            exclude_set.update(results)  # avoid cross-category dupes

        # Fill any remaining slots from the full pool
        remaining = count - len(results)
        if remaining > 0:
            results.extend(self._sample_pool(self._all_jokes, remaining, set(results)))

        return results[:count]

    @staticmethod
    def _sample_pool(
        pool: list[str], count: int, exclude_set: set[str]
    ) -> list[str]:
        """
        Sample up to `count` items from `pool`, avoiding `exclude_set`.
        """
        available = [j for j in pool if j not in exclude_set]
        random.shuffle(available)
        return available[:count]

    def size(self, category: str) -> int:
        """Return the number of jokes available for a category."""
        if category in ("random", "mixed"):
            return len(self._all_jokes)
        return len(CATEGORY_MAP.get(category, []))


# ---------------------------------------------------------------------------
# Number extraction utility
# ---------------------------------------------------------------------------

def extract_number(text: str, default: int = 1) -> int:
    """
    Extract the first integer found in `text`.
    Returns `default` if no number is found.
    Clamps the result to the range [1, 100].
    """
    match = re.search(r"\b(\d+)\b", text)
    if match:
        n = int(match.group(1))
        return max(1, min(n, 100))
    return default
