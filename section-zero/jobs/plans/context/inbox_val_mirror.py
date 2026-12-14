#!/usr/bin/env python3
"""inbox_val_mirror.py — keep the stage-inbox validator mirror equal to muse/sz-next (NOEMA-ROUTE-0030-1,
Ravi 2026-12-13 00:40 EST).

Why: stage_inbox.py validated teammates' fragments against work/alt-wt, a mirror frozen at
2026-12-11 21:15 EST (b056-060.json 9,974 bytes vs 362,894 on staging, no assets/ at all). Every
fragment built on CURRENT staging therefore showed "new" errors (missing PNGs that DO exist on sz-next,
stale beat contiguity) and was rejected. Noema's LAYER-B059-1 (a one-key edit) was refused for that,
and LAYER-B055-2 the same way at 19:11. The fault was the mirror, not her entry.

Fix: a dedicated mirror work/inbox-val whose every file is checked against the staging blob map
(hidden_files/stage/state.json 'rem', written by stage_writer). Files whose git-blob sha differs or are
missing are fetched by blob sha through gh.call (budget-gated, --max calls per run, default 60).
Seeding: hardlink-copies any local tree that already holds the right blob (no API call).

  inbox_val_mirror.py [--max 60] [--check]      -> prints {"stale": n, "fetched": n, "ok": bool}
"""
import os, sys, json, hashlib, base64, glob, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_gate  # GATE-FETCH-WIRE-0213: fetched blobs are completeness-checked before they enter the mirror

HERE = os.path.dirname(os.path.abspath(__file__))
POLISH = os.path.dirname(os.path.dirname(HERE))
MIRROR = os.environ.get('INBOX_VAL_ROOT') or os.path.join(POLISH, 'work', 'inbox-val')
STATE = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage/state.json')
SEEDS = [os.path.join(POLISH, 'work', d) for d in ('u04-staging', 'u03-staging', 'alt-wt')]
REPO = '/repos/hadi-nayebi/hadosh-production-contexts/git/blobs/'


def gsha(p):
    d = open(p, 'rb').read()
    return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


def rem():
    return json.load(open(STATE)).get('rem', {})


def stale_list(r):
    out = []
    for rel, sha in r.items():
        p = os.path.join(MIRROR, rel)
        if not os.path.isfile(p) or gsha(p) != sha:
            out.append(rel)
    return out


def place(rel, src):
    dst = os.path.join(MIRROR, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.lexists(dst): os.remove(dst)
    try: os.link(src, dst)
    except OSError: shutil.copyfile(src, dst)


def accept_fetch(sha, res):
    """GATE-FETCH-WIRE-0213 consumer gate: decode one fetched blob and refuse
    a truncated/mismatched fetch (fetch_gate.check_bytes vs declared size +
    expected git blob sha) instead of writing it into the validator mirror."""
    try: raw = base64.b64decode(res.get('content') or '', validate=False)
    except Exception as ex: return None, f'base64 decode {ex}'
    reasons = fetch_gate.check_bytes(raw, size=res.get('size'), git_blob_sha=sha)
    return (None, '; '.join(reasons)) if reasons else (raw, None)

def sync(maxcalls=60, check=False):
    r = rem()
    st = stale_list(r)
    fetched = seeded = 0
    errs = []
    for rel in st:
        sha = r[rel]
        for s in SEEDS:                                   # free: a local tree already has this blob
            p = os.path.join(s, rel)
            if os.path.isfile(p) and gsha(p) == sha:
                if not check: place(rel, p)
                seeded += 1; break
        else:
            if check or fetched >= maxcalls:
                continue
            sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
            import gh
            os.environ.setdefault('GH_CALLER', 'inbox_val_mirror')
            code, res = gh.call('GET', REPO + sha)
            fetched += 1
            if code != 200 or not isinstance(res, dict) or 'content' in res and res.get('encoding') != 'base64':
                errs.append(f'{rel}: GET blob {code}'); continue
            raw, ferr = accept_fetch(sha, res)
            if ferr:
                errs.append(f'{rel}: fetch refused {ferr}'); continue
            dst = os.path.join(MIRROR, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.lexists(dst): os.remove(dst)
            open(dst, 'wb').write(raw)
    left = stale_list(r) if not check else st
    return {'mirror': MIRROR, 'files': len(r), 'stale_before': len(st), 'seeded': seeded, 'fetched': fetched,
            'stale_after': len(left), 'stale_sample': left[:8], 'errors': errs[:8], 'ok': not left}


def test():
    full = b'x' * 600_000
    sha = hashlib.sha1(b'blob %d\0' % len(full) + full).hexdigest()
    good = {'content': base64.b64encode(full).decode(), 'size': len(full), 'encoding': 'base64'}
    trunc = {'content': base64.b64encode(full[:524_288]).decode(), 'size': len(full), 'encoding': 'base64'}
    raw, err = accept_fetch(sha, good); ok_good = raw == full and err is None
    raw2, err2 = accept_fetch(sha, trunc); ok_trunc = raw2 is None and 'truncated' in (err2 or '')
    print('GATE-FETCH-WIRE-0213 consumer complete', 'PASS' if ok_good else 'FAIL',
          '| truncated refused', 'PASS' if ok_trunc else 'FAIL', err2)
    return ok_good and ok_trunc

if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--test']:
        sys.exit(0 if test() else 1)
    mx = int(a[a.index('--max') + 1]) if '--max' in a else 60
    print(json.dumps(sync(mx, '--check' in a)))
