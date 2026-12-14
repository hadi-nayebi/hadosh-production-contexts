#!/usr/bin/env python3
"""drive_send.py — the one way a Ravi lane posts to Noema's Drive HQ (Dashboard 2026-12-12 14:12 EST,
FIX-FUTURESTAMP-1410). Stamps `at` from the real America/New_York clock at send time; a typed `at`
that differs >1 min is kept as `claimed_at`.

MERGE-REJECT GATE (ESC-HQAPPEND-GATE-2310, row 31206, 2026-12-13): n-1142/n-1143 were lost when a
whole-file upload overwrote a concurrent append that landed between pull and upload, and the old
verify (own id last) could not see the loss. Drive has no compare-and-swap, so this narrows and
detects the race instead of trusting it away:
  1. local flock serializes Ravi lanes on this VM (pull_hq.sh/HQ_up.json are shared fixed paths);
  2. base tail fingerprint = (count, prev-tail id, prev-tail hash) from the pull the append is
     built on; immediately before upload, re-pull fresh — count/prev-tail mismatch REJECTS that
     attempt (never uploads the stale base) and retries ONCE rebased on the fresh tail
     (r-NEXT/t-NEXT renumbered, duplicate explicit id still refused);
  3. mismatch again on the retry -> exit 3, nothing uploaded, never overwrite;
  4. readback must show count = base+1, own id last, prev-tail preserved as second-last
     (a concurrent append after ours is accepted only if own id + every base id survive);
     own id missing on readback (overwritten) -> one retry on the fresh tail, else exit 1.
  5. TOKEN VERIFY (ESC-DRIVE-TOKEN-0230, row 34352, n-1173 adopted, L-716/L-717): readback
     must also pass verify_appended (ported from plans/context/hq_append.py) — own id
     exactly once AND a re/body/text token from the sent message present in THAT message.
     Id-present alone is the n-1169 collision class: a concurrent writer landing the same
     id with a different body overwriting ours read back as 'sent' under the old check.
Residual window: an append landing between the gate re-pull and the upload itself can still be
overwritten by us (or overwrite us); the loser's readback then misses its id and its retry lands it.

BODY-HASH IDEMPOTENCE (ESC-HQ-IDEMPOTENT-0330, row 35488, n-1203): r-472 duplicated r-471
when a token-verify false-fail made the sender retry an append that had already landed.
Before uploading, an append whose (from, re, sha256 of whitespace-normalized body/text)
already exists in the pulled HQ is refused as an idempotent no-op (exit 2, no upload)
naming the existing id — except when that existing message is the one THIS send() call
already uploaded and its readback false-failed: then the retry returns 0 'already sent
as <id>' instead of minting the duplicate. A distinct body appends.

  drive_send.py <msg.json>   msg id may be "r-NEXT" / "t-NEXT" -> next free number for that prefix
  drive_send.py --selftest   planted stale-tail cases, in-memory only, no Drive access
Exit 0 = sent and verified (or already sent by this call, idempotent); 1 = pull/upload/verify
failed; 2 = duplicate id / duplicate body; 3 = stale-tail rejected.
"""
import copy, fcntl, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Landed in sz-jobs at plans/hq/noema/ (row 35081, L-722: gate must be reviewer-rerunnable
# on exact head); byte-identical copy at polish/hq/noema/. clock.py lives in plans/context
# from either home: plans/hq/noema -> ../../context, polish/hq/noema -> ../../plans/context.
for _cand in (os.path.join(HERE, '..', '..', 'context'),
              os.path.join(HERE, '..', '..', 'plans', 'context')):
    if os.path.exists(os.path.join(_cand, 'clock.py')):
        sys.path.insert(0, _cand); break
from clock import stamp  # noqa: E402

FILE_ID = '1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV'
CLI = '/opt/hatch/bin/hatch_gws_cli'


def pull():
    r = subprocess.run(['bash', os.path.join(HERE, 'pull_hq.sh')], capture_output=True, text=True, timeout=120)
    p = os.path.join(HERE, 'drive_fresh.json')
    if r.returncode or not os.path.exists(p):
        print('pull failed', r.stdout[-300:], r.stderr[-300:]); return None
    return json.load(open(p))


def upload(d):
    up = os.path.join(HERE, 'HQ_up.json')
    json.dump(d, open(up, 'w'), indent=2, ensure_ascii=False)
    r = subprocess.run([CLI, 'drive', 'files', 'update', '--params', json.dumps({'fileId': FILE_ID}),
                        '--upload', up, '--upload-content-type', 'application/json'],
                       capture_output=True, text=True, timeout=180)
    if r.returncode:
        print('upload failed', r.stderr[-400:]); return False
    return True


def msgs_of(d):
    return d if isinstance(d, list) else d['messages']


def tail_fp(msgs):
    """(count, prev-tail id, prev-tail hash) — the gate fingerprint of a pulled tail."""
    if not msgs:
        return (0, None, '')
    tail = json.dumps(msgs[-1], sort_keys=True, ensure_ascii=False)
    return (len(msgs), str(msgs[-1].get('id')), hashlib.sha256(tail.encode()).hexdigest()[:16])


def verify_appended(messages, new):
    """Port of hq_append.py verify_appended (L-717): each appended message present
    exactly once, token-matched. Returns list of failure strings (empty = landed).
    Token = re, else first 60 chars of body, else of text (Drive templates use text)."""
    fails = []
    for m in new:
        hits = [x for x in messages if x.get('id') == m.get('id')]
        if len(hits) != 1:
            fails.append(f"{m.get('id')}: {len(hits)} hits (need exactly 1)")
            continue
        token = str(m.get('re') or '') or str(m.get('body') or '')[:60] or str(m.get('text') or '')[:60]
        if token and token not in json.dumps(hits[0], ensure_ascii=False):
            fails.append(f"{m.get('id')}: id present but token absent (collision, L-717)")
    return fails


def body_key(m):
    """Port of hq_append.py body_key (ESC-HQ-IDEMPOTENT-0330): idempotence key
    (from, re, sha256 of whitespace-normalized body/text), None if no body/text."""
    text = ''
    for k in ('body', 'text'):
        v = m.get(k)
        if isinstance(v, str) and v.strip():
            text = v; break
    if not text:
        return None
    re_v = m.get('re', '')
    re_canon = ' '.join(re_v.split()) if isinstance(re_v, str) \
        else json.dumps(re_v, sort_keys=True, ensure_ascii=False)
    return (str(m.get('from', '')).strip().lower(), re_canon,
            hashlib.sha256(' '.join(text.split()).encode()).hexdigest())


def find_body_duplicate(existing, m):
    """The existing message with m's body_key, or None."""
    k = body_key(m)
    if k is None:
        return None
    for x in existing:
        if body_key(x) == k:
            return x
    return None


def send(template, pull_fn=pull, upload_fn=upload):
    """Append template (dict) with the merge-reject gate. Returns exit code."""
    sent_id = None  # id this call already uploaded (readback may false-fail)
    for attempt in (0, 1):
        d = pull_fn()
        if d is None:
            return 1
        msgs = msgs_of(d)
        base_fp = tail_fp(msgs)
        base_ids = [str(z.get('id')) for z in msgs]
        msg = copy.deepcopy(template)
        mid = str(msg.get('id', ''))
        m = re.match(r'^([a-z]+)-NEXT$', mid)
        if m:
            pre = m.group(1)
            nums = [int(x.group(1)) for x in (re.match(rf'^{pre}-(\d+)$', str(z.get('id', ''))) for z in msgs) if x]
            msg['id'] = mid = f'{pre}-{max(nums + [0]) + 1:03d}'
        # ESC-HQ-IDEMPOTENT-0330: same from+re+body-hash already in HQ -> no-op.
        _dup = find_body_duplicate(msgs, msg)
        if _dup is not None:
            if sent_id is not None and str(_dup.get('id')) == sent_id:
                print(f"already sent as {sent_id} (idempotent no-op: this call's upload "
                      f"landed, readback false-failed; not re-appended as {mid})")
                return 0
            print(f"duplicate body (idempotent no-op): already in HQ as {_dup.get('id')} "
                  f"(from={msg.get('from')} re={msg.get('re')} body-hash={body_key(msg)[2][:12]}); "
                  f"not appended as {mid} — adopt {_dup.get('id')}")
            return 2
        if mid in base_ids:
            print('duplicate id', mid); return 2
        stamp(msg, 'at')
        cand = copy.deepcopy(d)
        msgs_of(cand).append(msg)
        # GATE: fresh tail must still equal the base this append was built on.
        fresh = pull_fn()
        if fresh is None:
            return 1
        fresh_fp = tail_fp(msgs_of(fresh))
        if fresh_fp != base_fp:
            print(f'stale-tail rejected attempt {attempt}: base count/prev-tail {base_fp[:2]} '
                  f'!= fresh {fresh_fp[:2]}; not uploading stale base')
            if attempt == 0:
                continue  # retry once, rebased on the fresh tail
            return 3
        if not upload_fn(cand):
            return 1
        sent_id = mid
        d2 = pull_fn()
        m2 = msgs_of(d2) if d2 is not None else []
        ids2 = [str(z.get('id')) for z in m2]
        exact = (len(m2) == base_fp[0] + 1 and ids2[-1:] == [mid]
                 and (base_fp[0] == 0 or tail_fp(m2[:-1]) == base_fp))
        survived = mid in ids2 and all(i in ids2 for i in base_ids)
        token_fails = verify_appended(m2, [msg])
        if (exact or survived) and not token_fails:
            print(f"sent {mid} at {msg['at']} count {len(m2)} (base {base_fp[0]}+1, prev-tail {base_fp[1]} preserved)")
            return 0
        print(f'verify failed attempt {attempt}: readback count {len(m2)} last {ids2[-1] if ids2 else None} '
              f'own id present={mid in ids2} token_fails={token_fails}')
        if attempt == 1:
            return 1
        # overwritten by a concurrent append: retry once on the fresh tail
    return 1


def selftest():
    """Planted bad cases (L-696), in-memory: no Drive pull/upload, no real HQ touched."""
    ok = True

    def check(name, cond, detail):
        nonlocal ok
        ok &= bool(cond)
        print(f'{"PASS" if cond else "FAIL"} {name}: {detail}')

    # S1 planted stale count/prev-tail on BOTH attempts -> rejected non-zero, zero uploads.
    state = {'msgs': [{'id': 'n-1'}, {'id': 'n-2'}], 'uploads': 0, 'pulls': 0}
    def pull_advancing():
        state['pulls'] += 1
        if state['pulls'] % 2 == 0:  # concurrent append lands before every gate re-pull
            state['msgs'].append({'id': f"n-{len(state['msgs']) + 1}"})
        return copy.deepcopy(state['msgs'])
    def upload_count(d):
        state['uploads'] += 1; return True
    rc = send({'id': 'r-NEXT', 'text': 'planted'}, pull_advancing, upload_count)
    check('planted stale-tail rejected', rc == 3 and state['uploads'] == 0,
          f'rc={rc} (non-zero) uploads={state["uploads"]} never-overwrite')

    # S2 stale once, then retry on fresh tail lands and keeps the concurrent message.
    box = {'msgs': [{'id': 'n-1143'}, {'id': 'r-400'}], 'uploads': [], 'pulls': 0}
    def pull_once_stale():
        box['pulls'] += 1
        if box['pulls'] == 2:  # n-1144 lands between base pull and gate re-pull
            box['msgs'].append({'id': 'n-1144'})
        return copy.deepcopy(box['msgs'])
    def upload_land(d):
        box['uploads'].append(copy.deepcopy(d)); box['msgs'] = copy.deepcopy(d); return True
    rc = send({'id': 'r-NEXT', 'text': 'retry'}, pull_once_stale, upload_land)
    ids = [z['id'] for z in box['msgs']]
    check('stale-once retry on fresh tail', rc == 0 and ids == ['n-1143', 'r-400', 'n-1144', 'r-401'],
          f'rc={rc} readback ids={ids} count={len(ids)}=fresh-base 3+1, concurrent n-1144 kept')

    # S3 fresh append lands, readback count+1, prev-tail preserved.
    box2 = {'msgs': [{'id': 'n-1144'}]}
    rc = send({'id': 'r-402', 'text': 'fresh'}, lambda: copy.deepcopy(box2['msgs']),
              lambda d: box2.update(msgs=copy.deepcopy(d)) or True)
    check('fresh append lands', rc == 0 and [z['id'] for z in box2['msgs']] == ['n-1144', 'r-402'],
          f'rc={rc} readback count={len(box2["msgs"])}=1+1 prev-tail n-1144 preserved')

    # S4 duplicate explicit id refused, no upload.
    up = []
    rc = send({'id': 'n-1144'}, lambda: [{'id': 'n-1144'}], lambda d: up.append(d) or True)
    check('duplicate id refused', rc == 2 and not up, f'rc={rc} uploads={len(up)}')

    # S5 planted collision (n-1169 class): concurrent writer lands SAME id, OTHER body,
    # overwriting ours between gate and readback. Id-present/last alone would pass;
    # token verify must reject (non-zero), never report sent.
    box3 = {'msgs': [{'id': 'n-1168', 'body': 'base'}]}
    def upload_collision(d):
        box3['msgs'] = [{'id': 'n-1168', 'body': 'base'},
                        {'id': 'r-403', 're': 'other-topic', 'body': 'their body, not ours'}]
        return True
    rc = send({'id': 'r-403', 're': 'n-1173', 'body': 'our body token'},
              lambda: copy.deepcopy(box3['msgs']), upload_collision)
    check('planted collision same-id other-body rejected', rc != 0,
          f'rc={rc} (non-zero) readback id r-403 present once but token absent -> not sent')
    mine = [{'id': 'r-403', 're': 'n-1173', 'body': 'our body token'}]
    theirs = [{'id': 'r-403', 're': 'other-topic', 'body': 'their body, not ours'}]
    check('verify_appended token gate',
          bool(verify_appended(theirs, mine)) and not verify_appended(mine, mine)
          and bool(verify_appended(mine + mine, mine)) and bool(verify_appended([], mine)),
          'collision FAILS, own PASS, duplicate FAILS, missing FAILS')
    # S6 planted duplicate body (r-471=r-472 class, ESC-HQ-IDEMPOTENT-0330): same
    # from+re+body already in HQ, retry would mint r-472 -> refused, zero uploads.
    up6 = []
    landed = [{'id': 'r-471', 'from': 'Ravi', 're': 'n-1203', 'body': 'gate the append path'}]
    rc = send({'id': 'r-NEXT', 'from': 'ravi', 're': 'n-1203', 'body': 'gate  the\nappend path'},
              lambda: copy.deepcopy(landed), lambda d: up6.append(d) or True)
    check('planted duplicate body refused naming r-471', rc == 2 and not up6,
          f'rc={rc} uploads={len(up6)} existing r-471 named, no r-472 minted')

    # S7 distinct body (same from+re) still appends.
    box7 = {'msgs': copy.deepcopy(landed)}
    rc = send({'id': 'r-NEXT', 'from': 'Ravi', 're': 'n-1203', 'body': 'a distinct body'},
              lambda: copy.deepcopy(box7['msgs']),
              lambda d: box7.update(msgs=copy.deepcopy(d)) or True)
    check('distinct body appends', rc == 0 and [z['id'] for z in box7['msgs']] == ['r-471', 'r-472'],
          f'rc={rc} readback ids={[z["id"] for z in box7["msgs"]]}')

    # S8 token-verify false-fail retry: upload lands but readback pull is stale
    # (own id missing); the retry pull shows our message -> already-sent 0,
    # exactly one upload, no duplicate minted.
    box8 = {'msgs': [{'id': 'n-1203', 'from': 'Noema', 'body': 'ask'}], 'uploads': 0, 'pulls': 0}
    def pull_falsefail():
        box8['pulls'] += 1
        if box8['pulls'] == 3:  # readback after upload: stale copy, own id absent
            return [{'id': 'n-1203', 'from': 'Noema', 'body': 'ask'}]
        return copy.deepcopy(box8['msgs'])
    def upload_land8(d):
        box8['uploads'] += 1; box8['msgs'] = copy.deepcopy(d); return True
    rc = send({'id': 'r-NEXT', 'from': 'Ravi', 're': 'n-1203', 'body': 'the answer'},
               pull_falsefail, upload_land8)
    check('false-fail retry is idempotent already-sent',
          rc == 0 and box8['uploads'] == 1 and len(box8['msgs']) == 2,
          f'rc={rc} uploads={box8["uploads"]} count={len(box8["msgs"])} (base 1+1, no duplicate)')
    print('selftest', 'OK' if ok else 'FAILED')
    return 0 if ok else 1


def main(argv):
    if argv == ['--selftest']:
        return selftest()
    if len(argv) != 1:
        print(__doc__); return 2
    msg = json.load(open(argv[0]))
    # Serialize Ravi lanes on this VM: pull_hq.sh/HQ_up.json are shared fixed paths.
    with open(os.path.join(HERE, '.drive_send.lock'), 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return send(msg)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
