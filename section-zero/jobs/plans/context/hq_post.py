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
  2. A body already in HQ (same wake token + same body hash) is a planted
     duplicate: REFUSED, existing id named (find_duplicate).
  3. Stop after the FIRST delta+1 readback that carries own id + previous
     tail id (readback_verdict == 'stop'), regardless of any later token
     check. Retry is allowed only on delta 0 with own id absent.
Lanes import these; hand-rolled Drive append loops are banned.
Usage: hq_post.py --test   # planted duplicate / stale-token / stop tests
token fwd0453-1214
"""
import hashlib, sys

def _hash(body):
    return hashlib.sha256(' '.join(str(body).split()).encode()).hexdigest()

def assert_wake_token(body, token, wake_token):
    """None if ok, else refusal string. Checked BEFORE first upload."""
    if not token or token != wake_token:
        return f"REFUSED token {token!r} != current wake token {wake_token!r} (ESC-HQ-DUP-GATE-0450)"
    if token not in str(body):
        return f"REFUSED body does not contain current wake token {token!r} (ESC-HQ-DUP-GATE-0450)"
    return None

def find_duplicate(existing, body, token):
    """Existing message with same token+body-hash, or None (planted dup)."""
    h = _hash(body)
    for m in existing:
        b = str(m.get('body', ''))
        if token in b and _hash(b) == h:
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
        # stop after first delta+1 regardless of token check; retry only delta0
        rb = [{'id': 'n-1247'}, {'id': 'r-491'}, {'id': 'n-1248'}]
        assert readback_verdict(2, rb, 'n-1248', 'r-491') == 'stop', 'delta+1 own+prev must stop'
        assert readback_verdict(2, rb[:2], 'n-1248', 'r-491') == 'retry', 'delta0 own absent may retry'
        assert readback_verdict(2, rb, 'n-1249', 'r-491') == 'stop-named', 'race must stop-named, never blind retry'
        print('hq_post --test PASS stale-token/token-absent refused, planted duplicate '
              'refused naming n-1240, distinct passes, delta+1 stop / delta0 retry / race stop-named '
              '(ESC-HQ-DUP-GATE-0450 fwd0453-1214)')
        sys.exit(0)
    print(__doc__); sys.exit(1)
