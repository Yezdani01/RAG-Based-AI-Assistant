"""Private server-side analytics. Credentials never reach browser components."""
import os
import uuid
import hashlib
import httpx
import logging

_client = httpx.Client(timeout=8, limits=httpx.Limits(
    max_connections=15, max_keepalive_connections=10,
))

class TrackingUnavailable(Exception): pass

def configured():
    return bool(os.getenv('SUPABASE_URL') and os.getenv('SUPABASE_SECRET_KEY'))

def request(method, table, *, params=None, data=None, representation=False):
    try:
        r=_client.request(method,os.environ['SUPABASE_URL'].rstrip('/')+'/rest/v1/'+table,
                headers={'apikey':os.environ['SUPABASE_SECRET_KEY'],
                         'Authorization':'Bearer '+os.environ['SUPABASE_SECRET_KEY'],
                         'Prefer':'return=representation' if representation else 'return=minimal'},
                params=params,json=data)
        r.raise_for_status()
        return r.json() if representation else None
    except Exception as exc:
        response=getattr(exc,'response',None)
        code=None
        if response is not None:
            try: code=response.json().get('code')
            except Exception: pass
        logging.getLogger(__name__).warning('Database request failed: table=%s status=%s code=%s',table,getattr(response,'status_code',None),code)
        raise TrackingUnavailable('Usage storage is temporarily unavailable. Please try again shortly.') from exc

def register(browser_id,name,visit_id):
    from datetime import datetime,timezone
    digest=hashlib.sha256(browser_id.encode()).hexdigest()
    # Upsert browser identity; the name never determines the unique visitor count.
    try:
        r=_client.post(os.environ['SUPABASE_URL'].rstrip('/')+'/rest/v1/edurag_visitors',
                params={'on_conflict':'browser_hash'},headers={'apikey':os.environ['SUPABASE_SECRET_KEY'],
                'Authorization':'Bearer '+os.environ['SUPABASE_SECRET_KEY'],
                'Prefer':'resolution=merge-duplicates,return=representation'},
                json={'browser_hash':digest,'display_name':name,'last_seen':datetime.now(timezone.utc).isoformat()})
        r.raise_for_status(); visitor=r.json()[0]['id']
        request('POST','edurag_visits',data={'id':visit_id,'visitor_id':visitor})
        return visitor
    except Exception as exc:raise TrackingUnavailable('Could not save your visit. Please try again.') from exc

def returning_visitor(browser_id, visit_id):
    """Restore only the visitor belonging to this browser's opaque identifier."""
    uuid.UUID(browser_id)
    digest = hashlib.sha256(browser_id.encode()).hexdigest()
    rows = request('GET', 'edurag_visitors', params={
        'browser_hash': 'eq.' + digest, 'select': 'id,display_name', 'limit': '1'
    }, representation=True)
    if not rows:
        return None
    visitor = rows[0]
    from datetime import datetime, timezone
    request('PATCH', 'edurag_visitors', params={'id': 'eq.' + visitor['id']},
            data={'last_seen': datetime.now(timezone.utc).isoformat()})
    request('POST', 'edurag_visits', data={'id': visit_id, 'visitor_id': visitor['id']})
    return visitor


def start_call(visitor_id):
    call_id=str(uuid.uuid4())
    request('POST','edurag_api_calls',data={'id':call_id,'visitor_id':visitor_id,'status':'attempted'})
    return call_id

def finish_call(call_id,status,usage=None):
    from datetime import datetime,timezone
    data={'status':status,'finished_at':datetime.now(timezone.utc).isoformat()}
    if usage:data.update(input_tokens=usage.prompt_tokens,output_tokens=usage.completion_tokens)
    request('PATCH','edurag_api_calls',params={'id':'eq.'+call_id},data=data)
