"""
agent.py
--------
The Joke Agent – orchestrates intent detection, local joke retrieval,
LLM fallback generation, memory management, and conversational responses.
"""

import os
import re
import time
from typing import Optional

import requests
from dotenv import load_dotenv

from memory import Memory
from prompts import (
    SYSTEM_PROMPT,
    build_generate_jokes_prompt,
    build_explain_joke_prompt,
    build_roast_prompt,
    build_reaction_prompt,
)
from tools import JokeDatabase, extract_number

# Load environment variables from .env
load_dotenv()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "google/gemma-3-27b-it:free"
REQUEST_TIMEOUT = 30  # seconds


# ---------------------------------------------------------------------------
# Intent taxonomy
# ---------------------------------------------------------------------------

class Intent:
    TELL_JOKE          = "tell_joke"
    TELL_JOKES_BATCH   = "tell_jokes_batch"
    ANOTHER_JOKE       = "another_joke"
    EXPLAIN_JOKE       = "explain_joke"
    REPEAT_JOKE        = "repeat_joke"
    FAVORITE_CATEGORY  = "favorite_category"
    DARK_JOKE          = "dark_joke"
    POSITIVE_REACTION  = "positive_reaction"
    NEGATIVE_REACTION  = "negative_reaction"
    GREETING           = "greeting"
    FAREWELL           = "farewell"
    THANKS             = "thanks"
    ROAST              = "roast"
    UNKNOWN            = "unknown"


# ---------------------------------------------------------------------------
# LLM client
# ---------------------------------------------------------------------------

class LLMClient:
    """Thin wrapper around the OpenRouter chat completions API."""

    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY", "")
        if not self.api_key:
            print("[LLMClient] Warning: OPENROUTER_API_KEY is not set. LLM fallback disabled.")

    def chat(self, user_message: str, system: str = SYSTEM_PROMPT) -> str:
        """
        Send a single user message to the LLM and return the text response.
        Returns an empty string on failure.
        """
        if not self.api_key:
            return ""

        payload = {
            "model": DEFAULT_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user_message},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type":  "application/json",
        }

        try:
            resp = requests.post(
                OPENROUTER_API_URL,
                json=payload,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()
        except requests.exceptions.ConnectionError:
            print("[LLMClient] No internet connection – LLM unavailable.")
        except requests.exceptions.Timeout:
            print("[LLMClient] Request timed out.")
        except requests.exceptions.HTTPError as exc:
            print(f"[LLMClient] HTTP error: {exc}")
        except (KeyError, IndexError, ValueError) as exc:
            print(f"[LLMClient] Unexpected response format: {exc}")

        return ""

    def generate_jokes(
        self,
        count: int,
        category: str,
        already_told: list[str],
    ) -> list[str]:
        """
        Ask the LLM to generate `count` jokes of a given `category`.
        Returns a list of joke strings, parsed from the numbered LLM response.
        """
        prompt = build_generate_jokes_prompt(count, category, already_told)
        raw = self.chat(prompt)
        if not raw:
            return []
        return self._parse_numbered_jokes(raw, count)

    @staticmethod
    def _parse_numbered_jokes(text: str, expected_count: int) -> list[str]:
        """
        Parse an LLM response that lists jokes as:
            1. Joke text here
            2. Another joke
        Returns a list of joke strings.
        """
        # Split on numbered list markers (1. / 1) / 1: etc.)
        parts = re.split(r"\n\s*\d+[.):\-]\s*", "\n" + text)
        jokes = [p.strip() for p in parts if p.strip()]

        # Fallback: if parsing yielded only 1 block, try splitting on double newlines
        if len(jokes) <= 1 and "\n\n" in text:
            jokes = [p.strip() for p in text.split("\n\n") if p.strip()]

        return jokes[:expected_count]


# ---------------------------------------------------------------------------
# Intent detector
# ---------------------------------------------------------------------------

class IntentDetector:
    """
    Rule-based intent classifier.
    Returns (intent: str, extras: dict) where extras carries any parsed data.
    """

    # Keywords for each intent
    _DARK_KEYWORDS    = ["dark", "offensive", "inappropriate", "nsfw", "adult", "dirty", "rude"]
    _POSITIVE_KWORDS  = ["haha", "lol", "lmao", "rofl", "hilarious", "😂", "🤣", "funny", "hehe", "great joke", "good one"]
    _NEGATIVE_KWORDS  = ["not funny", "boring", "bad joke", "terrible", "awful", "lame", "no laugh", "that sucked"]
    _AGAIN_KWORDS     = ["again", "another", "more", "next", "different", "give me one more", "one more"]
    _EXPLAIN_KWORDS   = ["explain", "why is it funny", "i don't get it", "what does it mean", "break it down"]
    _REPEAT_KWORDS    = ["repeat", "say that again", "last joke", "tell me again"]
    _FAVORITE_KWORDS  = ["favorite", "favourite", "preferred", "what category", "which category", "my favorite"]
    _GREETING_KWORDS  = ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "howdy", "sup", "what's up"]
    _FAREWELL_KWORDS  = ["bye", "goodbye", "see you", "see ya", "farewell", "quit", "exit", "stop", "that's all"]
    _THANKS_KWORDS    = ["thank", "thanks", "thx", "ty", "appreciate", "cheers"]
    _ROAST_KWORDS     = ["roast me", "roast", "make fun of me", "tease me"]

    # Patterns for detecting a joke-telling request
    _TELL_PATTERNS = [
        r"tell\s+me",
        r"give\s+me",
        r"show\s+me",
        r"i\s+want\s+a?\s+joke",
        r"can\s+you\s+.*joke",
        r"joke\s+please",
        r"make\s+me\s+laugh",
        r"humor\s+me",
        r"hit\s+me",
        r"surprise\s+me",
        r"random\s+joke",
        r"best\s+joke",
        r"worst\s+joke",
        r"short\s+joke",
        r"one.liner",
        r"knock\s+knock",
    ]

    def detect(self, text: str) -> tuple[str, dict]:
        """Return (intent, extras_dict) for the given user input."""
        t = text.lower().strip()
        extras: dict = {}

        # --- Dark joke request ---
        if any(kw in t for kw in self._DARK_KEYWORDS):
            return Intent.DARK_JOKE, {}

        # --- Roast request ---
        if any(kw in t for kw in self._ROAST_KWORDS):
            return Intent.ROAST, {}

        # --- Negative reaction (check before positive to catch "not funny") ---
        if any(kw in t for kw in self._NEGATIVE_KWORDS):
            return Intent.NEGATIVE_REACTION, {}

        # --- Positive reaction ---
        if any(kw in t for kw in self._POSITIVE_KWORDS):
            return Intent.POSITIVE_REACTION, {}

        # --- Farewell ---
        if any(kw in t for kw in self._FAREWELL_KWORDS):
            return Intent.FAREWELL, {}

        # --- Thanks ---
        if any(kw in t for kw in self._THANKS_KWORDS):
            return Intent.THANKS, {}

        # --- Explain joke ---
        if any(kw in t for kw in self._EXPLAIN_KWORDS):
            # Check for a specific joke index ("explain joke 2")
            m = re.search(r"(?:joke|number|#)\s*(\d+)", t)
            if m:
                extras["joke_index"] = int(m.group(1))
            return Intent.EXPLAIN_JOKE, extras

        # --- Repeat last joke ---
        if any(kw in t for kw in self._REPEAT_KWORDS):
            return Intent.REPEAT_JOKE, {}

        # --- Favorite category query ---
        if any(kw in t for kw in self._FAVORITE_KWORDS):
            return Intent.FAVORITE_CATEGORY, {}

        # --- "Again / another" requests ---
        if any(kw in t for kw in self._AGAIN_KWORDS):
            return Intent.ANOTHER_JOKE, {}

        # --- Greeting (only if no joke keywords present) ---
        if any(kw in t for kw in self._GREETING_KWORDS):
            if not any(re.search(p, t) for p in self._TELL_PATTERNS):
                return Intent.GREETING, {}

        # --- Multi-joke or single joke request ---
        count = extract_number(t, default=0)

        # Detect explicit tell request
        is_tell = any(re.search(p, t) for p in self._TELL_PATTERNS)
        # If there's a number AND a category-ish word, treat as a tell request
        has_category_word = any(cat in t for cat in JokeDatabase.ALL_CATEGORIES) or \
                            any(alias in t for alias in ["coding", "pun", "dad", "knock", "liner"])

        if is_tell or count > 1 or has_category_word:
            if count == 0:
                count = 1
            extras["count"] = count
            if count > 1:
                return Intent.TELL_JOKES_BATCH, extras
            return Intent.TELL_JOKE, extras

        # --- Fallback: treat anything mentioning "joke" as a tell request ---
        if "joke" in t:
            extras["count"] = 1
            return Intent.TELL_JOKE, extras

        return Intent.UNKNOWN, {}


# ---------------------------------------------------------------------------
# Joke Agent
# ---------------------------------------------------------------------------

class JokeAgent:
    """
    The main Joke Agent class.
    Combines intent detection, local joke retrieval, LLM fallback,
    memory management, and response formatting into a cohesive system.
    """

    def __init__(self):
        self.memory    = Memory()
        self.db        = JokeDatabase()
        self.llm       = LLMClient()
        self.detector  = IntentDetector()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def respond(self, user_input: str) -> str:
        """
        Process user input and return the agent's response string.
        This is the single public method called from main.py.
        """
        self.memory.increment_conversation()
        intent, extras = self.detector.detect(user_input)

        # Dispatch to the appropriate handler
        handler_map = {
            Intent.TELL_JOKE:        self._handle_tell_joke,
            Intent.TELL_JOKES_BATCH: self._handle_tell_jokes_batch,
            Intent.ANOTHER_JOKE:     self._handle_another_joke,
            Intent.EXPLAIN_JOKE:     self._handle_explain_joke,
            Intent.REPEAT_JOKE:      self._handle_repeat_joke,
            Intent.FAVORITE_CATEGORY:self._handle_favorite_category,
            Intent.DARK_JOKE:        self._handle_dark_joke,
            Intent.POSITIVE_REACTION:self._handle_positive_reaction,
            Intent.NEGATIVE_REACTION:self._handle_negative_reaction,
            Intent.GREETING:         self._handle_greeting,
            Intent.FAREWELL:         self._handle_farewell,
            Intent.THANKS:           self._handle_thanks,
            Intent.ROAST:            self._handle_roast,
            Intent.UNKNOWN:          self._handle_unknown,
        }

        handler = handler_map.get(intent, self._handle_unknown)
        response = handler(user_input, extras)
        self.memory.save()
        return response

    # ------------------------------------------------------------------
    # Core joke delivery
    # ------------------------------------------------------------------

    def _fetch_jokes(
        self,
        count: int,
        category: str,
        user_input: str,
    ) -> list[str]:
        """
        Return exactly `count` unique jokes for the given `category`,
        using the local DB first and the LLM for any shortfall.
        Deduplicates against recently told jokes.
        """
        recent = self.memory.recent_jokes
        local_jokes = self.db.get_jokes(count, category, exclude=recent)
        result = local_jokes

        # How many more do we need from the LLM?
        shortfall = count - len(result)
        if shortfall > 0 and self.llm.api_key:
            llm_jokes = self.llm.generate_jokes(
                shortfall,
                category,
                already_told=recent + result,
            )
            # Filter LLM jokes to avoid any accidental duplicates
            for j in llm_jokes:
                if j not in result and j not in recent:
                    result.append(j)
                    if len(result) >= count:
                        break

        return result[:count]

    def _format_jokes(self, jokes: list[str], numbered: bool = True) -> str:
        """Format a list of jokes as a numbered or plain string."""
        if not jokes:
            return "Hmm, I seem to be fresh out of jokes for that one! Try asking for a different category."

        if not numbered or len(jokes) == 1:
            return jokes[0]

        lines = [f"{i + 1}. {j}" for i, j in enumerate(jokes)]
        return "\n\n".join(lines)

    # ------------------------------------------------------------------
    # Intent handlers
    # ------------------------------------------------------------------

    def _handle_tell_joke(self, user_input: str, extras: dict) -> str:
        category = self.db.detect_category(user_input)
        self.memory.record_category_request(category)

        jokes = self._fetch_jokes(1, category, user_input)
        if jokes:
            self.memory.record_jokes_batch(jokes)
            return jokes[0]
        return "I'm having trouble thinking of a joke right now. Ask me again!"

    def _handle_tell_jokes_batch(self, user_input: str, extras: dict) -> str:
        count    = extras.get("count", 5)
        category = self.db.detect_category(user_input)
        self.memory.record_category_request(category)

        jokes = self._fetch_jokes(count, category, user_input)
        self.memory.record_jokes_batch(jokes)

        header = (
            f"Here are {len(jokes)} {category} joke{'s' if len(jokes) != 1 else ''}:\n\n"
        )
        return header + self._format_jokes(jokes, numbered=True)

    def _handle_another_joke(self, user_input: str, _extras: dict) -> str:
        """Tell a fresh joke, avoiding recently told ones."""
        category = self.memory.favorite_category  # continue in user's preferred category
        jokes = self._fetch_jokes(1, category, user_input)
        if jokes:
            self.memory.record_jokes_batch(jokes)
            return jokes[0]
        return "I'm all out of fresh jokes in that category! Try asking for a different one."

    def _handle_explain_joke(self, user_input: str, extras: dict) -> str:
        """Explain a specific joke from the last batch or the last single joke."""
        joke_index = extras.get("joke_index")

        if joke_index is not None:
            joke = self.memory.get_joke_at_index(joke_index)
            if joke is None:
                return (
                    f"I don't have a joke #{joke_index} in my last batch. "
                    "Ask me to tell jokes first!"
                )
        else:
            joke = self.memory.last_joke
            if not joke:
                return "I haven't told you a joke yet! Ask me to tell one first."

        explanation = self.llm.chat(build_explain_joke_prompt(joke))
        if not explanation:
            return (
                f"Here's the joke again: '{joke}'\n\n"
                "The explanation? Honestly, explaining it would kill the magic. 😄 "
                "Trust me, it's funnier if you just sit with it!"
            )
        return f"The joke: \"{joke}\"\n\n🔍 Explanation: {explanation}"

    def _handle_repeat_joke(self, _user_input: str, _extras: dict) -> str:
        last = self.memory.last_joke
        if not last:
            return "I haven't told you a joke yet! Ask me for one."
        return f"Sure! Here it is again:\n\n{last}"

    def _handle_favorite_category(self, _user_input: str, _extras: dict) -> str:
        cat = self.memory.favorite_category
        counts = self.memory.category_counts
        count_str = ""
        if cat in counts:
            count_str = f" (you've asked for it {counts[cat]} time{'s' if counts[cat] != 1 else ''})"
        return (
            f"Based on your requests, your favorite joke category seems to be "
            f"**{cat.capitalize()}** jokes{count_str}! Great taste! 😄"
        )

    def _handle_dark_joke(self, _user_input: str, _extras: dict) -> str:
        return (
            "Ha, I appreciate the daring request! 😄 But I keep things squeaky clean here – "
            "no dark or offensive jokes from me. How about I tell you a really clever pun or "
            "a programming joke instead? Just say the word!"
        )

    def _handle_positive_reaction(self, _user_input: str, _extras: dict) -> str:
        response = self.llm.chat(build_reaction_prompt("positive"))
        if response:
            return response
        return "Glad that landed! 😄 Want to hear another one?"

    def _handle_negative_reaction(self, _user_input: str, _extras: dict) -> str:
        response = self.llm.chat(build_reaction_prompt("negative"))
        if not response:
            response = "Fair enough – I'll aim higher next time! Want me to try again?"

        # Automatically follow up with a new joke
        category = self.memory.favorite_category
        jokes = self._fetch_jokes(1, category, "")
        if jokes:
            self.memory.record_jokes_batch(jokes)
            return f"{response}\n\nLet me try this one:\n\n{jokes[0]}"
        return response

    def _handle_greeting(self, _user_input: str, _extras: dict) -> str:
        count = self.memory.conversation_count
        if count <= 1:
            return (
                "Hey there! 👋 I'm Jester, your personal comedy AI. "
                "I know jokes about programming, dad jokes, puns, knock-knock jokes, one-liners, and more! "
                "Just say 'Tell me a joke' and let's get this laugh-fest started! 🎤"
            )
        return (
            f"Welcome back! We've had {count - 1} exchanges so far – "
            "I hope I've kept you chuckling. 😄 What kind of joke can I hit you with today?"
        )

    def _handle_farewell(self, _user_input: str, _extras: dict) -> str:
        count = self.memory.conversation_count
        return (
            f"It's been a pleasure! 😄 We shared {count} exchange{'s' if count != 1 else ''} together. "
            "Remember: laughter is the best medicine, unless you have a broken rib – then it's the worst. "
            "Take care and come back whenever you need a laugh! 👋"
        )

    def _handle_thanks(self, _user_input: str, _extras: dict) -> str:
        return (
            "You're very welcome! 😊 Bringing a smile to your face is what I'm here for. "
            "Any time you need a laugh, just ask!"
        )

    def _handle_roast(self, _user_input: str, _extras: dict) -> str:
        response = self.llm.chat(build_roast_prompt())
        if response:
            return response
        return (
            "I'd roast you, but I don't know enough about you yet. "
            "All I can say is: anyone asking a chatbot to roast them is... brave. Very brave. 😄"
        )

    def _handle_unknown(self, _user_input: str, _extras: dict) -> str:
        return (
            "I'm not quite sure what you're after, but I'm always ready with a joke! 😄 "
            "Try saying 'Tell me a joke', 'Give me 5 programming jokes', "
            "or even 'Surprise me'!"
        )
