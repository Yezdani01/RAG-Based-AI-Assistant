"""Session-only demo chats. Never expose or overwrite the archived personal chats."""
from copy import deepcopy
from datetime import datetime, timezone
import streamlit as st

def _store():
    if 'private_chat_store' not in st.session_state:
        st.session_state.private_chat_store = {}
    return st.session_state.private_chat_store

def save_chat(chat_id, messages, title='New Chat'):
    _store()[chat_id] = {'chat_id': chat_id, 'title': title, 'messages': deepcopy(messages),
                       'updated_at': datetime.now(timezone.utc).isoformat()}

def load_chat(chat_id):
    return deepcopy(_store().get(chat_id))

def load_all_chats():
    return deepcopy(list(_store().values()))

def delete_chat(chat_id):
    return _store().pop(chat_id, None) is not None
