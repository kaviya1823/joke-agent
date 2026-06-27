"""
dashboard.py
------------
Streamlit dashboard for the Jester AI Joke Agent.

Run with:
    streamlit run dashboard.py

Features:
  - Live chat interface with the JokeAgent
  - Memory analytics (conversation count, favourite category, category breakdown)
  - Recent jokes history with copy-to-clipboard
  - Memory inspector and reset controls
  - Category stats bar chart
"""

import json
import os
import sys
import random
import time

import streamlit as st

# ── Make sure JokeAgent modules are importable ────────────────────────────────
# This file lives inside the JokeAgent/ folder; no path changes needed.
# If you run the dashboard from a parent directory, uncomment the next two lines:
# sys.path.insert(0, os.path.dirname(__file__))

from agent import JokeAgent
from memory import MEMORY_FILE, load_memory, save_memory
from tools import CATEGORY_MAP

# ─────────────────────────────────────────────────────────────────────────────
# Page config (must be the very first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Jester AI – Dashboard",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# Global CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Inter:wght@400;500;600&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Hero bar ── */
.hero {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 1.2rem;
}
.hero-icon { font-size: 3rem; line-height: 1; }
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    color: #e2e8f0;
    margin: 0;
    line-height: 1.1;
}
.hero-sub {
    font-size: 0.9rem;
    color: #94a3b8;
    margin: 0.2rem 0 0;
}
.hero-badge {
    margin-left: auto;
    background: rgba(99,102,241,0.2);
    border: 1px solid rgba(99,102,241,0.4);
    color: #a5b4fc;
    border-radius: 999px;
    padding: 0.3rem 1rem;
    font-size: 0.78rem;
    font-weight: 600;
    white-space: nowrap;
}

/* ── Metric cards ── */
.metric-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    text-align: center;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 2.4rem;
    font-weight: 800;
    color: #e2e8f0;
    line-height: 1;
}
.metric-label {
    font-size: 0.78rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 0.4rem;
}
.metric-accent { color: #818cf8; }

/* ── Chat bubbles ── */
.chat-wrap {
    max-height: 460px;
    overflow-y: auto;
    padding-right: 4px;
}
.bubble-user {
    background: #1e40af;
    color: #e0e7ff;
    border-radius: 18px 18px 4px 18px;
    padding: 0.65rem 1rem;
    margin: 0.4rem 0 0.4rem 15%;
    font-size: 0.92rem;
    line-height: 1.5;
    word-break: break-word;
}
.bubble-agent {
    background: #1e293b;
    border: 1px solid #334155;
    color: #cbd5e1;
    border-radius: 18px 18px 18px 4px;
    padding: 0.65rem 1rem;
    margin: 0.4rem 15% 0.4rem 0;
    font-size: 0.92rem;
    line-height: 1.6;
    white-space: pre-wrap;
    word-break: break-word;
}
.bubble-label {
    font-size: 0.7rem;
    color: #475569;
    margin-bottom: 2px;
    padding-left: 4px;
}

/* ── Joke history cards ── */
.joke-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-left: 4px solid #6366f1;
    border-radius: 8px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.6rem;
    font-size: 0.88rem;
    color: #cbd5e1;
    line-height: 1.5;
    white-space: pre-wrap;
}
.joke-num {
    font-size: 0.7rem;
    color: #6366f1;
    font-weight: 600;
    margin-bottom: 4px;
}

/* ── Section headers ── */
.section-header {
    font-family: 'Syne', sans-serif;
    font-size: 1.05rem;
    font-weight: 700;
    color: #e2e8f0;
    border-bottom: 2px solid #334155;
    padding-bottom: 0.4rem;
    margin-bottom: 1rem;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #0f172a !important;
    border-right: 1px solid #1e293b;
}
section[data-testid="stSidebar"] .stMarkdown p {
    color: #94a3b8;
}

/* ── Streamlit widget tweaks ── */
.stTextInput > div > div > input {
    background: #1e293b !important;
    border: 1px solid #334155 !important;
    color: #e2e8f0 !important;
    border-radius: 8px !important;
}
.stButton > button {
    background: #6366f1 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
.stButton > button:hover {
    background: #4f46e5 !important;
}

/* ── Progress bar colour ── */
.stProgress > div > div > div > div {
    background: #6366f1 !important;
}

/* ── Scrollbar ── */
.chat-wrap::-webkit-scrollbar { width: 5px; }
.chat-wrap::-webkit-scrollbar-track { background: transparent; }
.chat-wrap::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Session state initialisation
# ─────────────────────────────────────────────────────────────────────────────
if "agent" not in st.session_state:
    st.session_state.agent = JokeAgent()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "agent",
            "text": (
                "Hey there! 👋 I'm Jester, your comedy AI.\n"
                "Ask me for a joke, pick a category, or request a batch!\n\n"
                "Try: *'Give me 5 programming jokes'* or *'Tell me 10 dad jokes'*"
            ),
        }
    ]

if "input_key" not in st.session_state:
    st.session_state.input_key = 0  # used to clear the text box after submit


# ─────────────────────────────────────────────────────────────────────────────
# Helper: reload memory from disk every render
# ─────────────────────────────────────────────────────────────────────────────
def get_memory() -> dict:
    return load_memory()


def category_emoji(cat: str) -> str:
    return {
        "general":     "😄",
        "programming": "💻",
        "dad":         "👨",
        "pun":         "🔤",
        "knock-knock": "🚪",
        "one-liner":   "⚡",
    }.get(cat, "🎭")


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎭 Jester AI")
    st.markdown("---")

    mem = get_memory()

    # ── Quick stats ──
    st.markdown("**Session Stats**")
    st.markdown(f"💬 Conversations: **{mem.get('conversation_count', 0)}**")
    fav = mem.get("favorite_category", mem.get("favorite", "general"))
    st.markdown(f"⭐ Favourite: **{fav.capitalize()}** {category_emoji(fav)}")
    jokes_told = len(mem.get("recent_jokes", []))
    st.markdown(f"🃏 Jokes told: **{jokes_told}**")

    st.markdown("---")

    # ── Quick-fire buttons ──
    st.markdown("**Quick Ask**")
    quick_options = [
        ("😄 Random joke",          "Surprise me"),
        ("💻 Programming joke",     "Tell me a programming joke"),
        ("👨 Dad joke",             "Tell me a dad joke"),
        ("🔤 Pun",                  "Tell me a pun joke"),
        ("🚪 Knock-knock",          "Tell me a knock-knock joke"),
        ("⚡ One-liner",            "Tell me a one-liner"),
        ("📦 5 jokes",              "Give me 5 jokes"),
        ("📦 10 programming jokes", "Give me 10 programming jokes"),
    ]
    for label, prompt in quick_options:
        if st.button(label, use_container_width=True, key=f"quick_{label}"):
            resp = st.session_state.agent.respond(prompt)
            st.session_state.messages.append({"role": "user",  "text": prompt})
            st.session_state.messages.append({"role": "agent", "text": resp})
            st.rerun()

    st.markdown("---")

    # ── Memory reset ──
    st.markdown("**Memory Controls**")
    if st.button("🗑️ Reset Memory", use_container_width=True):
        blank = {
            "last_joke": "",
            "last_jokes_batch": [],
            "favorite_category": "general",
            "conversation_count": 0,
            "user_preferences": {},
            "recent_jokes": [],
            "category_counts": {},
            "favorite": "general",
        }
        save_memory(blank)
        st.session_state.agent = JokeAgent()
        st.session_state.messages = [
            {"role": "agent", "text": "Memory cleared! Fresh start. Ask me for a joke! 😄"}
        ]
        st.success("Memory reset.")
        st.rerun()

    if st.button("🔄 Clear Chat", use_container_width=True):
        st.session_state.messages = [
            {"role": "agent", "text": "Chat cleared! What kind of joke would you like? 😄"}
        ]
        st.rerun()


# ─────────────────────────────────────────────────────────────────────────────
# Main layout
# ─────────────────────────────────────────────────────────────────────────────
mem = get_memory()

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
  <div class="hero-icon">🎭</div>
  <div>
    <p class="hero-title">Jester AI Dashboard</p>
    <p class="hero-sub">Your personal comedy assistant · Powered by OpenRouter</p>
  </div>
  <div class="hero-badge">💬 {mem.get('conversation_count', 0)} conversations</div>
</div>
""", unsafe_allow_html=True)

# ── Top metric row ─────────────────────────────────────────────────────────────
cat_counts   = mem.get("category_counts", {})
total_jokes  = len(mem.get("recent_jokes", []))
top_cat      = max(cat_counts, key=cat_counts.get) if cat_counts else "—"
top_cat_n    = cat_counts.get(top_cat, 0)
db_size      = sum(len(v) for v in CATEGORY_MAP.values())

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-value">{mem.get('conversation_count', 0)}</div>
      <div class="metric-label">Total Conversations</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-value metric-accent">{total_jokes}</div>
      <div class="metric-label">Jokes Told</div>
    </div>""", unsafe_allow_html=True)

with c3:
    emoji = category_emoji(top_cat) if top_cat != "—" else "🎭"
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-value">{emoji}</div>
      <div class="metric-label">Fav · {top_cat.capitalize()} ({top_cat_n}×)</div>
    </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-value">{db_size}</div>
      <div class="metric-label">Local Jokes in DB</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Main two-column split: Chat | Analytics ────────────────────────────────────
col_chat, col_right = st.columns([3, 2], gap="large")

# ══════════════════════════════════════════════════════════════════════════════
# LEFT: Chat Interface
# ══════════════════════════════════════════════════════════════════════════════
with col_chat:
    st.markdown('<div class="section-header">💬 Chat with Jester</div>', unsafe_allow_html=True)

    # ── Message history ──
    chat_html = '<div class="chat-wrap">'
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            chat_html += f'<div class="bubble-label" style="text-align:right">You</div>'
            chat_html += f'<div class="bubble-user">{msg["text"]}</div>'
        else:
            chat_html += f'<div class="bubble-label">🎭 Jester</div>'
            # Escape HTML in agent messages, preserve newlines
            safe_text = (
                msg["text"]
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )
            chat_html += f'<div class="bubble-agent">{safe_text}</div>'
    chat_html += "</div>"

    st.markdown(chat_html, unsafe_allow_html=True)

    # ── Input row ──
    st.markdown("<br>", unsafe_allow_html=True)
    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_input(
            "Message",
            placeholder="e.g. Give me 5 programming jokes …",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Send ➤", use_container_width=True)

    if submitted and user_input.strip():
        query = user_input.strip()
        response = st.session_state.agent.respond(query)
        st.session_state.messages.append({"role": "user",  "text": query})
        st.session_state.messages.append({"role": "agent", "text": response})
        st.rerun()

    # ── Suggested prompts ──
    st.markdown("**Try asking:**")
    suggestions = [
        "Give me 5 dad jokes",
        "Tell me 20 programming jokes",
        "Explain that joke",
        "What's my favourite category?",
        "Surprise me",
        "Roast me lightly",
    ]
    cols = st.columns(3)
    for i, sug in enumerate(suggestions):
        with cols[i % 3]:
            if st.button(sug, key=f"sug_{i}", use_container_width=True):
                resp = st.session_state.agent.respond(sug)
                st.session_state.messages.append({"role": "user",  "text": sug})
                st.session_state.messages.append({"role": "agent", "text": resp})
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# RIGHT: Analytics + History
# ══════════════════════════════════════════════════════════════════════════════
with col_right:

    # ── Category breakdown chart ───────────────────────────────────────────
    st.markdown('<div class="section-header">📊 Category Breakdown</div>', unsafe_allow_html=True)

    all_cats   = list(CATEGORY_MAP.keys())
    cat_counts = mem.get("category_counts", {})

    if cat_counts:
        import pandas as pd
        df = pd.DataFrame({
            "Category": [c.capitalize() for c in all_cats],
            "Requests": [cat_counts.get(c, 0) for c in all_cats],
        }).sort_values("Requests", ascending=False)

        # Streamlit native bar chart
        st.bar_chart(df.set_index("Category"), use_container_width=True, height=200)

        # Category progress bars with emojis
        total_requests = sum(cat_counts.values()) or 1
        for cat in sorted(cat_counts, key=cat_counts.get, reverse=True):
            pct = cat_counts[cat] / total_requests
            emoji = category_emoji(cat)
            st.markdown(
                f"{emoji} **{cat.capitalize()}** — {cat_counts[cat]} request{'s' if cat_counts[cat] != 1 else ''}"
            )
            st.progress(pct)
    else:
        st.info("No category data yet. Start chatting to see stats! 😄")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Recent jokes history ───────────────────────────────────────────────
    st.markdown('<div class="section-header">🃏 Recent Jokes</div>', unsafe_allow_html=True)

    recent = mem.get("recent_jokes", [])

    if recent:
        # Show newest first; skip blank/error entries
        display = [j for j in reversed(recent) if len(j) > 20][:15]

        for i, joke in enumerate(display, 1):
            safe = (
                joke
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )
            st.markdown(
                f'<div class="joke-card"><div class="joke-num">#{i}</div>{safe}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.info("No jokes told yet — ask Jester for one!")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Last joke spotlight ────────────────────────────────────────────────
    last = mem.get("last_joke", "")
    if last:
        st.markdown('<div class="section-header">🌟 Last Joke Told</div>', unsafe_allow_html=True)
        st.info(last)
        if st.button("📋 Copy last joke", use_container_width=True):
            st.code(last, language=None)

    # ── Raw memory inspector ───────────────────────────────────────────────
    with st.expander("🔍 Raw Memory Inspector"):
        display_mem = {
            k: v for k, v in mem.items()
            if k != "recent_jokes"  # keep it readable
        }
        display_mem["recent_jokes_count"] = len(mem.get("recent_jokes", []))
        st.json(display_mem)

# ─────────────────────────────────────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#475569;font-size:0.8rem;'>"
    "🎭 Jester AI · Built with Streamlit · "
    "Local DB: 270 jokes · LLM: OpenRouter"
    "</p>",
    unsafe_allow_html=True,
)