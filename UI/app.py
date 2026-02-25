import streamlit as st
import uuid
import markdown as md_lib
from process_incoming import process_query


st.set_page_config(
    page_title="EduRag · AI Teaching Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state ─────────────────────────────────────────────────────────────
if "chats" not in st.session_state:
    st.session_state.chats = {}
if "current_chat" not in st.session_state:
    _id = str(uuid.uuid4())
    st.session_state.current_chat = _id
    st.session_state.chats[_id] = []
if "chat_titles" not in st.session_state:
    st.session_state.chat_titles = {}

# ── CSS ───────────────────────────────────────────────────────────────────────
def inject_css():
    st.markdown("""
    <style>
    /* ── Fonts ── */
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

    /* ── Variables ── */
    :root {
        --bg:           #0A0A0F;
        --surface:      #111118;
        --surface2:     #1A1A24;
        --border:       rgba(255,255,255,0.07);
        --border-glow:  rgba(26,127,255,0.35);
        --text:         #E0E0E0;
        --text-muted:   #606070;
        --text-dim:     #3A3A4A;
        --accent:       #1a7fff;
        --accent-glow:  rgba(26,127,255,0.18);
        --accent-dark:  #0f5cbf;
        --user-bg:      #1A1A24;
        --user-border:  rgba(160,160,180,0.18);
        --ai-bg:        transparent;
        --mono:         'Space Mono', monospace;
        --sans:         'DM Sans', sans-serif;
        --sidebar-w:    260px;
    }

    /* ── Global reset ── */
    html, body, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        font-family: var(--sans) !important;
        background: var(--bg) !important;
        color: var(--text) !important;
    }

    /* ── Hide Streamlit chrome ── */
    #MainMenu, footer,
    [data-testid="stToolbar"],
    [data-testid="stDecoration"] { display: none !important; }

    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 0 !important;
    }

    /* ── Sidebar open/close buttons ── */
    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapseButton"] {
        background: var(--surface2) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        top: 16px !important;
    }
    [data-testid="collapsedControl"] svg,
    [data-testid="stSidebarCollapseButton"] svg {
        color: var(--accent) !important;
        fill: var(--accent) !important;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: var(--surface) !important;
        border-right: 1px solid var(--border) !important;
        width: var(--sidebar-w) !important;
        min-width: var(--sidebar-w) !important;
    }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0 !important;
        padding: 0 !important;
    }

    /* ── Main block ── */
    .block-container {
        max-width: 820px !important;
        padding-top: 0 !important;
        padding-bottom: 140px !important;
        margin: 0 auto !important;
    }

    /* ── Sidebar: brand area ── */
    .er-brand {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 22px 18px 18px 18px;
        border-bottom: 1px solid var(--border);
        margin-bottom: 14px;
    }
    .er-logo {
        width: 36px; height: 36px;
        background: var(--accent);
        border-radius: 8px;
        display: flex; align-items: center; justify-content: center;
        font-family: var(--mono);
        font-weight: 700; font-size: 11px;
        color: #fff;
        letter-spacing: 0.5px;
        flex-shrink: 0;
        box-shadow: 0 0 18px rgba(26,127,255,0.45);
    }
    .er-brand-text { line-height: 1; }
    .er-brand-text .name {
        font-family: var(--mono);
        font-size: 15px; font-weight: 700;
        color: var(--text);
        letter-spacing: 0.5px;
    }
    .er-brand-text .tagline {
        font-size: 10px; color: var(--text-muted);
        margin-top: 3px; letter-spacing: 0.3px;
    }

    /* ── Sidebar section label ── */
    .er-section-label {
        font-family: var(--mono);
        font-size: 9px; font-weight: 700;
        color: var(--text-dim);
        text-transform: uppercase;
        letter-spacing: 1.2px;
        padding: 0 18px;
        margin: 8px 0 6px 0;
    }

    /* ── Sidebar: new chat button ── */
    .new-chat-wrap { padding: 0 12px 10px 12px; }
    .new-chat-wrap .stButton button {
        background: var(--accent) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 8px !important;
        font-family: var(--sans) !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        padding: 10px 16px !important;
        width: 100% !important;
        justify-content: center !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 0 20px rgba(26,127,255,0.25) !important;
    }
    .new-chat-wrap .stButton button:hover {
        background: var(--accent-dark) !important;
        box-shadow: 0 0 28px rgba(26,127,255,0.45) !important;
        transform: translateY(-1px) !important;
    }

    /* ── Sidebar: chat history buttons ── */
    .chat-hist-wrap { padding: 0 8px; }
    .chat-hist-wrap .stButton button {
        background: transparent !important;
        color: var(--text-muted) !important;
        border: none !important;
        border-radius: 7px !important;
        font-family: var(--sans) !important;
        font-size: 13px !important;
        padding: 9px 12px !important;
        width: 100% !important;
        justify-content: flex-start !important;
        text-align: left !important;
        white-space: nowrap !important;
        overflow: hidden !important;
        text-overflow: ellipsis !important;
        transition: all 0.18s ease !important;
    }
    .chat-hist-wrap .stButton button:hover {
        background: var(--surface2) !important;
        color: var(--text) !important;
        transform: translateX(3px) !important;
    }
    .chat-hist-wrap .stButton button[kind="primary"] {
        background: var(--accent-glow) !important;
        color: var(--text) !important;
        border-left: 2px solid var(--accent) !important;
        border-radius: 0 7px 7px 0 !important;
        padding-left: 10px !important;
    }

    /* ── Sidebar: delete buttons ── */
    .del-wrap .stButton button {
        background: transparent !important;
        color: var(--text-dim) !important;
        border: none !important;
        border-radius: 6px !important;
        font-size: 11px !important;
        padding: 6px !important;
        transition: all 0.15s ease !important;
    }
    .del-wrap .stButton button:hover {
        background: rgba(255,60,60,0.12) !important;
        color: #ff6060 !important;
    }

    /* ── Sidebar: theme / bottom ── */
    .sidebar-footer {
        position: absolute;
        bottom: 0; left: 0; right: 0;
        padding: 12px;
        border-top: 1px solid var(--border);
        background: var(--surface);
    }

    /* ── Main header ── */
    .er-header {
        padding: 32px 0 28px 0;
        border-bottom: 1px solid var(--border);
        margin-bottom: 32px;
    }
    .er-header-inner {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
    }
    .er-title {
        font-family: var(--mono);
        font-size: 28px;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.5px;
        overflow: hidden;
        white-space: nowrap;
        width: 0;
        animation: revealTitle 0.7s cubic-bezier(0.4,0,0.2,1) 0.1s forwards;
    }
    .er-title span { color: var(--accent); }
    .er-subtitle {
        font-size: 13px;
        color: var(--text-muted);
        margin-top: 6px;
        font-weight: 400;
        letter-spacing: 0.2px;
        opacity: 0;
        animation: fadeUp 0.5s ease 0.75s forwards;
    }
    .er-pill {
        display: inline-flex; align-items: center; gap: 6px;
        background: rgba(26,127,255,0.1);
        border: 1px solid rgba(26,127,255,0.25);
        border-radius: 999px;
        padding: 5px 12px;
        font-family: var(--mono);
        font-size: 10px;
        color: var(--accent);
        letter-spacing: 0.8px;
        text-transform: uppercase;
        opacity: 0;
        animation: fadeUp 0.5s ease 1s forwards;
    }
    .er-pill-dot {
        width: 5px; height: 5px;
        background: var(--accent);
        border-radius: 50%;
        box-shadow: 0 0 6px var(--accent);
        animation: pulse 2s infinite;
    }

    /* ── Empty state ── */
    .er-empty {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 80px 20px;
        opacity: 0;
        animation: fadeUp 0.6s ease 0.3s forwards;
    }
    .er-empty-icon {
        font-size: 40px;
        margin-bottom: 16px;
        filter: grayscale(0.4);
    }
    .er-empty-title {
        font-family: var(--mono);
        font-size: 16px;
        color: var(--text-muted);
        margin-bottom: 8px;
    }
    .er-empty-sub {
        font-size: 13px;
        color: var(--text-dim);
        text-align: center;
        max-width: 360px;
        line-height: 1.6;
    }

    /* ── Chat rows ── */
    .chat-row {
        display: flex;
        width: 100%;
        margin-bottom: 20px;
        animation: fadeUp 0.3s ease forwards;
        opacity: 0;
    }
    .chat-row.user { justify-content: flex-end; }
    .chat-row.ai   { justify-content: flex-start; gap: 12px; }

    /* ── AI avatar ── */
    .ai-avatar {
        width: 28px; height: 28px;
        background: var(--accent);
        border-radius: 6px;
        display: flex; align-items: center; justify-content: center;
        font-family: var(--mono);
        font-size: 9px; font-weight: 700;
        color: #fff;
        flex-shrink: 0;
        margin-top: 2px;
        box-shadow: 0 0 10px rgba(26,127,255,0.3);
    }

    /* ── Bubbles ── */
    .chat-bubble {
        max-width: 78%;
        padding: 14px 18px;
        font-size: 14.5px;
        line-height: 1.65;
    }
    .chat-bubble.user {
        background: var(--user-bg);
        border: 1px solid var(--user-border);
        border-radius: 16px 16px 4px 16px;
        color: #C8C8D8;
    }
    .chat-bubble.ai {
        background: transparent;
        color: var(--text);
        padding-left: 0;
    }
    .chat-bubble.ai p { margin: 0 0 10px 0; }
    .chat-bubble.ai p:last-child { margin-bottom: 0; }
    .chat-bubble.ai strong { color: #fff; font-weight: 600; }
    .chat-bubble.ai ul { padding-left: 18px; margin: 8px 0; }
    .chat-bubble.ai li { margin-bottom: 4px; }
    .chat-bubble.ai blockquote {
        border-left: 2px solid var(--accent);
        margin: 10px 0;
        padding: 8px 14px;
        background: var(--accent-glow);
        border-radius: 0 8px 8px 0;
        font-size: 13.5px;
        color: #B0C8E8;
    }

    /* ── Code blocks ── */
    .chat-bubble code {
        font-family: var(--mono);
        font-size: 12px;
        background: rgba(26,127,255,0.12);
        border: 1px solid rgba(26,127,255,0.2);
        padding: 2px 6px;
        border-radius: 4px;
        color: #7EC8FF;
    }
    .chat-bubble pre {
        background: #0D0D16 !important;
        border: 1px solid var(--border) !important;
        border-left: 2px solid var(--accent) !important;
        padding: 16px !important;
        border-radius: 8px !important;
        overflow-x: auto !important;
        margin: 12px 0 !important;
    }
    .chat-bubble pre code {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        color: #A8D8FF !important;
        font-size: 12.5px !important;
    }

    /* ── Divider between ai/user sections ── */
    .chat-row.ai + .chat-row.user,
    .chat-row.user + .chat-row.ai {
        margin-top: 4px;
    }

    /* ── Input area ── */
    [data-testid="stBottomBlock"],
    .stChatInputContainer,
    [data-testid="stChatInputContainer"] {
        background: transparent !important;
    }
    [data-testid="stBottomBlock"] {
        background: linear-gradient(to top, var(--bg) 70%, transparent) !important;
        padding-bottom: 24px !important;
    }
    [data-testid="stChatInput"] textarea {
        background: var(--surface2) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        padding: 14px 18px !important;
        font-family: var(--sans) !important;
        font-size: 14px !important;
        caret-color: var(--accent) !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        box-shadow: 0 4px 24px rgba(0,0,0,0.4) !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: var(--text-dim) !important;
    }
    [data-testid="stChatInput"] textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 2px rgba(26,127,255,0.2), 0 4px 24px rgba(0,0,0,0.4) !important;
    }
    /* Send button */
    [data-testid="stChatInput"] button {
        background: var(--accent) !important;
        border-radius: 8px !important;
        border: none !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stChatInput"] button:hover {
        background: var(--accent-dark) !important;
        box-shadow: 0 0 14px rgba(26,127,255,0.5) !important;
    }

    /* ── Spinner ── */
    .stSpinner > div > div {
        border-color: var(--accent) transparent transparent transparent !important;
    }
    .stSpinner p { color: var(--text-muted) !important; font-size: 13px !important; }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 4px; height: 4px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb {
        background: var(--surface2);
        border-radius: 2px;
    }
    ::-webkit-scrollbar-thumb:hover { background: var(--text-dim); }

    /* ── Animations ── */
    @keyframes revealTitle {
        from { width: 0; opacity: 0; }
        to   { width: 100%; opacity: 1; }
    }
    @keyframes fadeUp {
        from { opacity: 0; transform: translateY(10px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50%       { opacity: 0.4; }
    }
    </style>
    """, unsafe_allow_html=True)

inject_css()

# ── Markdown renderer ─────────────────────────────────────────────────────────
def render_md(text: str) -> str:
    return md_lib.markdown(
        text,
        extensions=["fenced_code", "tables", "nl2br", "sane_lists"]
    )

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:

    # Brand
    st.markdown("""
    <div class="er-brand">
        <div class="er-logo">E·R</div>
        <div class="er-brand-text">
            <div class="name">EduRag</div>
            <div class="tagline">RAG · Local Inference</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # New Chat
    st.markdown('<div class="new-chat-wrap">', unsafe_allow_html=True)
    if st.button("＋  New Chat", key="new_chat", use_container_width=True):
        _id = str(uuid.uuid4())
        st.session_state.current_chat = _id
        st.session_state.chats[_id] = []
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    # History
    if st.session_state.chats:
        st.markdown('<div class="er-section-label">Conversations</div>', unsafe_allow_html=True)
        st.markdown('<div class="chat-hist-wrap">', unsafe_allow_html=True)
        for cid, msgs in reversed(list(st.session_state.chats.items())):
            title = st.session_state.chat_titles.get(cid, "New conversation")
            title_short = title[:24] + "…" if len(title) > 24 else title
            is_active = cid == st.session_state.current_chat
            c1, c2 = st.columns([0.85, 0.15])
            with c1:
                btype = "primary" if is_active else "secondary"
                if st.button(f"{'▸ ' if is_active else '  '}{title_short}",
                             key=f"chat_{cid}", type=btype, use_container_width=True):
                    st.session_state.current_chat = cid
                    st.rerun()
            with c2:
                st.markdown('<div class="del-wrap">', unsafe_allow_html=True)
                if st.button("✕", key=f"del_{cid}", type="secondary"):
                    del st.session_state.chats[cid]
                    st.session_state.chat_titles.pop(cid, None)
                    if st.session_state.current_chat == cid:
                        _id = str(uuid.uuid4())
                        st.session_state.current_chat = _id
                        st.session_state.chats[_id] = []
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Footer info
    st.markdown("""
    <div style="position:absolute;bottom:0;left:0;right:0;
                padding:14px 18px;border-top:1px solid var(--border);
                background:var(--surface);">
        <div style="font-family:var(--mono);font-size:10px;color:var(--text-dim);
                    letter-spacing:0.5px;">
            llama3:8b · bge-m3 · Ollama
        </div>
        <div style="font-size:11px;color:var(--text-dim);margin-top:3px;">
            Local · Private · Offline
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── MAIN AREA ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="er-header">
    <div class="er-header-inner">
        <div>
            <div class="er-title">Edu<span>Rag</span></div>
            <div class="er-subtitle">RAG-Based AI Teaching Assistant &nbsp;·&nbsp; Semantic Video Search</div>
        </div>
        <div class="er-pill">
            <div class="er-pill-dot"></div>
            RAG Active
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Chat display ──────────────────────────────────────────────────────────────
active_chat = st.session_state.chats[st.session_state.current_chat]

if not active_chat:
    st.markdown("""
    <div class="er-empty">
        <div class="er-empty-icon">⚡</div>
        <div class="er-empty-title">Ask anything about your course</div>
        <div class="er-empty-sub">
            I'll search across all indexed video transcripts and return
            precise answers with video references and timestamps.
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    for msg in active_chat:
        role = msg["role"]
        html_content = render_md(msg["content"])
        if role == "ai":
            st.markdown(f"""
            <div class="chat-row ai">
                <div class="ai-avatar">AI</div>
                <div class="chat-bubble ai">{html_content}</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-row user">
                <div class="chat-bubble user">{html_content}</div>
            </div>""", unsafe_allow_html=True)

# ── Input ─────────────────────────────────────────────────────────────────────
user_query = st.chat_input("Ask about your course materials, videos, or topics…")

if user_query:
    # Auto-title
    if not active_chat:
        st.session_state.chat_titles[st.session_state.current_chat] = (
            user_query[:28] + "…" if len(user_query) > 28 else user_query
        )

    active_chat.append({"role": "user", "content": user_query})

    # Show user message immediately
    user_html = render_md(user_query)
    st.markdown(f"""
    <div class="chat-row user">
        <div class="chat-bubble user">{user_html}</div>
    </div>""", unsafe_allow_html=True)

    # Call backend
    with st.spinner("Searching knowledge base…"):
        try:
            response = process_query(user_query)
        except Exception as e:
            response = (
                f"**Connection Error**\n\n"
                f"Could not reach the RAG pipeline.\n\n`{e}`\n\n"
                "_Make sure Ollama is running: `ollama serve`_"
            )

    active_chat.append({"role": "ai", "content": response})
    st.rerun()