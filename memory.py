"""
memory.py
---------
Handles loading, saving, and querying the agent's persistent memory stored
in memory.json. All state that should survive between sessions lives here.
"""

import json
import os
from typing import Optional


# Path to the JSON file that backs the memory store
MEMORY_FILE = os.path.join(os.path.dirname(__file__), "memory.json")

# How many recent jokes to track (to avoid repetition)
RECENT_JOKES_LIMIT = 60


class Memory:
    """
    Persistent memory for the Joke Agent.

    Fields persisted to disk:
        last_joke           – The most recently told joke (string).
        last_jokes_batch    – The last batch of jokes told (list of strings).
        favorite_category   – The category the user requests most often.
        conversation_count  – Total number of user turns in this lifetime.
        user_preferences    – Dict of free-form preference flags.
        recent_jokes        – Rolling list of the last N jokes told (dedup buffer).
        category_counts     – Dict mapping category name → how many times requested.
    """

    def __init__(self):
        self._data: dict = self._default_data()
        self.load()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _default_data() -> dict:
        """Return a clean, empty memory structure."""
        return {
            "last_joke": "",
            "last_jokes_batch": [],
            "favorite_category": "general",
            "conversation_count": 0,
            "user_preferences": {},
            "recent_jokes": [],
            "category_counts": {},
        }

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def load(self) -> None:
        """Load memory from disk. Falls back to defaults on any error."""
        if not os.path.exists(MEMORY_FILE):
            self._data = self._default_data()
            return

        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            # Merge loaded data into defaults so new fields always exist
            merged = self._default_data()
            merged.update(loaded)
            self._data = merged
        except (json.JSONDecodeError, IOError, ValueError):
            # Corrupt or unreadable file – start fresh
            self._data = self._default_data()

    def save(self) -> None:
        """Persist current memory state to disk."""
        try:
            with open(MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2, ensure_ascii=False)
        except IOError as exc:
            print(f"[Memory] Warning: could not save memory – {exc}")

    # ------------------------------------------------------------------
    # Accessors / mutators
    # ------------------------------------------------------------------

    @property
    def last_joke(self) -> str:
        return self._data.get("last_joke", "")

    @property
    def last_jokes_batch(self) -> list[str]:
        return self._data.get("last_jokes_batch", [])

    @property
    def favorite_category(self) -> str:
        return self._data.get("favorite_category", "general")

    @property
    def conversation_count(self) -> int:
        return self._data.get("conversation_count", 0)

    @property
    def recent_jokes(self) -> list[str]:
        return self._data.get("recent_jokes", [])

    @property
    def category_counts(self) -> dict:
        return self._data.get("category_counts", {})

    def increment_conversation(self) -> None:
        """Call once per user turn to track engagement."""
        self._data["conversation_count"] = self.conversation_count + 1

    def record_joke(self, joke: str) -> None:
        """
        Add a joke to the recent history and update last_joke.
        Keeps the buffer capped at RECENT_JOKES_LIMIT entries.
        """
        joke = joke.strip()
        if not joke:
            return

        self._data["last_joke"] = joke

        recent: list = self._data.setdefault("recent_jokes", [])
        # Avoid exact duplicates in the list
        if joke not in recent:
            recent.append(joke)
        # Trim oldest entries when over the limit
        if len(recent) > RECENT_JOKES_LIMIT:
            self._data["recent_jokes"] = recent[-RECENT_JOKES_LIMIT:]

    def record_jokes_batch(self, jokes: list[str]) -> None:
        """Record a whole batch of jokes (e.g. when user asks for 10 at once)."""
        self._data["last_jokes_batch"] = jokes
        for joke in jokes:
            self.record_joke(joke)

    def record_category_request(self, category: str) -> None:
        """
        Track which category the user requests and update favorite_category
        whenever a category overtakes the current favourite.
        """
        counts: dict = self._data.setdefault("category_counts", {})
        counts[category] = counts.get(category, 0) + 1

        # Recalculate favourite (excluding 'random' / 'mixed')
        eligible = {k: v for k, v in counts.items() if k not in ("random", "mixed")}
        if eligible:
            self._data["favorite_category"] = max(eligible, key=eligible.get)

    def set_preference(self, key: str, value) -> None:
        """Store an arbitrary user preference."""
        self._data.setdefault("user_preferences", {})[key] = value

    def get_preference(self, key: str, default=None):
        """Retrieve a stored user preference."""
        return self._data.get("user_preferences", {}).get(key, default)

    def is_joke_recent(self, joke: str) -> bool:
        """Return True if this exact joke was told recently."""
        return joke.strip() in self.recent_jokes

    def get_joke_at_index(self, index: int) -> Optional[str]:
        """
        Return a specific joke from the last batch by 1-based index.
        Returns None if index is out of range.
        """
        batch = self.last_jokes_batch
        if not batch:
            return None
        if 1 <= index <= len(batch):
            return batch[index - 1]
        return None
# ------------------------------------------------------------------
# Compatibility functions for dashboard.py and older agent code
# ------------------------------------------------------------------

def load_memory():
    """
    Return the memory as a dictionary.
    Used by dashboard.py.
    """
    memory = Memory()
    return memory._data


def save_memory(data):
    """
    Save a dictionary back to memory.json.
    Used by dashboard.py.
    """
    memory = Memory()
    memory._data = data
    memory.save()
