# which layer refuses the token? prints status codes and error messages only, never values
import os, json, urllib.request, urllib.error, datetime as dt
T = os.environ['CF_TOKEN']; A = os.environ['CF_ACCOUNT'].strip()
print('PROBE token: stray spaces', T != T.strip(), '| length', len(T.strip()), '| account id length', len(A))
T = T.strip()
def go(name, path, body=None):
    q = urllib.request.Request('https://api.cloudflare.com/client/v4/' + path, json.dumps(body).encode() if body else None,
                               {'Authorization': 'Bearer ' + T, 'Content-Type': 'application/json', 'User-Agent': 'visitor-stats/1.0'})
    try: c, d = 200, json.load(urllib.request.urlopen(q, timeout=20))
    except urllib.error.HTTPError as e:
        c, s = e.code, e.read().decode()
        try: d = json.loads(s)
        except ValueError: d = {'errors': 'not json'}
    r = d.get('result')
    print('PROBE', name, '| HTTP', c, '| errors', json.dumps(d.get('errors'))[:260], '| items', len(r) if isinstance(r, list) else '-')
    return d
g = lambda n, q: go(n, 'graphql', {'query': q})
n = dt.datetime.now(dt.timezone.utc); s = (n - dt.timedelta(days=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
v = go('verify', 'user/tokens/verify').get('result') or {}
print('PROBE token status', v.get('status'), '| not before', v.get('not_before'), '| expires', v.get('expires_on'))
go('accounts list', 'accounts'); go('zones list', 'zones')
go('web analytics sites', 'accounts/%s/rum/site_info/list' % A)
g('graphql empty', '{viewer{__typename}}')
g('graphql account', '{viewer{accounts(filter:{accountTag:"%s"}){accountTag}}}' % A)
g('graphql visits', '{viewer{accounts(filter:{accountTag:"%s"}){rumPageloadEventsAdaptiveGroups(limit:5,filter:{datetime_geq:"%s"}){count}}}}' % (A, s))
