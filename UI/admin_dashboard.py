"""Server-side password gate. No analytics query runs before authentication."""
import hashlib
import hmac
import os
import threading
import time
import streamlit as st
from visitor_storage import request, TrackingUnavailable
_lock=threading.Lock()
_failures=[]

def password_matches(password):
    raw=os.getenv('EDURAG_ADMIN_PASSWORD','')
    expected=hashlib.sha256(raw.encode()).hexdigest() if len(raw)>=16 else os.getenv('EDURAG_ADMIN_PASSWORD_SHA256','')
    return len(expected)==64 and hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(),expected)

def dashboard():
    st.title('EduRag · Private admin')
    if len(os.getenv('EDURAG_ADMIN_PASSWORD','')) < 16 and not os.getenv('EDURAG_ADMIN_PASSWORD_SHA256'):
        st.info('Admin access requires a password of at least 16 characters in the server secrets.');return
    if not st.session_state.get('admin_authenticated'):
        with st.form('admin_login'):
            password=st.text_input('Admin password',type='password',max_chars=256)
            submit=st.form_submit_button('Sign in')
        if submit:
            now=time.monotonic()
            with _lock:
                _failures[:]=[t for t in _failures if now-t<600]
                blocked=len(_failures)>=10
                valid=not blocked and password_matches(password)
                if not valid and not blocked:_failures.append(now)
            if valid:
                st.session_state.admin_authenticated=True
                st.session_state.admin_expires=now+1800
                st.rerun()
            st.error('Sign-in unavailable. Try again later.' if blocked else 'Incorrect password.')
        return
    if time.monotonic()>st.session_state.get('admin_expires',0):
        st.session_state.admin_authenticated=False;st.rerun()
    left,right=st.columns(2)
    if left.button('Refresh reports'):st.rerun()
    if right.button('Sign out'):
        st.session_state.admin_authenticated=False;st.rerun()
    try:
        rows=[];offset=0
        while True:
            batch=request('GET','edurag_usage',params={'select':'*','order':'last_seen.desc','limit':'1000','offset':str(offset)},representation=True)
            rows.extend(batch)
            if len(batch)<1000:break
            offset+=1000
    except TrackingUnavailable:
        st.error('Reports could not load. Please retry.');return
    st.caption('Browser identities are estimates. Shared devices, cleared storage and multiple devices affect counts. Pending attempts can reflect interrupted requests. Token totals exclude unknown usage.')
    metrics=st.columns(4)
    metrics[0].metric('Browser users',len(rows))
    metrics[1].metric('Returning browsers',sum(r['visits']>1 for r in rows))
    metrics[2].metric('Visits',sum(r['visits'] for r in rows))
    metrics[3].metric('API attempts',sum(r['api_attempts'] for r in rows))
    more=st.columns(4)
    for col,label,key in zip(more,['Successful calls','Failed calls','Input tokens','Output tokens'],['successful_calls','failed_calls','input_tokens','output_tokens']):
        col.metric(label,sum(r[key] or 0 for r in rows))
    st.metric('Pending / interrupted attempts',sum(r['api_attempts']-r['successful_calls']-r['failed_calls'] for r in rows))
    if rows:
        import pandas as pd
        data=pd.DataFrame(rows).drop(columns=['id'])
        search=st.text_input('Find a name',max_chars=60)
        if search:data=data[data.display_name.str.contains(search,case=False,regex=False)]
        st.dataframe(data,width='stretch',hide_index=True)
    else:st.info('No registered visitors yet.')
