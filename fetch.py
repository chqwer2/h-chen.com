# reads visits per country from Cloudflare Web Analytics; prints totals only
import os, json, urllib.request, urllib.error, datetime as dt
T = os.environ['CF_TOKEN'].strip()
def call(path, body=None):
    q = urllib.request.Request('https://api.cloudflare.com/client/v4/' + path, json.dumps(body).encode() if body else None,
                               {'Authorization': 'Bearer ' + T, 'Content-Type': 'application/json'})
    try:
        return json.load(urllib.request.urlopen(q, timeout=30))
    except urllib.error.HTTPError as e:
        return {'errors': 'HTTP %d %s' % (e.code, e.read().decode()[:300])}
def gql(q, v=None):
    return call('graphql', {'query': q, 'variables': v or {}})
print('token set:', bool(T), '| token check:', (call('user/tokens/verify').get('result') or {}).get('status'), flush=True)
ids = [os.environ['CF_ACCOUNT'].strip()]
now = dt.datetime.now(dt.timezone.utc); f = '%Y-%m-%dT%H:%M:%SZ'
Q = '''query($a:string!,$s:Time!,$e:Time!){viewer{accounts(filter:{accountTag:$a}){
 c:rumPageloadEventsAdaptiveGroups(limit:500,filter:{datetime_geq:$s,datetime_leq:$e}){count avg{sampleInterval} sum{visits} dimensions{countryName requestHost}}}}}'''
for i in ids:
    for days in (7, 3, 1):
        d = gql(Q, {'a': i, 's': (now - dt.timedelta(days=days)).strftime(f), 'e': now.strftime(f)})
        if d.get('errors'):
            print(days, 'days:', json.dumps(d['errors'])[:400]); continue
        rows = [x for a in d['data']['viewer']['accounts'] for x in a['c']]
        print('RESULT', json.dumps({'days': days, 'rows': [[x['dimensions']['countryName'], x['dimensions']['requestHost'], x['count'], x["sum"]["visits"], x["avg"]["sampleInterval"]] for x in rows]}))
