from pathlib import Path
import os
import sys
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'UI'))
import process_incoming as engine


@pytest.fixture(autouse=True)
def isolate_browser_tracking(monkeypatch):
    import visitor_storage
    monkeypatch.setattr(visitor_storage, 'configured', lambda: False)


def test_missing_key_never_calls_provider(monkeypatch):
    monkeypatch.delenv('GROQ_API_KEY', raising=False)
    with patch.object(engine, 'OpenAI') as client:
        with pytest.raises(engine.DemoError, match='not configured'):
            list(engine.process_query_stream('What is overfitting?'))
        client.assert_not_called()


def test_lecture_numbers_skip_five():
    links = engine.video_links([{'source': 'video', 'lecture_id': 5, 'title': 'Stanford CME295 Transformers & LLMs 6', 'start': 62}])
    assert links[0]['link'] == 'https://www.youtube.com/watch?v=k5Fh-UgTuCo&t=62'


def test_concurrent_quota_and_daily_limit(monkeypatch, tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    monkeypatch.setenv('EDURAG_QUOTA_PATH', str(tmp_path / 'quota.sqlite3'))
    monkeypatch.setenv('DEMO_REQUESTS_PER_MINUTE', '5')
    monkeypatch.setenv('DEMO_REQUESTS_PER_DAY', '6')
    monkeypatch.setenv('DEMO_TOKENS_PER_MINUTE', '7200')
    monkeypatch.setenv('DEMO_TOKENS_PER_DAY', '160000')
    with ThreadPoolExecutor(max_workers=20) as pool:
        admitted = list(pool.map(
            lambda index: engine.reserve_request(900, str(index), now=100), range(100)
        ))
    assert sum(admitted) == 5
    assert engine.reserve_request(900, 'visitor', now=161)
    assert not engine.reserve_request(900, 'visitor', now=222)
    assert engine.reserve_request(900, 'visitor', now=86561)


def test_browser_and_token_limits(monkeypatch, tmp_path):
    monkeypatch.setenv('EDURAG_QUOTA_PATH', str(tmp_path / 'quota.sqlite3'))
    monkeypatch.setenv('DEMO_TOKENS_PER_MINUTE', '2500')
    assert engine.reserve_request(1000, 'visitor', now=100)
    assert engine.reserve_request(1000, 'visitor', now=101)
    assert not engine.reserve_request(100, 'visitor', now=102)
    assert not engine.reserve_request(600, 'other', now=102)
    assert engine.reserve_request(500, 'other', now=103)


def test_chat_sessions_are_separate():
    a = AppTest.from_file(str(ROOT / 'UI/app.py')).run(timeout=30)
    assert not a.exception
    assert not a.session_state['private_chat_store']
    a.session_state['private_chat_store']['secret'] = {'title': 'Private test'}
    b = AppTest.from_file(str(ROOT / 'UI/app.py')).run(timeout=30)
    assert not b.exception
    assert 'secret' not in b.session_state['private_chat_store']
    assert a.session_state['current_chat'] != b.session_state['current_chat']
    old = a.session_state['current_chat']
    a.button(key='new_chat_btn').click().run()
    assert a.session_state['current_chat'] != old
    a.button(key='theme_btn').click().run()
    assert a.session_state['theme'] == 'light'
    assert not a.exception


def test_plain_stream_and_request_local_results(monkeypatch):
    monkeypatch.setenv('GROQ_API_KEY', 'test-placeholder')
    row = {'source': 'pdf', 'file_name': 'Notes.pdf', 'page': 2, 'text': 'Overfitting means fitting noise.', 'semantic_score': .9, 'lexical_score': .6}
    class FakeStream:
        def __enter__(self): return iter([SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=t))]) for t in ['Fits noise. ', '【1】']])
        def __exit__(self, *args): pass
    class FakeClient:
        def __init__(self, **kwargs):
            assert kwargs['base_url'] == 'https://api.groq.com/openai/v1'
            self.chat = SimpleNamespace(completions=SimpleNamespace(create=lambda **kwargs: FakeStream()))
        def __enter__(self): return self
        def __exit__(self, *args): pass
    monkeypatch.setattr(engine, 'OpenAI', FakeClient)
    monkeypatch.setattr(engine, 'retrieve', lambda *args: [row])
    monkeypatch.setattr(engine, 'reserve_request', lambda *args: True)
    first, second = engine.QueryResult(), engine.QueryResult()
    assert ''.join(engine.process_query_stream('Overfitting?', result=first)) == 'Fits noise. 【1】'
    assert first.answer == 'Fits noise. [1]'
    assert first.sources[0]['label'] == 'Notes.pdf, page 2'
    assert second.answer == '' and second.sources == []


def test_provider_quota_falls_back_and_pauses_requests(monkeypatch):
    monkeypatch.setattr(engine, '_provider_cooldown', 0.0)
    monkeypatch.setenv('GROQ_API_KEY', 'test-placeholder')
    monkeypatch.setattr(engine, 'reserve_request', lambda *args: True)
    monkeypatch.setattr(engine, 'retrieve', lambda *args: [{'source': 'pdf', 'file_name': 'Notes.pdf', 'page': 1, 'text': 'Notes', 'semantic_score': .9, 'lexical_score': .6}])
    import httpx
    def fail(**kwargs):
        raise engine.RateLimitError('secret-provider-detail', response=httpx.Response(429, request=httpx.Request('GET', 'https://example.com')), body=None)
    with patch.object(engine, 'OpenAI', side_effect=fail) as provider:
        for _ in range(2):
            result = engine.QueryResult()
            answer = ''.join(engine.process_query_stream('Overfitting?', result=result))
            assert 'relevant passage' in answer
            assert 'secret-provider-detail' not in answer
            assert result.sources[0]['label'] == 'Notes.pdf, page 1'
        assert provider.call_count == 1


def test_local_budget_falls_back_without_provider_call(monkeypatch):
    monkeypatch.setenv('GROQ_API_KEY', 'test-placeholder')
    monkeypatch.setattr(engine, 'reserve_request', lambda *args: False)
    monkeypatch.setattr(engine, 'retrieve', lambda *args: [{
        'source': 'pdf', 'file_name': 'Notes.pdf', 'page': 1, 'text': 'Relevant notes.',
        'semantic_score': .9, 'lexical_score': .6,
    }])
    with patch.object(engine, 'OpenAI') as provider:
        result = engine.QueryResult()
        assert 'Relevant notes.' in ''.join(engine.process_query_stream('Overfitting?', result=result))
        assert result.sources[0]['label'] == 'Notes.pdf, page 1'
        provider.assert_not_called()


def test_real_retrieval():
    for question, expected in [('What is overfitting?', 'overfit'), ('Explain self attention', 'attention'), ('What is a confusion matrix?', 'confusion')]:
        rows = engine.retrieve(question, limit=3)
        assert any(expected in r['text'].lower() for r in rows), question


def test_rename_and_delete_chat():
    app = AppTest.from_file(str(ROOT / 'UI/app.py')).run(timeout=30)
    cid = app.session_state['current_chat']
    app.button(key=f'ren_{cid}').click().run()
    app.text_input(key=f'ri_{cid}').input('Exam revision')
    next(b for b in app.button if b.label == 'Save name').click().run()
    assert app.session_state['chat_titles'][cid] == 'Exam revision'
    app.button(key=f'del_{cid}').click().run()
    assert cid not in app.session_state['chats']
    assert cid not in app.session_state['private_chat_store']
    assert app.session_state['current_chat'] != cid
    assert not app.exception


def test_starters_rotate_without_sending_messages():
    app = AppTest.from_file(str(ROOT / 'UI/app.py')).run(timeout=30)
    def ideas():
        return {app.button(key=f'idea_{i}').label for i in range(4)}
    first = ideas()
    app.button(key='shuffle').click().run()
    assert len(first) == 4 and first.isdisjoint(ideas())
    second = ideas()
    app.button(key='new_chat_btn').click().run()
    assert second.isdisjoint(ideas())
    assert not any(app.session_state['chats'].values())


def test_course_prompt_pool_and_theme_stability():
    from starters import POOLS
    assert len({q for pool in POOLS.values() for q in pool}) == 100
    app = AppTest.from_file(str(ROOT / 'UI/app.py')).run(timeout=30)
    before = app.session_state['starters']
    app.button(key='theme_btn').click().run()
    assert before == app.session_state['starters']


def test_api_usage_records_one_attempt_and_one_outcome(monkeypatch):
    import visitor_storage as storage
    calls=[]
    monkeypatch.setattr(storage,'request',lambda method,table,**kwargs:calls.append((method,table,kwargs)))
    call_id=storage.start_call('visitor-test')
    storage.finish_call(call_id,'succeeded',SimpleNamespace(prompt_tokens=120,completion_tokens=42))
    assert calls[0][2]['data']['status']=='attempted'
    assert calls[1][2]['params']=={'id':'eq.'+call_id}
    assert calls[1][2]['data']['input_tokens']==120
    assert calls[1][2]['data']['output_tokens']==42
    assert 'display_name' not in calls[0][2]['data']


def test_identity_answer_does_not_call_provider(monkeypatch):
    with patch.object(engine,'OpenAI') as client:
        text=''.join(engine.process_query_stream('hey who am i',display_name='Amina'))
        assert 'Amina' in text
        client.assert_not_called()


def test_admin_gate_queries_nothing_before_login(monkeypatch):
    import admin_dashboard as admin
    monkeypatch.setenv('EDURAG_ADMIN_PASSWORD_SHA256','a'*64)
    with patch.object(admin,'request') as query:
        app=AppTest.from_file(str(ROOT/'UI/app.py'))
        app.query_params['page']='admin'
        app.run(timeout=30)
        assert not app.exception
        query.assert_not_called()
        assert not any('Browser users' in str(m) for m in app.metric)


def test_admin_password_check(monkeypatch):
    monkeypatch.delenv('EDURAG_ADMIN_PASSWORD', raising=False)
    import hashlib
    import admin_dashboard as admin
    monkeypatch.setenv('EDURAG_ADMIN_PASSWORD_SHA256',hashlib.sha256(b'long-test-password').hexdigest())
    assert admin.password_matches('long-test-password')
    assert not admin.password_matches('wrong')


def test_admin_totals_and_logout(monkeypatch):
    import admin_dashboard as admin
    monkeypatch.setenv('EDURAG_ADMIN_PASSWORD_SHA256','a'*64)
    row={'id':'private-id','display_name':'Private test','first_seen':'2026-12-14','last_seen':'2026-12-14','visits':3,'api_attempts':5,'successful_calls':3,'failed_calls':1,'input_tokens':900,'output_tokens':120}
    monkeypatch.setattr(admin,'request',lambda *a,**kw:[row])
    import time
    app=AppTest.from_file(str(ROOT/'UI/app.py'))
    app.query_params['page']='admin'
    app.session_state['admin_authenticated']=True
    app.session_state['admin_expires']=time.monotonic()+100
    app.run(timeout=30)
    assert not app.exception
    metrics={m.label:m.value for m in app.metric}
    assert metrics['Returning browsers']=='1'
    assert metrics['Pending / interrupted attempts']=='1'
    assert metrics['Input tokens']=='900'
    next(b for b in app.button if b.label=='Sign out').click().run()
    assert not app.metric


def test_welcome_and_returning_browser(monkeypatch):
    import visitor_storage as storage
    import visitor_identity
    monkeypatch.setattr(storage, 'configured', lambda: True)
    monkeypatch.setattr(visitor_identity, 'browser_identity', lambda **kw: SimpleNamespace(browser_id='0c511902-0123-4567-89ab-123456789abc'))
    with patch.object(storage, 'returning_visitor', return_value=None) as restore, patch.object(storage, 'register', return_value='visitor-test') as register:
        app = AppTest.from_file(str(ROOT/'UI/app.py')).run(timeout=30)
        app.button(key='welcome_theme').click().run()
        assert app.session_state['theme'] == 'light'
        app.text_input[0].input('Amina <3')
        next(b for b in app.button if b.label=='Start learning →').click().run()
        assert not app.exception
        assert any('Welcome, Amina &lt;3' in m.value for m in app.markdown)
        app.button(key='new_chat_btn').click().run()
        assert restore.call_count == 1 and register.call_count == 1
    with patch.object(storage, 'returning_visitor', return_value={'id':'visitor-test','display_name':'Amina'}) as restore:
        returning = AppTest.from_file(str(ROOT/'UI/app.py')).run(timeout=30)
        assert not returning.exception
        assert any('Welcome back, Amina' in m.value for m in returning.markdown)
        returning.button(key='theme_btn').click().run()
        assert restore.call_count == 1


def test_restore_visitor_is_scoped_to_browser(monkeypatch):
    import visitor_storage as storage
    import hashlib
    browser='0c511902-0123-4567-89ab-123456789abc'
    with patch.object(storage,'request',side_effect=[[{'id':'known','display_name':'Amina'}],None,None]) as req:
        assert storage.returning_visitor(browser,'visit')['display_name']=='Amina'
        assert req.call_args_list[0].kwargs['params']['browser_hash']=='eq.'+hashlib.sha256(browser.encode()).hexdigest()
        assert req.call_args_list[2].kwargs['data']=={'id':'visit','visitor_id':'known'}
    with patch.object(storage,'request',return_value=[]) as req:
        assert storage.returning_visitor(browser,'visit') is None
        assert req.call_count==1
