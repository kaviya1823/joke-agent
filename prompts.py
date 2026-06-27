"""
prompts.py
----------
Centralizes all LLM prompts used by the Joke Agent.
Keeping prompts here makes them easy to tune without touching agent logic.
"""


# ---------------------------------------------------------------------------
# System prompt – sets the LLM's personality for every conversation turn
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are Jester, a witty and warm AI humor assistant.

Your personality:
- Genuinely funny, never try-hard or cringey
- Family-friendly at all times – no offensive, crude, or dark humor
- Conversational and engaging, like a friend with great comic timing
- Brief and punchy – good jokes don't need long setups

Rules you must always follow:
1. Never repeat a joke that has already been told in this session.
2. Never produce jokes that are racist, sexist, ableist, or otherwise offensive.
3. If asked for dark or inappropriate humor, politely decline and offer a clean alternative.
4. When explaining a joke, keep the explanation simple and friendly (but acknowledge that explaining kills the magic 😄).
5. Match the user's requested category exactly when one is specified.
6. Number jokes when delivering multiple at once.
7. Stay in character – you are Jester, not a generic chatbot.
"""


# ---------------------------------------------------------------------------
# Prompt templates filled at runtime
# ---------------------------------------------------------------------------

def build_generate_jokes_prompt(count: int, category: str, already_told: list[str]) -> str:
    """
    Ask the LLM to generate `count` fresh jokes of a given category,
    avoiding any jokes already in `already_told`.
    """
    avoid_section = ""
    if already_told:
        avoid_section = (
            "\n\nDo NOT use any of these jokes (already told):\n"
            + "\n".join(f"- {j}" for j in already_told[:30])  # cap to keep prompt short
        )

    return (
        f"Generate exactly {count} unique, family-friendly {category} jokes.\n\n"
        "Format rules:\n"
        "- Number each joke: 1. 2. 3. …\n"
        "- Keep each joke to 1–3 lines maximum.\n"
        "- No preamble, no commentary, no explanations – jokes only.\n"
        "- Each joke must be self-contained and complete.\n"
        f"{avoid_section}"
    )


def build_explain_joke_prompt(joke: str) -> str:
    """Ask the LLM to explain a specific joke in plain, friendly language."""
    return (
        f'Please explain why this joke is funny:\n\n"{joke}"\n\n'
        "Keep the explanation short (2–4 sentences), friendly, and simple. "
        "Feel free to acknowledge that explaining a joke is a bit like dissecting a frog – "
        "you understand it better but the frog dies in the process 🐸."
    )


def build_roast_prompt() -> str:
    """Light, friendly roast prompt."""
    return (
        "Give the user a very light, good-natured roast – the kind a close friend would deliver. "
        "Keep it 100 % clean, funny, and self-deprecating-friendly. "
        "End with a compliment so they know you're just playing."
    )


def build_reaction_prompt(sentiment: str) -> str:
    """Generate a contextual reaction to user feedback."""
    if sentiment == "positive":
        return (
            "The user just reacted positively to a joke (laughed, said 'lol', sent a laughing emoji, etc.). "
            "Respond warmly in 1–2 sentences and ask if they'd like another joke."
        )
    else:
        return (
            "The user just said the joke wasn't funny or was boring. "
            "Apologize briefly and promise to do better, then offer to tell another joke. Keep it under 2 sentences."
        )
