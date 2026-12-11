#!/usr/bin/env python3
"""ctx_write.py BEAT PASS JOB  — write plans/context/<BEAT>.json into the beat's `context`
block of its fragment JSON on branch muse/sz-context and commit "CTX <PASS> <BEAT>".
Single source = the scene JSON. Never touches the live branch. Serialised with flock.
Future beats with no fragment entry yet get a stub {id, status:'planned', context} in the
collection fragment (created if missing; not included by the root until the beat is built).
"""
import sys, os, json, base64, fcntl, re, time
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
R = '/repos/hadi-nayebi/hadosh-production-contexts'
LIVE, BR = 'muse/section-zero-polish', 'muse/sz-context'
PFX = 'section-zero/muse-polish/system/scenes/section-zero/'
CTX = os.path.expanduser('~/workspace/section-zero/polish/plans/context')
COLL = [(1,5),(6,10),(11,15),(16,20),(21,25),(26,30),(31,35),(36,40),(41,45),(46,50),
        (51,55),(56,60),(61,65),(66,70),(71,75),(76,80),(81,85),(86,90),(91,95),(96,100),(101,105),(106,110)]

def call(m, p, body=None):
    for i in range(3):
        st, b = gh.call(m, p, body) if body is not None else gh.call(m, p)
        if st in (403, 502, 503) and not (isinstance(b, dict) and b.get('message')):
            time.sleep(10); continue
        return st, b
    return st, b

def frag_for(beat):
    n = int(re.match(r'B(\d+)', beat).group(1))
    for a, z in COLL:
        if a <= n <= z: return 'b%03d-%03d.json' % (a, z)
    raise SystemExit('no collection for ' + beat)

def main(beat, pss, job):
    src = os.path.join(CTX, beat + '.json')
    ctx = json.load(open(src))
    lock = open(os.path.join(CTX, '.ctx_write.lock'), 'w')
    fcntl.flock(lock, fcntl.LOCK_EX)
    st, b = call('GET', R + '/branches/' + BR)
    if st == 404:
        st, l = call('GET', R + '/branches/' + LIVE); assert st == 200, l
        st, r = call('POST', R + '/git/refs', {'ref': 'refs/heads/' + BR, 'sha': l['commit']['sha']})
        assert st == 201, r
    frag = frag_for(beat); path = PFX + frag
    st, f = call('GET', R + '/contents/' + path + '?ref=' + BR)
    if st == 200:
        d = json.loads(base64.b64decode(f['content'])); sha = f['sha']
    elif st == 404:
        d = {'_readme': 'Context-only collection: beats planned, not built. Not included by the root until built.', 'beats': []}; sha = None
    else:
        raise SystemExit('GET fragment %s %s' % (st, f))
    beats = d.setdefault('beats', [])
    hit = [x for x in beats if x.get('id') == beat]
    if hit: hit[0]['context'] = ctx
    else:
        beats.append({'id': beat, 'status': 'planned', 'context': ctx})
        beats.sort(key=lambda x: (int(re.match(r'B(\d+)', x['id']).group(1)), x['id']))
    body = {'message': 'CTX %s %s (%s)' % (pss, beat, job), 'branch': BR,
            'content': base64.b64encode((json.dumps(d, indent=1, ensure_ascii=False) + '\n').encode()).decode()}
    if sha: body['sha'] = sha
    st, r = call('PUT', R + '/contents/' + path, body)
    assert st in (200, 201), (st, r)
    print(json.dumps({'commit': r['commit']['sha'], 'file': path, 'beat': beat, 'new_beat_stub': not hit}))

if __name__ == '__main__':
    main(*sys.argv[1:4])
