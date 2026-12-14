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
  3. TAIL GUARD (learn0630-1214, watchdog n-1305/r-509): gate() alone
     cannot stop a stale-tail clobber. Main main0625-1214 imported gate()
     but downloaded HQ once, then whole-file uploaded with no tail
     recheck; watchdog n-1302 landed inside that fetch-to-upload window
     and Main's upload erased it, reusing id n-1302 — readback passed
     because its base was the stale copy. Lanes MUST post via
     guarded_append(): it re-fetches immediately before upload, refuses
     the stale candidate if tail id/count/id-set moved, rebases onto
     the fresh tail with a NEW id (never reuse), and readback-verifies
     no id from the fresh base was lost.
  5. SURVIVAL VERIFY (learn0644-1214, watchdog0643/r-512): guarded_append
     alone cannot close the whole-file race — Reviews rev0638-1214 DID use
     it, yet Learning's n-1310 (readback count1920) was erased by Reviews'
     upload landing after its pre-upload recheck, id reused. Any whole-file
     upload can clobber a message that lands between recheck and upload
     completion; the clobberer's readback cannot see a message never in
     its base. So guarded_append now re-reads after verify_delay: if own
     id is absent or now carries another body, it auto-restates ONCE per
     round onto the fresh tail with a NEW id (zero duplicate credit for
     the restatement, named in the return). Silent loss becomes bounded
     automatic repair inside the gate, not a next-wake discovery.
     audit_poster_source() mechanically flags lane poster code that
     whole-file uploads HQ without guarded_append (adoption audit).
  6. BODY-ARG IDENTITY (learn0757-1214, watchdog n-1358/Main n-1360):
     learn0747 passed the TOKEN STRING as guarded_append's body arg while
     build_msg built the real body, so gate hashed the token and survival
     _hash(landed)!=_hash(token) never matched — restate fired every round,
     triple post n-1349/n-1351/n-1352 + correction double n-1355/n-1356.
     guarded_append now probes build_msg first and REFUSES (zero writes)
     unless normalized hash(body)==hash(built body); survival/restate
     scans the fresh tail for token+body-hash under ANY id and restates
     only when BOTH are absent, never on verdict alone.
  4. Stop after the FIRST delta+1 readback that carries own id + previous
     tail id (readback_verdict == 'stop'), regardless of any later token
     check. Retry is allowed only on delta 0 with own id absent.
Lanes import these; hand-rolled Drive append loops are banned.
Usage: hq_post.py --test   # planted duplicate / stale-token / stop tests
token learn0630-1214
"""
import hashlib, re, sys, time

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

def tail_state(msgs):
    """(count, tail id) identity of an HQ snapshot."""
    return (len(msgs), msgs[-1].get('id') if msgs else None)

def check_tail_unchanged(base, fresh):
    """None if fresh is the same snapshot base was built on, else refusal.
    Any count move, tail move, gained id or lost id means the candidate
    built on base would clobber (learn0630-1214: watchdog n-1302 erased
    by a stale whole-file upload, id reused)."""
    if tail_state(base) == tail_state(fresh):
        b_ids = {m.get('id') for m in base}
        f_ids = {m.get('id') for m in fresh}
        if b_ids == f_ids:
            return None
    return (f"REFUSED stale tail: base {tail_state(base)} != fresh "
            f"{tail_state(fresh)} (learn0630-1214); rebase onto fresh "
            f"tail with a new id, never upload the stale candidate")

def _next_n_id(msgs):
    nums = [int(m['id'][2:]) for m in msgs
            if str(m.get('id', '')).startswith('n-') and m['id'][2:].isdigit()]
    return f"n-{max(nums) + 1}" if nums else 'n-1'


def audit_poster_source(src):
    """Adoption audit (learn0644-1214): refusal string if poster source
    whole-file uploads HQ without guarded_append, else None. Catches
    hand-rolled copies and gate()+own-upload loops mechanically."""
    s = str(src)
    uploads = ('--upload' in s or 'files", "update' in s
               or "'update'" in s and 'upload' in s)
    if re.search(r"guarded_append\(\s*['\"]", s):
        return ("REFUSED token-as-body poster: guarded_append first arg is "
                "a string literal, not the built body (learn0757-1214)")
    if uploads and 'guarded_append' not in s:
        return ("REFUSED non-guarded HQ poster: whole-file upload without "
                "guarded_append (learn0644-1214); import shared hq_post")
    return None

def guarded_append(body, token, wake_token, dl, upload, build_msg,
                   max_rounds=3, verify_delay=15, sleep=time.sleep):
    """The serialized HQ append. dl() -> list of messages (fresh each
    call); upload(msgs) -> replace HQ with msgs; build_msg(nid) -> dict.
    Returns (verdict, detail): 'stop' with (nid, count, rebases) after a
    verified delta+1 readback with no base id lost; 'refused' with the
    gate/tail refusal (zero or no further writes); 'stop-named' on a
    readback anomaly (never blind-retry). A tail that moves between the
    gate fetch and the pre-upload recheck rebases: fresh gate, NEW id,
    both messages preserved — the stale candidate is never uploaded."""
    built = str(build_msg('n-0').get('body', ''))
    if _hash(built) != _hash(body):
        return ('refused', 'REFUSED body arg != build_msg body '
                '(learn0757-1214 token-as-body class); pass the real body, '
                'zero HQ writes')
    rebases = 0
    restates = 0
    for _ in range(max_rounds):
        base = dl()
        refusal = gate(body, token, wake_token, base)
        if refusal:
            return ('refused', refusal)
        nid = _next_n_id(base)
        candidate = list(base) + [build_msg(nid)]
        fresh = dl()  # immediate pre-upload tail recheck
        stale = check_tail_unchanged(base, fresh)
        if stale:
            rebases += 1
            continue  # rebase onto fresh tail; gate re-runs, new id
        prev_id = base[-1].get('id') if base else None
        upload(candidate)
        rb = dl()
        lost = sorted({m.get('id') for m in base}
                      - {m.get('id') for m in rb})
        verdict = readback_verdict(len(base), rb, nid, prev_id)
        if lost:
            return ('stop-named', f"readback lost base ids {lost}")
        if verdict == 'stop':
            # survival verify: a concurrent whole-file upload may have
            # clobbered us after our readback (n-1310 class). Re-read;
            # if own id absent or taken by another body, auto-restate
            # onto fresh tail with a NEW id, bounded by max_rounds.
            if verify_delay:
                sleep(verify_delay)
            surv = dl()
            landed = [m for m in surv
                      if token in str(m.get('body', ''))
                      and _hash(m.get('body', '')) == _hash(body)]
            if landed:  # survived under any id: adopt, zero second append
                return ('stop', (landed[0].get('id'), len(surv),
                                 rebases, restates))
            restates += 1
            continue  # token+hash both absent: restate, new id, zero credit
        return ('stop-named', f"readback verdict {verdict} nid {nid}")
    return ('refused', 'REFUSED tail kept moving across '
            f'{max_rounds} rounds (learn0630-1214); post next wake')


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

        # planted stale-tail clobber (watchdog n-1302 class, learn0630-1214):
        # watchdog lands between our gate fetch and pre-upload recheck;
        # stale candidate must NEVER upload; rebase preserves both, new id
        store = [{'id': 'n-1301', 'body': 'prior post token other0611-1214'},
                 {'id': 'r-509', 'body': 'ravi direction'}]
        calls = {'dl': 0, 'up': 0}
        def fake_dl():
            calls['dl'] += 1
            if calls['dl'] == 2:  # watchdog lands in the fetch-upload window
                store.append({'id': 'n-1302', 'body': 'watchdog dispatch'})
            return [dict(m) for m in store]
        def fake_up(msgs):
            calls['up'] += 1
            store[:] = [dict(m) for m in msgs]
        my_body = 'learning race gate report substance token learn0630-1214'
        verdict, detail = guarded_append(
            my_body, 'learn0630-1214', 'learn0630-1214', fake_dl, fake_up,
            lambda nid: {'id': nid, 'body': my_body}, verify_delay=0)
        ids = [m['id'] for m in store]
        assert verdict == 'stop', f'stale-tail rebase must land, got {verdict} {detail}'
        assert 'n-1302' in ids, 'watchdog message must survive (clobber refused)'
        assert detail[0] == 'n-1303' and detail[2] == 1, \
            f'new id after rebase, never reuse: {detail}'
        assert ids.count('n-1302') == 1 and len(store) == 4, ids
        # normal append on a quiet tail passes first try, zero rebases
        store2 = [{'id': 'n-1305', 'body': 'tail post token other0611-1214'}]
        v2, d2 = guarded_append(
            my_body, 'learn0630-1214', 'learn0630-1214',
            lambda: [dict(m) for m in store2],
            lambda msgs: store2.__setitem__(slice(None), [dict(m) for m in msgs]),
            lambda nid: {'id': nid, 'body': my_body}, verify_delay=0)
        assert v2 == 'stop' and d2 == ('n-1306', 2, 0, 0), (v2, d2)
        # check_tail_unchanged unit: moved tail refuses, identical passes
        assert check_tail_unchanged(store2, store2) is None
        assert check_tail_unchanged(store2, store2 + [{'id': 'n-1307'}])

        # planted clobber AFTER readback (n-1310 class, learn0644-1214):
        # concurrent whole-file upload erases us between readback and
        # survival verify; gate must auto-restate new id, both preserved
        store3 = [{'id': 'n-1309', 'body': 'prior token other0611-1214'}]
        state = {'dl': 0, 'clobbered': False}
        def dl3():
            state['dl'] += 1
            snap = [dict(m) for m in store3]
            if state['dl'] == 3 and not state['clobbered']:
                state['clobbered'] = True
                # Reviews upload based on pre-us snapshot lands now:
                store3[:] = [{'id': 'n-1309', 'body': 'prior token other0611-1214'},
                             {'id': 'n-1310', 'body': 'reviews post token rev0638-1214'}]
            return snap
        def up3(msgs):
            store3[:] = [dict(m) for m in msgs]
        v3, d3 = guarded_append(
            my_body, 'learn0630-1214', 'learn0630-1214', dl3, up3,
            lambda nid: {'id': nid, 'body': my_body}, verify_delay=0)
        ids3 = [m['id'] for m in store3]
        assert v3 == 'stop' and d3[3] == 1, (v3, d3)
        assert d3[0] == 'n-1311' and 'n-1310' in ids3, (d3, ids3)
        assert any(m.get('body') == my_body for m in store3), store3
        # planted token-as-body (learn0747 triple-post class, learn0757):
        # token passed as body, build_msg builds real body -> refused, 0 writes
        store4 = [{'id': 'n-1320', 'body': 'tail token other0611-1214'}]
        up4 = {'n': 0}
        v4, d4 = guarded_append(
            'learn0757-1214', 'learn0757-1214', 'learn0757-1214',
            lambda: [dict(m) for m in store4],
            lambda msgs: up4.__setitem__('n', up4['n'] + 1),
            lambda nid: {'id': nid, 'body': my_body.replace(
                'learn0630-1214', 'learn0757-1214')}, verify_delay=0)
        assert v4 == 'refused' and up4['n'] == 0 and len(store4) == 1, (v4, d4, up4)
        assert audit_poster_source(
            'hp.guarded_append("learn0757-1214",t,t,dl,upload,build)')
        # planted tail-moving survival under a DIFFERENT id (watchdog
        # n-1358): our upload lands, nid taken by another body, own
        # token+hash present as n-1322 -> adopt, zero second append
        store5 = [{'id': 'n-1320', 'body': 'tail token other0611-1214'}]
        st5 = {'dl': 0, 'up': 0}
        def dl5():
            st5['dl'] += 1
            snap = [dict(m) for m in store5]
            if st5['dl'] == 4:  # survival read: tail moved, we survived
                store5[:] = [{'id': 'n-1320', 'body': 'tail token other0611-1214'},
                             {'id': 'n-1321', 'body': 'other lane token rev0758-1214'},
                             {'id': 'n-1322', 'body': my_body}]
                return [dict(m) for m in store5]
            return snap
        def up5(msgs):
            st5['up'] += 1; store5[:] = [dict(m) for m in msgs]
        v5, d5 = guarded_append(my_body, 'learn0630-1214', 'learn0630-1214',
                                dl5, up5,
                                lambda nid: {'id': nid, 'body': my_body},
                                verify_delay=0)
        assert v5 == 'stop' and d5[0] == 'n-1322' and st5['up'] == 1, (v5, d5, st5)
        assert sum(1 for m in store5 if m.get('body') == my_body) == 1, store5
        print('planted token-as-body refused zero writes; tail-moving '
              'survival adopted any-id zero second append (learn0757-1214)')
        # adoption audit: hand-rolled uploader flagged, guarded passes
        assert audit_poster_source('subprocess.run(["hatch_gws_cli","drive","files","update","--upload","HQ-up.json"])')
        assert audit_poster_source('hp.guarded_append(body,t,t,dl,upload,build)') is None
        print('planted clobber-after-readback auto-restated new-id both preserved; '
              'audit flags non-guarded poster (learn0644-1214)')
        print('hq_post --test PASS stale-tail clobber refused+rebased new-id, normal append passes, '
              'stale-token/token-absent refused, planted duplicate + near-duplicate repost '
              'refused naming n-1240, distinct passes, delta+1 stop / delta0 retry / race stop-named '
              '(ESC-HQ-DUP-GATE-0450 fwd0453-1214)')
        sys.exit(0)
    print(__doc__); sys.exit(1)
