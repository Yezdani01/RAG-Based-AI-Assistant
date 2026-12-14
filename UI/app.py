"""EduRag conversational workspace."""
import os
import time
import uuid
from html import escape
from starters import pick_starters
import streamlit as st
from chat_storage import save_chat, delete_chat, load_all_chats
from process_incoming import QueryResult, DemoError, process_query_stream, retrieve, source_label

st.set_page_config(page_title='EduRag · Your learning companion', page_icon='✦', layout='wide', initial_sidebar_state='auto')
for key, value in {'chats': {}, 'chat_titles': {}, 'chat_order': [], 'theme': 'dark', 'renaming_chat': None}.items():
    if key not in st.session_state: st.session_state[key] = value
load_all_chats()
def new_chat():
    st.session_state.starters = pick_starters(st.session_state.get('starters', ()))
    cid = str(uuid.uuid4())
    st.session_state.current_chat = cid
    st.session_state.chats[cid] = []
    st.session_state.chat_titles[cid] = 'New Chat'
    st.session_state.chat_order.insert(0, cid)
if 'current_chat' not in st.session_state: new_chat()
dark = st.session_state.theme == 'dark'
bg, panel, card, text, muted, border, accent = ('#101216','#171a20','#1e222b','#f0f2f6','#a0a9ba','#2b313e','#a99cff') if dark else ('#f7f8fc','#ffffff','#eef0f8','#20263a','#626c82','#dce1ed','#6354ce')
st.markdown(f'''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"], [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {{background:{bg};color:{text};}}
html,body,p,h1,h2,h3,button,input,textarea {{font-family:'DM Sans',sans-serif;}}
[data-testid="stHeader"] {{background:{bg};}}
[data-testid="stMainBlockContainer"] {{max-width:920px;padding:3rem 2rem 2rem;}}
[data-testid="stSidebar"] {{background:{panel};border-right:1px solid {border};}}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{gap:.65rem;}}
p,h1,h2,h3,label,[data-testid="stWidgetLabel"] p {{color:{text};}}
[data-testid="stCaptionContainer"] p {{color:{muted};font-size:.82rem;}}
.stButton button,[data-testid="stPopover"] button,[data-testid="stFormSubmitButton"] button {{background:{panel};color:{text};border:1px solid {border};border-radius:12px;min-height:42px;transition:background .18s,border-color .18s,transform .18s;}}
.stButton button:hover,[data-testid="stPopover"] button:hover {{background:{card};border-color:{accent};transform:translateY(-1px);color:{text};}}
.stButton button[kind="primary"] {{background:{accent};border-color:{accent};color:{bg};font-weight:600;}}
.stButton button[kind="primary"] p {{color:{bg};}}
[data-testid="stSidebar"] .stButton button {{width:100%;justify-content:flex-start;}}
[data-testid="stPopoverBody"] {{background:{panel};border:1px solid {border};border-radius:16px;color:{text};box-shadow:0 14px 50px #0003;}}
[data-testid="stTextInput"] input,[data-testid="stChatInput"] textarea {{color:{text}!important;caret-color:{accent};background:transparent!important;}}
[data-testid="stTextInputRootElement"], [data-baseweb="input"], [data-baseweb="base-input"] {{background:{card}!important;border-color:{border}!important;border-radius:12px;}}
[data-testid="stChatInput"] {{background:{panel}!important;border:1px solid {border}!important;border-radius:20px!important;box-shadow:0 8px 30px #00000010;transition:border .2s,box-shadow .2s;}}
[data-testid="stChatInput"]:focus-within {{border-color:{accent}!important;box-shadow:0 0 0 3px {accent}20;}}
[data-testid="stChatInput"] textarea {{font-size:16px!important;color:{text}!important;}}
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] > div > div {{background:{panel}!important;}}
[data-testid="stTextInput"] input::placeholder, [data-testid="stChatInput"] textarea::placeholder {{color:{muted}!important;}}
[data-testid="stSidebarCollapseButton"] button,[data-testid="stExpandSidebarButton"] button {{color:{muted}!important;}}
[data-testid="stChatInputSubmitButton"] {{color:{accent}!important;}}
[data-testid="stChatMessage"] {{background:transparent;border-radius:18px;padding:1.2rem .6rem;animation:arrive .28s ease-out;}}
[data-testid="stChatMessage"] p {{line-height:1.8;font-size:16px;}}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {{background:{card};border:1px solid {border};}}
[data-testid="stExpander"] {{border:1px solid {border};border-radius:14px;background:{panel};}}
[data-testid="stExpander"] summary {{color:{muted};}}
[data-testid="stForm"] {{border:0;padding:.25rem;}}
.brand {{font-weight:700;font-size:1.45rem;letter-spacing:-.7px;color:{text};padding:10px 0;}}
.brand span {{color:{accent};}}
.eyebrow {{color:{accent};font-size:.75rem;letter-spacing:.16em;font-weight:700;text-transform:uppercase;}}
.hero {{padding:2vh 0 .25rem;text-align:center;animation:arrive .5s ease-out;}}
.hero .spark {{display:inline-grid;place-items:center;width:64px;height:64px;border:1px solid {accent}55;border-radius:22px;background:linear-gradient(135deg,{accent}25,{accent}05);color:{accent};font-size:2.1rem;margin-bottom:24px;}}
.hero h1 {{font-size:clamp(2rem,5vw,3.2rem);font-weight:600;letter-spacing:-1.8px;margin:12px 0;line-height:1.15;}}
.hero p {{color:{muted};max-width:460px;margin:0 auto;line-height:1.7;}}
.st-key-welcome_card {{max-width:520px;margin:1.5rem auto;padding:clamp(20px,4vw,36px);background:{panel};border:1px solid {border};border-radius:24px;box-shadow:0 16px 60px #00000010;animation:arrive .5s ease-out;}}
.st-key-welcome_card [data-testid="stTextInput"] input {{font-size:16px;}}
.st-key-welcome_card [data-testid="stFormSubmitButton"] button {{width:100%;background:{accent};border-color:{accent};min-height:48px;}}
.st-key-welcome_card [data-testid="stFormSubmitButton"] button p {{color:{bg};font-weight:600;}}
.welcome-intro {{max-width:560px;margin:0 auto;}}
.greeting {{color:{accent};font-size:clamp(1rem,2.5vw,1.25rem);font-weight:500;margin-bottom:12px;overflow-wrap:anywhere;}}
.topline {{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid {border};padding-bottom:16px;margin-bottom:16px;color:{muted};font-size:.85rem;}}
.badge {{border:1px solid {border};border-radius:30px;padding:5px 12px;color:{accent};font-size:.75rem;}}
.thinking {{display:flex;align-items:center;gap:12px;color:{muted};padding:12px 0;}}
.thinking .orb {{height:18px;width:18px;border-radius:50%;background:{accent};animation:breathe 1.3s ease-in-out infinite;}}
.thinking span {{background:linear-gradient(90deg,{muted} 20%,{text} 50%,{muted} 80%);background-size:200% auto;background-clip:text;-webkit-background-clip:text;color:transparent;animation:shimmer 2s linear infinite;}}
@keyframes shimmer {{to {{background-position:-200% center;}}}}
@keyframes breathe {{50% {{transform:scale(.65);opacity:.4;}}}}
@keyframes arrive {{from {{opacity:0;transform:translateY(8px);}}to {{opacity:1;transform:translateY(0);}}}}
@media(max-width:640px) {{[data-testid="stMainBlockContainer"] {{padding:2rem 1rem 1rem;}}.hero {{padding-top:4vh;}}.hero h1 {{letter-spacing:-1px;}}}}
@media(prefers-reduced-motion:reduce) {{*,*::before,*::after {{animation:none!important;transition:none!important;}}}}
[data-testid="stToolbarActions"],#MainMenu,footer,[data-testid="stAppDeployButton"] {{display:none;}}
.st-key-ideas button {{min-height:72px;text-align:left;justify-content:flex-start;padding:12px 18px;}}
.st-key-ideas button span[data-testid="stIconMaterial"] {{color:{accent};}}
.st-key-shuffle button {{border:0;background:transparent;min-height:32px;}}
.st-key-shuffle button p {{color:{accent};}}
@media(max-width:640px) {{.hero .spark, .topline {{display:none;}} .hero {{padding:0;}} .st-key-ideas button {{min-height:52px;}}}}
</style>''', unsafe_allow_html=True)


if st.query_params.get('page') == 'admin':
    from admin_dashboard import dashboard
    dashboard()
    st.stop()

from visitor_identity import browser_identity
from visitor_storage import configured, register, returning_visitor, TrackingUnavailable
if configured():
    identity = browser_identity(key='browser_identity',default={'browser_id':None},on_browser_id_change=lambda:None)
    if 'visitor_id' not in st.session_state:
        if identity.browser_id and st.session_state.get('checked_browser') != identity.browser_id:
            try:
                visitor = returning_visitor(identity.browser_id, str(uuid.uuid4()))
                st.session_state.checked_browser = identity.browser_id
                if visitor:
                    st.session_state.visitor_id = visitor['id']
                    st.session_state.display_name = visitor['display_name']
                    st.session_state.returning = True
                    st.rerun()
            except (TrackingUnavailable, ValueError):
                st.warning('We couldn’t restore your welcome just yet. Please try again.')
                if st.button('Try again', icon=':material/refresh:'): st.rerun()
                st.stop()
        st.markdown('<div class="topline"><span>✦ EduRag · Your learning companion</span><span class="badge">Grounded in your course</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="hero welcome-intro"><div class="spark">✦</div><div class="eyebrow">A little clarity. A lot of possibility.</div><h1>Your next discovery<br>starts here.</h1><p>A learning space built around you.<br>Let’s start with what we should call you.</p></div>', unsafe_allow_html=True)
        with st.container(key='welcome_card'):
            with st.form('welcome'):
                name=st.text_input('Your name or nickname',max_chars=60,placeholder='What should we call you?')
                st.caption('We’ll greet you by name and remember you on this browser. A nickname is welcome.')
                accepted=st.form_submit_button('Start learning →',type='primary',width='stretch',disabled=not bool(identity.browser_id))
            with st.expander('Your name & privacy', icon=':material/lock:'):
                st.caption('Other visitors cannot see your name.Your name is sent to EduRag AI through Groq with your questions for personalized replies. Chat text is not stored in this usage database. Anyone using this same browser may see your greeting.')
            if st.button('Light appearance' if dark else 'Dark appearance',icon=':material/light_mode:' if dark else ':material/dark_mode:',key='welcome_theme'):
                st.session_state.theme='light' if dark else 'dark';st.rerun()
        if accepted:
            import unicodedata
            name=' '.join(name.split())
            if not name or any(unicodedata.category(c).startswith('C') for c in name):
                st.error('Please enter a name or nickname.')
            else:
                try:
                    uuid.UUID(identity.browser_id)
                    st.session_state.visitor_id=register(identity.browser_id,name,str(uuid.uuid4()))
                    st.session_state.display_name=name
                    st.session_state.returning=False
                    st.rerun()
                except (TrackingUnavailable,ValueError):st.error('Could not save your visit. Please try again shortly.')
        st.stop()

with st.sidebar:
    st.markdown('<div class="brand">✦ Edu<span>Rag</span></div>',unsafe_allow_html=True)
    st.caption('A little clarity. A lot of possibility.')
    if st.session_state.get('display_name'):
        st.write('Welcome, ' + st.session_state.display_name)
    if st.button('New conversation',icon=':material/edit_square:',key='new_chat_btn',type='primary',use_container_width=True):
        new_chat();st.rerun()
    st.space('small')
    st.caption('YOUR CONVERSATIONS')
    for cid in list(st.session_state.chat_order):
        if cid not in st.session_state.chats: continue
        title=st.session_state.chat_titles[cid]
        left,right=st.columns([5,1],gap='small')
        with left:
            if st.button(title,key=f'chat_btn_{cid}',icon=':material/chat_bubble_outline:',use_container_width=True):
                st.session_state.current_chat=cid;st.rerun()
        with right:
            with st.popover('',icon=':material/more_horiz:',help='Conversation options'):
                if st.button('Rename',icon=':material/edit:',key=f'ren_{cid}'):
                    st.session_state.renaming_chat=cid;st.rerun()
                if st.button('Delete conversation',icon=':material/delete:',key=f'del_{cid}'):
                    delete_chat(cid)
                    del st.session_state.chats[cid]
                    st.session_state.chat_titles.pop(cid,None)
                    st.session_state.chat_order.remove(cid)
                    if st.session_state.current_chat==cid:new_chat()
                    st.rerun()
        if st.session_state.renaming_chat==cid:
            with st.form(f'rename_{cid}'):
                name=st.text_input('Conversation name',value=title,max_chars=80,key=f'ri_{cid}')
                if st.form_submit_button('Save name',icon=':material/check:'):
                    st.session_state.chat_titles[cid]=name.strip() or title
                    save_chat(cid,st.session_state.chats[cid],st.session_state.chat_titles[cid])
                    st.session_state.renaming_chat=None;st.rerun()
    st.divider()
    if st.button('Light appearance' if dark else 'Dark appearance',icon=':material/light_mode:' if dark else ':material/dark_mode:',key='theme_btn',use_container_width=True):
        st.session_state.theme='light' if dark else 'dark';st.rerun()
    st.caption('Private to this session. Chats clear when the session ends.')

st.markdown('<div class="topline"><span>Your learning workspace</span><span class="badge">Grounded in your course</span></div>',unsafe_allow_html=True)
cid=st.session_state.current_chat
messages=st.session_state.chats[cid]
prompt=None
if not messages:
    name = escape(st.session_state.get('display_name', ''))
    greeting = ('Welcome back, ' if st.session_state.get('returning') else 'Welcome, ') + name if name else 'Your next discovery starts here'
    st.markdown(f'<div class="hero"><div class="spark">✦</div><div class="greeting">{greeting}</div><h1>What would you like to learn?</h1><p>Ask a question or try one of these from your course.</p></div>',unsafe_allow_html=True)
    if st.button('More ideas',icon=':material/shuffle:',key='shuffle') or 'starters' not in st.session_state:
        st.session_state.starters = pick_starters(st.session_state.get('starters', ()))
    with st.container(key='ideas'):
        for i,(icon,q) in enumerate(st.session_state.starters):
            if i%2==0: cols=st.columns(2)
            if cols[i%2].button(q,icon=f':material/{icon}:',width='stretch',key=f'idea_{i}'):prompt=q
for message in messages:
    with st.chat_message(message['role'],avatar=':material/auto_awesome:' if message['role']=='assistant' else ':material/person:'):
        st.markdown(message['content'])
        if message.get('sources'):
            with st.expander('View supporting sources',icon=':material/library_books:'):
                for source in message['sources']:
                    st.markdown(f"**[{source['number']}] {source['label']}**")
                    st.write(source['text'])
        if message.get('video_links'):
            with st.expander('Watch the lecture',icon=':material/play_circle:'):
                for video in message['video_links']:st.link_button(f"{video['title']} · {video['start']}",video['link'])
with st.expander('Explore course materials',icon=':material/search:'):
    with st.form('source_search'):
        query=st.text_input('Search the course',placeholder='A concept, topic, or question…',max_chars=500)
        search=st.form_submit_button('Find sources')
    if search and query.strip():
        try:
            with st.spinner('Finding relevant passages…'):rows=retrieve(query,limit=3)
            for row in rows:st.markdown(f'**{source_label(row)}**');st.write(row['text'])
        except Exception:st.error('Search is temporarily unavailable. Please try again.')
if not os.getenv('GROQ_API_KEY','').strip():st.info('Course search is available. AI answers need the owner’s AI key.')
user_input=st.chat_input('Ask anything about your course…',max_chars=2000) or prompt
if user_input:
    if time.monotonic()-st.session_state.get('last_request_at',0)<10:
        st.warning('Please give the previous question a moment before asking another.');st.stop()
    st.session_state.last_request_at=time.monotonic()
    history=list(messages)
    with st.chat_message('user',avatar=':material/person:'):st.markdown(user_input)
    result=QueryResult()
    with st.chat_message('assistant',avatar=':material/auto_awesome:'):
        loading=st.empty()
        loading.markdown('<div class="thinking" role="status" aria-live="polite"><div class="orb"></div><span>Finding connections in your course…</span></div>',unsafe_allow_html=True)
        def stream_answer():
            first=True
            for chunk in process_query_stream(user_input,history=history,result=result,display_name=st.session_state.get('display_name'),visitor_id=st.session_state.get('visitor_id')):
                if first:loading.empty();first=False
                yield chunk
        try:st.write_stream(stream_answer())
        except DemoError as exc:loading.empty();st.error(str(exc));st.stop()
        except Exception:loading.empty();st.error('Something went wrong. Please try again.');st.stop()
        finally:loading.empty()
    messages.extend([{'role':'user','content':user_input},{'role':'assistant','content':result.answer,'sources':result.sources,'video_links':result.video_links}])
    if st.session_state.chat_titles[cid]=='New Chat':st.session_state.chat_titles[cid]=result.title
    save_chat(cid,messages,st.session_state.chat_titles[cid])
    st.session_state.chat_order.remove(cid);st.session_state.chat_order.insert(0,cid)
    st.rerun()
