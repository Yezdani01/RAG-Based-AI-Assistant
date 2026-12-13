import streamlit as st
import uuid
import re
import json
import os
import time
from chat_storage import save_chat, load_chat, load_all_chats, delete_chat
from process_incoming import process_query_stream, clear_memory, QueryResult, DemoError, retrieve, source_label





def render_video_links(video_links):
    if not video_links:
        return
    with st.expander("Watch supporting lecture clips"):
        for video in video_links:
            st.link_button(f"{video['title']} · {video['start']}", video['link'])
        first = video_links[0]
        st.video(first['link'], start_time=int(first['link'].split('t=')[-1]))


def render_sources(sources):
    if sources:
        with st.expander("Sources used in this answer"):
            for source in sources:
                st.markdown(f"**[{source['number']}] {source['label']}**")
                st.write(source['text'])


# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="EduRag - AI Teaching Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="auto"
)

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
if "chats" not in st.session_state:
    stored_chats = sorted(
        load_all_chats(),
        key=lambda x: x.get("updated_at", ""),
        reverse=True          # ← newest first from disk
    )
    st.session_state.chats = {
        chat["chat_id"]: chat["messages"]
        for chat in stored_chats
    }
    st.session_state.chat_titles = {
        chat["chat_id"]: chat["title"]
        for chat in stored_chats
    }
    # Keep an ordered list so we can control recency easily
    st.session_state.chat_order = [chat["chat_id"] for chat in stored_chats]

if "current_chat" not in st.session_state:
    chat_id = str(uuid.uuid4())
    st.session_state.current_chat = chat_id
    st.session_state.chats[chat_id] = [{
        "role": "assistant",
        "content": "Hi, I am **EduRag** 👋\n\nI am here to help you with your **studies**.\n\nAsk me anything from your course materials."
    }]
    st.session_state.chat_titles[chat_id] = "New Chat"
    if "chat_order" not in st.session_state:
        st.session_state.chat_order = [chat_id]
    elif chat_id not in st.session_state.chat_order:
        st.session_state.chat_order.insert(0, chat_id)

if "chat_order" not in st.session_state:
    st.session_state.chat_order = list(st.session_state.chats.keys())

if "theme"          not in st.session_state: st.session_state.theme          = "dark"
if "chat_titles"    not in st.session_state: st.session_state.chat_titles    = {}
if "menu_open_for"  not in st.session_state: st.session_state.menu_open_for  = None
if "renaming_chat"  not in st.session_state: st.session_state.renaming_chat  = None


def auto_title(text):
    text = re.sub(r"[^\w\s]", "", text).strip()
    words = text.split()[:5]
    title = " ".join(words)
    if len(text.split()) > 5:
        title += "..."
    return title if title else "New Chat"


def bump_to_top(cid):
    """Move a chat id to the front of chat_order (most recent)."""
    order = st.session_state.chat_order
    if cid in order:
        order.remove(cid)
    order.insert(0, cid)
    st.session_state.chat_order = order


# ─────────────────────────────────────────────────────────────────────────────
# THEME
# ─────────────────────────────────────────────────────────────────────────────
dark = st.session_state.theme == "dark"

if dark:
    BG      = "#1C1C1E";  SB_BG = "#161618";  S2 = "#2C2C2E";  S3 = "#3A3A3C"
    BDR     = "rgba(255,255,255,0.08)";  TEXT = "#F5F5F5";  MUTED = "#98989E"
    ACC     = "#992C40";  AG = "rgba(207,102,121,0.15)";  AG2 = "rgba(207,102,121,0.08)"
    ADARK   = "#5E1B29";  CODE_BG = "#0D0D0F";  CODE_C = "#E5C07B";  AVATAR = "#CF6679"
    DROP_BG = "#2C2C2E";  SHADOW = "rgba(0,0,0,0.5)"
    THINKING_BG = "#317293"; THINKING_BORDER = "rgba(207,102,121,0.3)"
else:
    BG      = "#FFFFFF";  SB_BG = "#F9F9F9";  S2 = "#F0F0F0";  S3 = "#E8E8E8"
    BDR     = "rgba(0,0,0,0.08)";  TEXT = "#1C1C1E";  MUTED = "#6C6C70"
    ACC     = "#CF6679";  AG = "rgba(207,102,121,0.12)";  AG2 = "rgba(207,102,121,0.06)"
    ADARK   = "#B5566A";  CODE_BG = "#F5F5F7";  CODE_C = "#C0392B";  AVATAR = "#CF6679"
    DROP_BG = "#FFFFFF";  SHADOW = "rgba(0,0,0,0.12)"
    THINKING_BG = "#fdf5f6"; THINKING_BORDER = "rgba(207,102,121,0.2)"

# ─────────────────────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

/* ════════════════════════════════════════════
   GLOBAL
   ════════════════════════════════════════════ */
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {{
    font-family: 'Inter', -apple-system, sans-serif !important;
    background: {BG} !important;
    color: {TEXT} !important;
    -webkit-font-smoothing: antialiased;
}}
#MainMenu, footer,
[data-testid="stDecoration"],
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"] {{
    display: none !important;
    visibility: hidden !important;
}}
[data-testid="stToolbar"] {{
    background: transparent !important; border: none !important;
}}

[data-testid="stExpandSidebarButton"] {{ display: block !important; }}

/* ════════════════════════════════════════════
   SIDEBAR
   ════════════════════════════════════════════ */
[data-testid="stSidebar"] {{
    background: {SB_BG} !important;
    border-right: 1px solid {BDR} !important;
}}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{
    font-family: 'Inter', -apple-system, sans-serif !important;
}}
[data-testid="stSidebar"] h2 {{
    font-size: 15px !important; font-weight: 600 !important; color: {TEXT} !important;
    margin: 0 !important; padding: 16px 16px 4px !important; letter-spacing: -0.2px !important;
}}
[data-testid="stSidebar"] .stCaption p {{
    font-size: 11px !important; color: {MUTED} !important;
    padding: 0 16px 10px !important; margin: 0 !important;
}}
[data-testid="stSidebar"] hr {{
    border: none !important; border-top: 1px solid {BDR} !important; margin: 6px 0 !important;
}}
[data-testid="stSidebar"] h3 {{
    font-size: 11px !important; font-weight: 500 !important; color: {MUTED} !important;
    text-transform: uppercase !important; letter-spacing: 0.6px !important;
    padding: 10px 16px 4px !important; margin: 0 !important;
}}

/* ALL sidebar buttons — ghost base */
[data-testid="stSidebar"] .stButton > button {{
    background: transparent !important; color: {TEXT} !important;
    border: none !important; border-radius: 8px !important;
    font-size: 13px !important; font-weight: 400 !important;
    padding: 6px 12px !important; width: 100% !important;
    text-align: left !important; justify-content: flex-start !important;
    overflow: hidden !important; text-overflow: ellipsis !important;
    white-space: nowrap !important; height: 34px !important;
    transition: background 0.1s ease !important; letter-spacing: -0.1px !important;
    display: flex !important; align-items: center !important;
}}
[data-testid="stSidebar"] .stButton > button:hover {{ background: {S2} !important; }}
[data-testid="stSidebar"] .stButton > button:active {{
    background: {S3} !important; transform: scale(0.985) !important;
}}

/* Active chat */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: {S2} !important; color: {TEXT} !important; font-weight: 500 !important;
    border-left: 2px solid {ACC} !important; border-radius: 0 8px 8px 0 !important;
    padding-left: 10px !important;
}}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{ background: {S3} !important; }}

/* New chat button */
.sb-newchat .stButton > button {{
    background: {AG2} !important; color: {TEXT} !important;
    font-weight: 500 !important; border: 1px solid {AG} !important; border-radius: 8px !important;
}}
.sb-newchat .stButton > button:hover {{ background: {AG} !important; border-color: {ACC} !important; }}

/* Theme button */
.sb-theme .stButton > button {{ color: {MUTED} !important; font-size: 12px !important; }}
.sb-theme .stButton > button:hover {{ background: {S2} !important; color: {TEXT} !important; }}

/* ════════════════════════════════════════════
   CHAT ROW + THREE-DOT MENU
   ════════════════════════════════════════════ */
.chat-row {{
    display: flex !important;
    align-items: center !important;
    border-radius: 8px !important;
    position: relative !important;
    margin: 1px 0 !important;
}}
/* ⋯ hidden by default */
.chat-row .menu-btn .stButton > button {{
    opacity: 0 !important;
    pointer-events: none !important;
    padding: 0 4px !important;
    width: 28px !important; min-width: 28px !important; height: 28px !important;
    font-size: 18px !important; font-weight: 900 !important;
    border-radius: 6px !important; justify-content: center !important;
    flex-shrink: 0 !important; color: {MUTED} !important;
    transition: opacity 0.15s, background 0.15s !important;
}}
/* Reveal on hover or when row is active */
.chat-row:hover .menu-btn .stButton > button,
.chat-row.row-active .menu-btn .stButton > button {{
    opacity: 1 !important;
    pointer-events: auto !important;
}}
.chat-row .menu-btn .stButton > button:hover {{
    background: {S3} !important; color: {TEXT} !important;
}}
.chat-row .title-btn {{ flex: 1; min-width: 0; }}
.chat-row .title-btn .stButton > button {{
    width: 100% !important; max-width: 100% !important;
}}

/* Dropdown */
.chat-dropdown {{
    background: {DROP_BG};
    border: 1px solid {BDR};
    border-radius: 10px;
    box-shadow: 0 8px 28px {SHADOW};
    overflow: hidden;
    margin: 0 4px 6px 4px;
    animation: dropIn 0.13s ease;
}}
.chat-dropdown .stButton > button {{
    background: transparent !important; color: {TEXT} !important;
    border: none !important; border-radius: 0 !important;
    font-size: 13px !important; font-weight: 400 !important;
    text-align: left !important; justify-content: flex-start !important;
    padding: 10px 14px !important; height: 40px !important;
    width: 100% !important; letter-spacing: 0 !important;
}}
.chat-dropdown .stButton > button:hover {{ background: {S2} !important; }}
.dd-delete .stButton > button {{ color: #FF453A !important; }}
.dd-delete .stButton > button:hover {{ background: rgba(255,69,58,0.1) !important; }}

/* Rename input */
.rename-wrap .stTextInput input {{
    background: {S2} !important; color: {TEXT} !important;
    border: 1px solid {ACC} !important; border-radius: 6px !important;
    font-size: 13px !important; padding: 5px 10px !important;
    box-shadow: 0 0 0 2px {AG} !important;
}}

/* ════════════════════════════════════════════
   MAIN CONTENT
   ════════════════════════════════════════════ */
.block-container {{
    max-width: 900px !important; padding-top: 3.5rem !important;
    padding-bottom: 110px !important; padding-left: 24px !important;
    padding-right: 24px !important; margin: 0 auto !important;
}}
.er-header {{
    text-align: center; padding: 40px 0 20px;
    border-bottom: 1px solid {BDR}; margin-bottom: 24px;
}}
.er-title {{
    font-size: clamp(26px, 4vw, 34px); font-weight: 600; color: {TEXT};
    letter-spacing: -0.6px; margin-bottom: 6px; line-height: 1.1;
}}
.er-title span {{ color: {ACC}; }}
.er-subtitle {{ font-size: 14px; color: {MUTED}; font-weight: 400; line-height: 1.5; }}
.er-pill {{
    display: inline-flex; align-items: center; gap: 6px; background: {AG2};
    border: 1px solid {AG}; border-radius: 999px; padding: 4px 12px;
    font-size: 11px; color: {ACC}; margin-top: 10px; letter-spacing: 0.3px; font-weight: 500;
}}
.er-dot {{
    width: 6px; height: 6px; background: {ACC}; border-radius: 50%;
    box-shadow: 0 0 6px {ACC}; animation: pulse 2s ease-in-out infinite; flex-shrink: 0;
}}
.er-empty {{
    display: flex; flex-direction: column; align-items: center;
    padding: 72px 24px; text-align: center;
}}
.er-empty-icon  {{ font-size: 44px; margin-bottom: 18px; }}
.er-empty-title {{
    font-size: 20px; font-weight: 600; color: {TEXT};
    margin-bottom: 10px; letter-spacing: -0.4px;
}}
.er-empty-sub {{ font-size: 14px; color: {MUTED}; max-width: 380px; line-height: 1.65; }}

/* ════════════════════════════════════════════
   THINKING / LOADING INDICATOR
   Shows while the stream hasn't started yet
   ════════════════════════════════════════════ */
.edurag-thinking {{
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 12px 16px;
    background: {THINKING_BG};
    border: 1px solid {THINKING_BORDER};
    border-radius: 12px;
    margin: 4px 0 8px 0;
    max-width: 260px;
}}
.edurag-thinking-text {{
    font-size: 13px;
    color: {MUTED};
    font-weight: 400;
    letter-spacing: 0.1px;
}}
.thinking-dots {{
    display: flex;
    gap: 4px;
    align-items: center;
}}
.thinking-dots span {{
    width: 6px; height: 6px;
    background: {ACC};
    border-radius: 50%;
    animation: thinkBounce 1.2s ease-in-out infinite;
    display: inline-block;
}}
.thinking-dots span:nth-child(2) {{ animation-delay: 0.2s; }}
.thinking-dots span:nth-child(3) {{ animation-delay: 0.4s; }}

/* Streaming cursor blink at end of streamed text */
.streaming-cursor {{
    display: inline-block;
    width: 2px; height: 14px;
    background: {ACC};
    margin-left: 2px;
    animation: cursorBlink 0.8s step-end infinite;
    vertical-align: middle;
    border-radius: 1px;
}}

/* ════════════════════════════════════════════
   CHAT MESSAGES
   ════════════════════════════════════════════ */
[data-testid="stChatMessage"] {{
    background: transparent !important; padding: 12px 0 !important;
    border: none !important; animation: fadeUp 0.2s ease forwards;
}}
[data-testid="stChatMessage"] [data-testid="chatAvatarIcon-assistant"] {{
    background: {AVATAR} !important; border: none !important;
}}
[data-testid="stChatMessage"] [data-testid="chatAvatarIcon-user"] {{
    background: {S3} !important; border: none !important;
}}
[data-testid="stChatMessage"] .stMarkdown p {{
    font-size: 15px !important; line-height: 1.7 !important;
    color: {TEXT} !important; font-weight: 400 !important;
}}
[data-testid="stChatMessage"] strong {{ font-weight: 600 !important; color: {TEXT} !important; }}
[data-testid="stChatMessage"] li {{
    font-size: 15px !important; line-height: 1.7 !important; color: {TEXT} !important;
}}
[data-testid="stChatMessage"] code {{
    font-family: 'SF Mono', 'Fira Code', monospace !important; font-size: 12.5px !important;
    background: {S2} !important; border: 1px solid {BDR} !important;
    padding: 2px 6px !important; border-radius: 4px !important; color: {ACC} !important;
}}
[data-testid="stChatMessage"] pre {{
    background: {CODE_BG} !important; border: 1px solid {BDR} !important;
    padding: 16px !important; border-radius: 10px !important;
    overflow-x: auto !important; margin: 12px 0 !important;
}}
[data-testid="stChatMessage"] pre code {{
    background: transparent !important; border: none !important;
    padding: 0 !important; color: {CODE_C} !important; font-size: 13px !important;
}}
[data-testid="stChatMessage"] blockquote {{
    border-left: 3px solid {BDR} !important; margin: 12px 0 !important;
    padding: 8px 16px !important; color: {MUTED} !important;
}}
[data-testid="stChatMessage"] .stMarkdown {{ max-width: 680px; }}

/* ════════════════════════════════════════════
   CHAT INPUT
   ════════════════════════════════════════════ */
[data-testid="stBottomBlock"] {{
    background: linear-gradient(to top, {BG} 60%, transparent) !important;
    padding-bottom: 24px !important;
}}
[data-testid="stChatInput"] {{
    background: {SB_BG} !important; border: 1px solid {BDR} !important;
    border-radius: 12px !important; overflow: hidden !important;
    box-shadow: 0 1px 4px rgba(0,0,0,{'0.3' if dark else '0.06'}) !important;
    transition: border-color 0.15s, box-shadow 0.15s !important;
}}
[data-testid="stChatInput"]:focus-within {{
    border-color: {ACC} !important; box-shadow: 0 0 0 2px {AG} !important;
}}
[data-testid="stChatInput"] textarea {{
    background: transparent !important; color: {TEXT} !important; border: none !important;
    padding: 14px 16px !important; font-size: 15px !important; caret-color: {ACC} !important;
    box-shadow: none !important; resize: none !important; outline: none !important;
}}
[data-testid="stChatInput"] textarea::placeholder {{ color: {MUTED} !important; font-size: 14px !important; }}
[data-testid="stChatInput"] button {{
    background: {ACC} !important; border: none !important; border-radius: 8px !important;
    margin: 6px 8px 6px 0 !important; padding: 8px 10px !important; transition: all 0.15s !important;
}}
[data-testid="stChatInput"] button:hover {{
    background: {ADARK} !important; box-shadow: 0 0 10px {AG} !important;
}}
[data-testid="stChatInput"] button svg {{ fill: #fff !important; color: #fff !important; }}

/* Spinner */
.stSpinner > div > div {{ border-color: {ACC} transparent transparent transparent !important; }}
.stSpinner p {{ color: {MUTED} !important; font-size: 13px !important; }}

/* Scrollbar */
::-webkit-scrollbar {{ width: 4px; height: 4px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: {S3}; border-radius: 4px; }}

/* ════════════════════════════════════════════
   KEYFRAMES
   ════════════════════════════════════════════ */
@keyframes pulse {{
    0%,100% {{ opacity: 1; box-shadow: 0 0 6px {ACC}; }}
    50%      {{ opacity: 0.4; box-shadow: 0 0 2px {ACC}; }}
}}
@keyframes fadeUp {{
    from {{ opacity: 0; transform: translateY(5px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes dropIn {{
    from {{ opacity: 0; transform: translateY(-5px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes thinkBounce {{
    0%, 80%, 100% {{ transform: translateY(0); opacity: 0.4; }}
    40%            {{ transform: translateY(-5px); opacity: 1; }}
}}
@keyframes cursorBlink {{
    0%, 100% {{ opacity: 1; }}
    50%       {{ opacity: 0; }}
}}
@media (max-width: 900px) {{
    .block-container {{
        max-width: 100% !important; padding-left: 14px !important; padding-right: 14px !important;
    }}
}}
[data-testid="stSidebar"] .stButton > button {{ min-height: 44px !important; font-size: 14px !important; }}
[data-testid="stSidebar"] .stCaption p {{ font-size: 13px !important; }}
[data-testid="stSidebar"] h3 {{ font-size: 14px !important; }}
[data-testid="stChatMessage"] {{ min-width: 0; overflow-wrap: anywhere; }}
[data-testid="stChatMessage"] p {{ font-size: 16px; }}
@media (max-width: 640px) {{
    .er-title {{ font-size: 32px !important; }}
    .er-subtitle {{ font-size: 14px !important; }}
    .block-container {{ padding-top: 3rem !important; }}
    .menu-btn .stButton > button {{ opacity: 1 !important; pointer-events: auto !important; }}
}}
@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation: none !important; transition: none !important; }}
}}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:

    st.markdown("## 🎓 EduRag")
    st.caption("RAG Based AI Teaching Assistant")
    st.caption("Chats stay in this browser session and clear when it ends.")
    if st.button("Toggle light / dark", key="theme_btn"):
        st.session_state.theme = "light" if dark else "dark"
        st.rerun()

    # ── NEW CHAT ──
    if st.button("＋  New Chat", key="new_chat_btn", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.current_chat = new_id
        st.session_state.chats[new_id] = [{
            "role": "assistant",
            "content": "Hi, I am **EduRag** 👋\n\nI am here to help you with your **studies**.\n\nAsk me anything from your course materials."
        }]
        st.session_state.chat_titles[new_id] = "New Chat"
        bump_to_top(new_id)          # newest appears at top immediately
        st.session_state.menu_open_for = None
        st.session_state.renaming_chat = None
        st.rerun()

    st.divider()

    # # ── THEME ──
    # st.markdown('<div class="sb-theme">', unsafe_allow_html=True)
    # if st.session_state.theme == "light":
    #     if st.button("🌙  Dark mode", key="theme_btn", use_container_width=True):
    #         st.session_state.theme = "dark"; st.rerun()
    # else:
    #     if st.button("☀️  Light mode", key="theme_btn", use_container_width=True):
    #         st.session_state.theme = "light"; st.rerun()

    # st.divider()
    st.markdown("### Recents")

    # ── CHAT LIST — newest first via chat_order ──
    # Only show chats that still exist in chats dict (guards against stale order)
    ordered_ids = [c for c in st.session_state.chat_order if c in st.session_state.chats]

    for i, cid in enumerate(ordered_ids):
        title       = st.session_state.chat_titles.get(cid, f"Chat {i+1}")
        short       = (title[:26] + "…") if len(title) > 26 else title
        is_active   = cid == st.session_state.current_chat
        menu_open   = st.session_state.menu_open_for == cid
        is_renaming = st.session_state.renaming_chat == cid

        # ── RENAME MODE ──
        if is_renaming:
            new_name = st.text_input(
                "Rename", value=title, key=f"ri_{cid}",
                label_visibility="collapsed"
            )
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✓ Save", key=f"rsave_{cid}", use_container_width=True):
                    name = new_name.strip() or title
                    st.session_state.chat_titles[cid] = name
                    save_chat(cid, st.session_state.chats.get(cid, []), name)
                    st.session_state.renaming_chat = None
                    st.session_state.menu_open_for = None
                    st.rerun()
            with c2:
                if st.button("✕ Cancel", key=f"rcancel_{cid}", use_container_width=True):
                    st.session_state.renaming_chat = None
                    st.session_state.menu_open_for = None
                    st.rerun()
            continue

        # ── NORMAL ROW ──
        row_cls = "row-active" if is_active else ""

        col_title, col_menu = st.columns([5, 1])

        with col_title:
            if st.button(
                short,
                key=f"chat_btn_{cid}",
                type="primary" if is_active else "secondary",
                use_container_width=True
            ):
                st.session_state.current_chat = cid
                st.session_state.menu_open_for = None
                st.rerun()

        with col_menu:
            if st.button("⋯", key=f"menu_{cid}"):
                st.session_state.menu_open_for = None if menu_open else cid
                st.rerun()


        # ── DROPDOWN ──
        if menu_open:

            if st.button("✏️Rename", key=f"ren_{cid}", use_container_width=True):
                st.session_state.renaming_chat = cid
                st.session_state.menu_open_for = None
                st.rerun()

            if st.button("🗑Delete", key=f"del_{cid}", use_container_width=True):
                # ── Delete from disk FIRST (fix: was missing before) ──
                clear_memory(cid)
                delete_chat(cid)

                # Remove from session state
                del st.session_state.chats[cid]
                st.session_state.chat_titles.pop(cid, None)
                if cid in st.session_state.chat_order:
                    st.session_state.chat_order.remove(cid)
                st.session_state.menu_open_for = None

                # Switch active chat if needed
                if st.session_state.current_chat == cid:
                    remaining = [c for c in st.session_state.chat_order if c in st.session_state.chats]
                    if remaining:
                        st.session_state.current_chat = remaining[0]
                    else:
                        nid = str(uuid.uuid4())
                        st.session_state.current_chat = nid
                        st.session_state.chats[nid] = [{
                            "role": "assistant",
                            "content": "Hi, I am **EduRag** 👋\n\nAsk me anything from your course materials."
                        }]
                        st.session_state.chat_titles[nid] = "New Chat"
                        st.session_state.chat_order.insert(0, nid)
                st.rerun()



# ─────────────────────────────────────────────────────────────────────────────
# MAIN — HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="er-header">
    <div class="er-title">Edu<span>Rag</span></div>
    <div class="er-subtitle">RAG-Based AI Teaching Assistant · Semantic Search</div>
    <div class="er-pill">Course-grounded learning</div>
</div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# RENDER HISTORY
# ─────────────────────────────────────────────────────────────────────────────
current_chat_messages = st.session_state.chats[st.session_state.current_chat]

if not current_chat_messages:
    st.markdown("""
    <div class="er-empty">
        <div class="er-empty-icon">⚡</div>
        <div class="er-empty-title">What do you want to learn today?</div>
        <div class="er-empty-sub">
            Ask me anything about your course materials. I'll search the indexed
            content and give you precise answers with page references.
        </div>
    </div>""", unsafe_allow_html=True)
else:
    for msg in current_chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            render_sources(msg.get("sources", []))
            # Render saved video links with embedded player
        saved_links = msg.get("video_links", [])
        if saved_links:
            render_video_links(saved_links)


# ─────────────────────────────────────────────────────────────────────────────
# INPUT + STREAMING
# ─────────────────────────────────────────────────────────────────────────────
if not os.getenv("GROQ_API_KEY", "").strip():
    st.info("Course search is ready to explore. AI answers will be enabled once the demo owner adds a Groq API key.")

with st.expander("Explore the course materials", expanded=not bool(os.getenv("GROQ_API_KEY", "").strip())):
    st.caption("Search 8 Stanford lectures and 5 Machine Learning units. No AI key required.")
    with st.form("source_search"):
        source_query = st.text_input("Search the course", placeholder="Try: attention mechanism or overfitting", max_chars=500)
        search_clicked = st.form_submit_button("Find sources")
    if search_clicked and source_query.strip():
        try:
            with st.spinner("Searching course materials…"):
                found = retrieve(source_query, limit=3)
            for source in found:
                st.markdown(f"**{source_label(source)}**")
                st.write(source["text"])
        except Exception:
            st.error("Course search could not load. Please try again shortly.")

user_input = st.chat_input("Ask about Machine Learning or Transformers…", max_chars=2000)
if user_input:
    if not os.getenv("GROQ_API_KEY", "").strip():
        st.warning("AI answers need a Groq API key. Use Find sources above to explore the course for now.")
        st.stop()
    now = time.monotonic()
    if now - st.session_state.get("last_request_at", 0) < 10:
        st.warning("Please wait a few seconds before asking another question.")
        st.stop()
    st.session_state.last_request_at = now
    cid = st.session_state.current_chat
    history = list(current_chat_messages)
    current_chat_messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    result = QueryResult()
    with st.chat_message("assistant"):
        try:
            st.write_stream(process_query_stream(user_input, chat_id=cid, history=history, result=result))
        except DemoError as exc:
            current_chat_messages.pop()
            st.error(str(exc))
            st.stop()
        except Exception:
            current_chat_messages.pop()
            st.error("Something went wrong. Please try again shortly.")
            st.stop()
    if st.session_state.chat_titles.get(cid) in (None, "", "New Chat"):
        st.session_state.chat_titles[cid] = result.title or auto_title(user_input)
    current_chat_messages.append({"role": "assistant", "content": result.answer,
                                  "video_links": result.video_links, "sources": result.sources})
    save_chat(cid, current_chat_messages, st.session_state.chat_titles[cid])
    bump_to_top(cid)
    st.rerun()
