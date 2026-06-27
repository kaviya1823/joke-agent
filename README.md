# 🎭 Jester AI – Joke Agent

A production-quality, modular AI Joke Agent built in Python. Jester combines a local joke database (225+ jokes) with an LLM fallback (via OpenRouter) to deliver unlimited, non-repeating jokes across six categories.

---

## ✨ Features

| Feature | Details |
|---|---|
| **6 joke categories** | General, Programming, Dad, Pun, Knock-Knock, One-Liner |
| **225+ local jokes** | 40–45 jokes per category, hand-curated |
| **LLM fallback** | Generates fresh jokes via OpenRouter when the local DB runs low |
| **Deduplication** | Tracks the last 60 jokes told; never repeats them |
| **Persistent memory** | Saves conversation history, favorite category, and recent jokes to `memory.json` |
| **Smart intent detection** | Understands natural phrasing like "give me 10 coding jokes" or "one more" |
| **Batch requests** | Handles 1–100 jokes in one request |
| **Joke explanation** | Asks the LLM to explain any joke in plain language |
| **Reaction handling** | Responds to laughter, boredom, and feedback contextually |
| **Dark joke refusal** | Politely declines and offers clean alternatives |
| **Light roast mode** | Delivers a friendly roast on request |

---

## 📁 Project Structure

```
JokeAgent/
├── main.py          # Entry point – interactive REPL
├── agent.py         # JokeAgent orchestrator + LLM client + intent dispatcher
├── tools.py         # Local joke database (225+ jokes) + utilities
├── memory.py        # Persistent memory (load/save memory.json)
├── prompts.py       # All LLM prompt templates
├── memory.json      # Persistent state (auto-created / updated at runtime)
├── requirements.txt # Python dependencies
├── .env             # API key configuration (not committed to git)
└── README.md        # This file
```

---

## 🚀 Installation

### 1. Clone or download the project

```bash
git clone <repo-url> JokeAgent
cd JokeAgent
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Edit `.env` and paste your [OpenRouter](https://openrouter.ai) API key:

```
OPENROUTER_API_KEY=your_actual_key_here
```

> **Note:** The agent works without an API key – it will serve jokes from the local database only. The LLM is only required for bulk requests (>45 jokes of one category) and joke explanations.

---

## ▶️ Running the Agent

```bash
python main.py
```

You'll see the startup banner and can start chatting immediately.

---

## 💬 Example Conversations

```
You: Tell me a programming joke
Jester: Why do programmers prefer dark mode? Because light attracts bugs.

You: haha
Jester: Glad that landed! 😄 Want to hear another one?

You: Give me 5 dad jokes
Jester: Here are 5 dad jokes:

1. I'm afraid for the calendar. Its days are numbered.
2. Why can't the bicycle stand on its own? It's two-tired.
...

You: Explain joke 2
Jester: The joke: "Why can't the bicycle stand on its own? It's two-tired."
🔍 Explanation: The punchline plays on a double meaning...

You: What's my favorite joke category?
Jester: Based on your requests, your favorite category is **Dad** jokes (you've asked for it 2 times)!

You: Tell me 100 jokes
Jester: Here are 100 jokes: [local DB + LLM-generated, no duplicates]

You: Dark joke please
Jester: I keep things squeaky clean here – no dark jokes from me. How about a clever pun instead?

You: Roast me lightly
Jester: [Friendly, warm roast from LLM]

You: bye
Jester: It's been a pleasure! 😄 Come back whenever you need a laugh! 👋
```

---

## 🧠 Architecture

### Intent Detection (rule-based)

`IntentDetector` in `agent.py` classifies each user message into one of 14 intents using keyword matching and regex patterns. No LLM is needed for intent detection – it's fast and offline-capable.

### Joke Resolution

1. `JokeDatabase.get_jokes()` samples from the local pool, excluding recently told jokes.
2. If the request exceeds local supply, `LLMClient.generate_jokes()` fills the gap.
3. All jokes are deduplicated against `memory.recent_jokes` before delivery.

### Memory

`Memory` wraps a JSON file with six fields:

| Field | Purpose |
|---|---|
| `last_joke` | Most recent single joke (for "explain" / "repeat") |
| `last_jokes_batch` | Full last batch (for "explain joke #N") |
| `favorite_category` | Auto-detected from `category_counts` |
| `conversation_count` | Lifetime turn count |
| `user_preferences` | Free-form preference dict |
| `recent_jokes` | Rolling 60-joke dedup buffer |
| `category_counts` | Per-category request counts |

---

## 🔧 Configuration

| Variable | Location | Default | Description |
|---|---|---|---|
| `OPENROUTER_API_KEY` | `.env` | (none) | OpenRouter API key |
| `DEFAULT_MODEL` | `agent.py` | `google/gemma-3-27b-it:free` | LLM model string |
| `RECENT_JOKES_LIMIT` | `memory.py` | `60` | Size of dedup buffer |
| `REQUEST_TIMEOUT` | `agent.py` | `30` | API request timeout (seconds) |

---

## 🛠️ Dependencies

| Package | Use |
|---|---|
| `requests` | HTTP calls to OpenRouter API |
| `python-dotenv` | Load `.env` variables |

Standard library only: `json`, `random`, `re`, `os`, `sys`, `typing`.

---

## 🚧 Future Improvements

- **Web UI** – Flask or FastAPI front-end with a chat interface
- **Joke rating** – Let users rate jokes; surface highest-rated ones first
- **User profiles** – Multiple named users with independent memory files
- **Streaming responses** – Stream LLM output token-by-token for large batches
- **Joke submission** – Let users contribute their own jokes to the local DB
- **Multi-turn conversation** – Pass full conversation history to the LLM for richer context
- **Category expansion** – Science, sports, holiday, and seasonal joke packs
- **CLI flags** – `--category programming --count 10` for scriptable usage

---

## 📄 License

MIT – do whatever you like, just keep it funny. 😄
