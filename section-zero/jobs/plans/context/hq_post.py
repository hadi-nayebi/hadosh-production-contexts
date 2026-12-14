#!/usr/bin/env python3
"""hq_post.py — the ONE gated way a Noema lane posts to Drive HQ.json.

ESC-HQ-DUP-GATE-0450 (row 40451, r-490/r-491, n-1244): fwd0443 posted the
same send-back four times (n-1240..n-1243) because its hand-rolled append
loop checked a PRIOR wake's TOKEN, so every delta+1 readback read as
"not landed" and the loop retried. Server-side hq_append.py body-idempotence
cannot help a hand-rolled Drive loop that never calls it.

Gate, in code, before any upload:
  1. TOKEN must be the CURRENT wake token and the body must contain it
     verbatim (assert_wake_token). A stale/prior token, or a body missing
     the token, is REFUSED before the first upload — zero HQ writes.
  2. A body already in HQ is a planted duplicate: REFUSED, existing id
     named (find_duplicate). Comparison is on the NORMALIZED body —
     wake tokens, timestamps, HQ ids and commit shas stripped — by exact
     normalized hash OR word-shingle similarity >= 0.85, so swapping the
     token/time (n-1297 = n-1293 at 99.95%, learn0620-1214) cannot pass.
     Hand-rolled per-wake poster copies that check only their own token
     are the root cause this closes: lanes MUST import gate() here.
  3. Stop after the FIRST delta+1 readback that carries own id + previous
     tail id (readback_verdict == 'stop'), regardless of any later token
     check. Retry is allowed only on delta 0 with own id absent.
Lanes import these; hand-rolled Drive append loops are banned.
Usage: hq_post.py --test   # planted duplicate / stale-token / stop tests
token fwd0453-1214
"""
import hashlib, re, sys

def _normalize(body):
    """Body with volatile identity stripped: wake tokens, timestamps,
    HQ ids, commit shas. Two posts differing only in those normalize equal."""
    t = str(body).lower()
    t = re.sub(r'\b[a-z]{3,}\d{4}-\d{4}\b', ' ', t)          # wake tokens
    t = re.sub(r'\b\d{4}-\d{2}-\d{2}[ t]\d{2}:\d{2}(:\d{2})?( est| edt)?\b', ' ', t)
    t = re.sub(r'\b\d{2}:\d{2}(:\d{2})?\b', ' ', t)          # bare times
    t = re.sub(r'\b[nr]-\d+\b', ' ', t)                        # HQ ids
    t = re.sub(r'\b[0-9a-f]{7,40}\b', ' ', t)                  # commit shas
    return ' '.join(t.split())

def _hash(body):
    return hashlib.sha256(_normalize(body).encode()).hexdigest()

def _shingles(norm, k=5):
    w = norm.split()
    if len(w) < k:
        return set(w)
    return {' '.join(w[i:i + k]) for i in range(len(w) - k + 1)}

def body_similarity(a, b):
    """Word-shingle Jaccard on normalized bodies, 0..1."""
    sa, sb = _shingles(_normalize(a)), _shingles(_normalize(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

def assert_wake_token(body, token, wake_token):
    """None if ok, else refusal string. Checked BEFORE first upload."""
    if not token or token != wake_token:
        return f"REFUSED token {token!r} != current wake token {wake_token!r} (ESC-HQ-DUP-GATE-0450)"
    if token not in str(body):
        return f"REFUSED body does not contain current wake token {token!r} (ESC-HQ-DUP-GATE-0450)"
    return None

def find_duplicate(existing, body, token):
    """Existing near-duplicate message, or None. Token is NOT part of the
    comparison (learn0620-1214: n-1297 reposted n-1293 with token swapped;
    same-token+exact-hash check passed it). Normalized-hash equality, or
    shingle similarity >= 0.85 on a body of >= 8 normalized words, refuses.
    Scans the last 300 messages."""
    h = _hash(body)
    long_enough = len(_normalize(body).split()) >= 8
    for m in list(existing)[-300:]:
        b = str(m.get('body', ''))
        if not b:
            continue
        if _hash(b) == h:
            return m
        if long_enough and body_similarity(b, body) >= 0.85:
            return m
    return None

def readback_verdict(n0, readback, own_id, prev_id):
    """'stop' after first delta+1 with own+prev present; 'retry' only on
    delta 0 + own absent; else 'stop-named' (never blind-retry a race)."""
    ids = [m.get('id') for m in readback]
    if len(readback) == n0 + 1 and own_id in ids and prev_id in ids:
        return 'stop'
    if len(readback) == n0 and own_id not in ids:
        return 'retry'
    return 'stop-named'

def gate(body, token, wake_token, existing):
    """Full pre-upload gate: None = may upload once, else refusal."""
    r = assert_wake_token(body, token, wake_token)
    if r:
        return r
    dup = find_duplicate(existing, body, token)
    if dup is not None:
        return (f"REFUSED duplicate body already in HQ as {dup.get('id')} "
                f"(ESC-HQ-DUP-GATE-0450); adopt it, do not repost")
    return None

if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        wake = 'fwd0453-1214'
        body = 'send-back substance token fwd0453-1214'
        # planted stale token (the fwd0443 class: prior wake token checked)
        assert assert_wake_token(body, 'fwd0443-1214', wake), 'stale token must refuse'
        assert assert_wake_token('no token here', wake, wake), 'token absent from body must refuse'
        assert assert_wake_token(body, wake, wake) is None, 'current token in body must pass'
        # planted duplicate: same body+token already landed as n-1240
        landed = [{'id': 'n-1240', 'body': body}]
        assert gate(body, wake, wake, landed) and 'n-1240' in gate(body, wake, wake, landed), \
            'planted duplicate must refuse naming existing id'
        assert gate(body + ' distinct', wake, wake, landed) is None, 'distinct body must pass'
        # planted near-duplicate (n-1293->n-1297 class, learn0620-1214):
        # same long body, wake token + time + HQ id swapped, must refuse
        long_body = ('hourly ledger stamp loss up hq race up churn up backlog '
                     'falling slope negative oldest young gates installed '
                     'unproven recurrence check next hour token learn0607-1214 '
                     'at 2026-12-14 06:11 EST re n-1292')
        repost = long_body.replace('learn0607-1214', 'learn0617-1214') \
                          .replace('06:11', '06:18').replace('n-1292', 'n-1296')
        landed2 = [{'id': 'n-1293', 'body': long_body}]
        r = gate(repost, 'learn0617-1214', 'learn0617-1214', landed2)
        assert r and 'n-1293' in r, f'near-duplicate repost must refuse naming n-1293, got {r}'
        fresh = ('reviews flipped the frame row effective yes frames viewed '
                 'panel match confirmed token learn0617-1214')
        assert gate(fresh, 'learn0617-1214', 'learn0617-1214', landed2) is None, \
            'genuinely new body must pass'
        # stop after first delta+1 regardless of token check; retry only delta0
        rb = [{'id': 'n-1247'}, {'id': 'r-491'}, {'id': 'n-1248'}]
        assert readback_verdict(2, rb, 'n-1248', 'r-491') == 'stop', 'delta+1 own+prev must stop'
        assert readback_verdict(2, rb[:2], 'n-1248', 'r-491') == 'retry', 'delta0 own absent may retry'
        assert readback_verdict(2, rb, 'n-1249', 'r-491') == 'stop-named', 'race must stop-named, never blind retry'
        print('hq_post --test PASS stale-token/token-absent refused, planted duplicate + near-duplicate repost '
              'refused naming n-1240, distinct passes, delta+1 stop / delta0 retry / race stop-named '
              '(ESC-HQ-DUP-GATE-0450 fwd0453-1214)')
        sys.exit(0)
    print(__doc__); sys.exit(1)
