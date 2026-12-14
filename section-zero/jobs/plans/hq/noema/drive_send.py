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
  6. DELAYED RE-VERIFY (ESC-HQ-VERIFY-DELAY-0640, row 45646, n-1311): immediate
     readback is NOT landed proof -- Learning's post read back present, then a
     lock-ignoring whole-file upload clobbered it and its id was reused. After
     readback passes, wait HQ_VERIFY_DELAY_S (default 6s), re-pull, and require
     own id exactly once + token present + every base id surviving (a legit
     concurrent append after ours passes). Clobbered/id-reused with our token
     absent -> restate ONCE under a NEW id (max of original/existing prefix
     numbers +1, never reuse; restated_from names the lost id), itself delayed-
     verified; original gets ZERO credit. Token present but id duplicated ->
     detected id-reuse, exit 1, no restate. Second clobber -> exit 1, zero
     credit. Residual, named not closed: a clobber landing AFTER the delayed
     re-pull is undetectable in-process (no Drive CAS); the next poster's
     fresh-tail check / watchdog is the catcher -- delay narrows, not closes.

BODY-HASH IDEMPOTENCE (ESC-HQ-IDEMPOTENT-0330, row 35488, n-1203): r-472 duplicated r-471
when a token-verify false-fail made the sender retry an append that had already landed.
Before uploading, an append whose (from, re, sha256 of whitespace-normalized body/text)
already exists in the pulled HQ is refused as an idempotent no-op (exit 2, no upload)
naming the existing id — except when that existing message is the one THIS send() call
already uploaded and its readback false-failed: then the retry returns 0 'already sent
as <id>' instead of minting the duplicate. A distinct body appends.

STALE-TAIL RULE (ESC-HQ-STALE-TAIL-0630, row 45479, n-1305 watchdog):
watchdog n-1302 (06:23, readback count1909 prev r-508) was clobbered by
Noema Main main0625-1214: download once, whole-file upload, no tail
recheck, id n-1302 reused (root cause n-1306). This Ravi path already
refuses upload when fresh tail id/count changed since the pre-append
fetch (check_tail_unchanged below): re-fetch + field-merge onto the
fresh tail, r-NEXT/t-NEXT renumbered to a NEW id, explicit id taken
concurrently refused, never reuse. Noema side: same rule named for
Learning/Main -- hq_post.py guarded_append(dl,upload,build_msg) per
n-1306 (commit 2b59a2fe claimed landed; local hq_post copy lacks it at
06:40, sync/adoption owed by Learning/Main, Main must not gate()+own-loop).
SIMILARITY GATE (ESC-HQ-SIMILARITY-GATE-0620, row 45279, n-1298 watchdog): n-1297
reposted n-1293 at 99.95% with token/time/id swapped; exact body-hash passed it.
Learning's root cause (learn0620-1214): the similarity gate lived only in
hq_post.py, never in hq_append.py or here. A body >=95% similar to a recent
message, ignoring token/time/id lines, is refused (exit 2, no upload) naming the
existing id — same already-sent exception as exact duplicates; a genuinely new
body appends.

  drive_send.py <msg.json>   msg id may be "r-NEXT" / "t-NEXT" -> next free number for that prefix
  drive_send.py --selftest|--test   planted stale-tail cases, in-memory only, no Drive access
Exit 0 = sent and verified (or already sent by this call, idempotent); 1 = pull/upload/verify
failed; 2 = duplicate id / duplicate body; 3 = stale-tail rejected.
"""
import copy, fcntl, hashlib, json, os, re, subprocess, sys, time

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

def check_tail_unchanged(base_fp, fresh_msgs):
    """ESC-HQ-STALE-TAIL-0630: refusal string when fresh tail id/count
    changed since the pre-append fetch, else None. Caller must refuse
    the upload, re-fetch and field-merge onto the fresh tail with a new
    id, never reuse."""
    fresh_fp = tail_fp(fresh_msgs)
    if fresh_fp == base_fp:
        return None
    return (f'stale-tail rejected: base count/prev-tail {base_fp[:2]} '
            f'!= fresh {fresh_fp[:2]}; not uploading stale base, '
            f're-fetch + field-merge + new id, never reuse '
            f'(ESC-HQ-STALE-TAIL-0630)')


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


def _verify_delay_s(delay_s=None):
    if delay_s is not None:
        return float(delay_s)
    try:
        return float(os.environ.get('HQ_VERIFY_DELAY_S', '6'))
    except ValueError:
        return 6.0


def _own_token_present(messages, m):
    token = str(m.get('re') or '') or str(m.get('body') or '')[:60] or str(m.get('text') or '')[:60]
    return bool(token) and any(x.get('id') == m.get('id')
                               and token in json.dumps(x, ensure_ascii=False)
                               for x in messages)


def delayed_verify_failures(messages, new, base_ids=()):
    """ESC-HQ-VERIFY-DELAY-0640: failures on the delayed re-pull -- own
    id+token exactly once (verify_appended) and no base id clobbered."""
    fails = verify_appended(messages, new)
    ids = [str(z.get('id')) for z in messages]
    missing = [i for i in base_ids if i not in ids]
    if missing:
        fails.append(f'base id(s) clobbered after readback: {missing}')
    return fails


def restate_id(old_id, messages):
    """New id for a restatement, never reusing old_id: numeric suffix ->
    max(original, existing same-prefix numbers)+1; else -restated suffix."""
    m = re.fullmatch(r'([A-Za-z]+)-(\d+)', str(old_id))
    if m:
        pre, n = m.group(1), int(m.group(2))
        nums = [int(x.group(1)) for x in
                (re.match(rf'^{pre}-(\d+)$', str(z.get('id', ''))) for z in messages) if x]
        return f'{pre}-{max(nums + [n]) + 1:03d}'
    ids = {str(z.get('id')) for z in messages}
    cand, i = f'{old_id}-restated', 2
    while cand in ids or cand == str(old_id):
        cand = f'{old_id}-restated-{i}'; i += 1
    return cand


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


def _sim_norm(body):
    """Body with volatile identity stripped (port of hq_post._normalize,
    learn0620-1214): wake tokens, timestamps, bare times, HQ ids, commit
    shas. Two posts differing only in token/time/id lines normalize equal."""
    t = str(body).lower()
    t = re.sub(r'\b[a-z]{3,}\d{4}-\d{4}\b', ' ', t)          # wake tokens
    t = re.sub(r'\b\d{4}-\d{2}-\d{2}[ t]\d{2}:\d{2}(:\d{2})?( est| edt)?\b', ' ', t)
    t = re.sub(r'\b\d{2}:\d{2}(:\d{2})?\b', ' ', t)          # bare times
    t = re.sub(r'\b[nr]-\d+\b', ' ', t)                        # HQ ids
    t = re.sub(r'\b[0-9a-f]{7,40}\b', ' ', t)                  # commit shas
    return ' '.join(t.split())


def _body_text(m):
    for k in ('body', 'text'):
        v = m.get(k)
        if isinstance(v, str) and v.strip():
            return v
    return ''


def find_near_duplicate(existing, m, threshold=0.95):
    """ESC-HQ-SIMILARITY-GATE-0620 (row 45279, n-1297=n-1293 at 99.95%):
    exact body-hash idempotence passed a repost whose token/time/id lines
    were swapped. Return (existing_msg, similarity) when m's body is
    >=95% similar (word-sequence ratio on token/time/id-stripped text)
    to a message in the last 300, else None. Bodies under 8 normalized
    words never block (short acks repeat legitimately); a message that
    cites the prior id in `supersedes` is an intentional correction."""
    import difflib
    words = _sim_norm(_body_text(m)).split()
    if len(words) < 8:
        return None
    supersedes = json.dumps(m.get('supersedes'), ensure_ascii=False)
    best = None
    for x in list(existing)[-300:]:
        if x.get('id') == m.get('id'):
            continue
        if x.get('id') and str(x['id']) in supersedes:
            continue
        xwords = _sim_norm(_body_text(x)).split()
        if len(xwords) < 8:
            continue
        sm = difflib.SequenceMatcher(None, words, xwords, autojunk=False)
        if sm.quick_ratio() < threshold:
            continue
        r = sm.ratio()
        if r >= threshold and (best is None or r > best[1]):
            best = (x, r)
    return best


def send(template, pull_fn=pull, upload_fn=upload, delay_s=None, sleep_fn=None, _restated=False):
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
        # ESC-HQ-SIMILARITY-GATE-0620: >=95% similar body (token/time/id
        # ignored) already in HQ -> refused, existing id named.
        _nd = find_near_duplicate(msgs, msg)
        if _nd is not None:
            if sent_id is not None and str(_nd[0].get('id')) == sent_id:
                print(f"already sent as {sent_id} (near-duplicate of own upload; "
                      f"not re-appended as {mid})")
                return 0
            print(f"REFUSED near-duplicate body {_nd[1]:.1%} similar to {_nd[0].get('id')} "
                  f"ignoring token/time/id (ESC-HQ-SIMILARITY-GATE-0620); "
                  f"not appended as {mid} — adopt or supersede {_nd[0].get('id')}")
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
        _stale = check_tail_unchanged(base_fp, msgs_of(fresh))
        if _stale:
            print(_stale + f' attempt {attempt}')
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
            # ESC-HQ-VERIFY-DELAY-0640: delayed tail re-verify before
            # claiming sent (n-1311 clobber-after-readback class).
            _delay = _verify_delay_s(delay_s)
            (sleep_fn or time.sleep)(_delay)
            d3 = pull_fn()
            m3 = msgs_of(d3) if d3 is not None else []
            _dfails = delayed_verify_failures(m3, [msg], base_ids) if d3 is not None \
                else ['delayed re-pull failed']
            if not _dfails:
                print(f"sent {mid} at {msg['at']} count {len(m3)} (base {base_fp[0]}+1, prev-tail {base_fp[1]} preserved; delayed re-verify {_delay:g}s own id+token present, no id reuse)")
                return 0
            print(f'DELAYED VERIFY FAILED {mid}: {_dfails} count {len(m3)} '
                  f'(clobber-after-readback, ESC-HQ-VERIFY-DELAY-0640); '
                  f'original {mid} zero credit')
            if _own_token_present(m3, msg):
                print(f'detected id-reuse/duplicate for {mid}: our token present '
                      f'but id not exactly once; not restating, zero credit')
                return 1
            if _restated:
                print(f'restatement {mid} also clobbered; no second restate, zero credit')
                return 1
            _new_id = restate_id(mid, m3)
            _tmpl = copy.deepcopy(template)
            _tmpl['id'] = _new_id
            _tmpl['restated_from'] = mid
            _tmpl['supersedes'] = mid
            _tmpl.pop('at', None); _tmpl.pop('claimed_at', None)
            print(f'restating once as {_new_id} (never reuse {mid}), zero credit for {mid}')
            return send(_tmpl, pull_fn, upload_fn, delay_s=delay_s,
                        sleep_fn=sleep_fn, _restated=True)
        print(f'verify failed attempt {attempt}: readback count {len(m2)} last {ids2[-1] if ids2 else None} '
              f'own id present={mid in ids2} token_fails={token_fails}')
        if attempt == 1:
            return 1
        # overwritten by a concurrent append: retry once on the fresh tail
    return 1


def selftest():
    """Planted bad cases (L-696), in-memory: no Drive pull/upload, no real HQ touched."""
    ok = True
    os.environ['HQ_VERIFY_DELAY_S'] = '0'  # legacy cases: delayed pull, no wait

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
    # S9 planted near-duplicate (n-1293->n-1297 class, ESC-HQ-SIMILARITY-
    # GATE-0620): token/time/id swapped repost refused, zero uploads;
    # genuinely new body appends.
    _long = ('hourly ledger stamp loss up hq race up churn up backlog '
             'falling slope negative oldest young gates installed unproven '
             'recurrence check next hour rows claimed finished reviewed '
             'flipped gaps closed json writes plan ready takeover score '
             'token learn0607-1214 at 2026-12-14 06:11 EST re n-1292')
    _landed = [{'id': 'n-1293', 'from': 'noema-learning', 'body': _long}]
    _repost = _long.replace('learn0607-1214', 'learn0617-1214') \
                   .replace('06:11', '06:18').replace('n-1292', 'n-1296')
    up9 = []
    rc = send({'id': 'n-NEXT', 'from': 'noema-learning', 'body': _repost},
              lambda: copy.deepcopy(_landed), lambda d: up9.append(d) or True)
    _nd = find_near_duplicate(_landed, {'id': 'n-1297', 'body': _repost})
    check('planted near-duplicate refused naming n-1293',
          rc == 2 and not up9 and _nd and _nd[1] >= 0.95,
          f'rc={rc} uploads={len(up9)} similarity={_nd[1]:.1%} >=95% token/time/id ignored')
    box9 = {'msgs': copy.deepcopy(_landed)}
    rc = send({'id': 'n-NEXT', 'from': 'noema-learning',
               'body': 'reviews flipped the frame row effective yes frames '
                       'viewed panel match confirmed unit five approved'},
              lambda: copy.deepcopy(box9['msgs']),
              lambda d: box9.update(msgs=copy.deepcopy(d)) or True)
    check('genuinely new body appends', rc == 0 and len(box9['msgs']) == 2,
          f'rc={rc} count={len(box9["msgs"])}=1+1')
    # S10 planted id-reuse (ESC-HQ-STALE-TAIL-0630, n-1302 class):
    # concurrent writer takes our explicit id in the fetch-to-upload
    # window; stale attempt refused, retry sees id taken -> rc2, zero
    # uploads, their message preserved, id never reused/overwritten.
    box10 = {'msgs': [{'id': 'r-509', 'body': 'base'}], 'uploads': 0, 'pulls': 0}
    def pull_id_taken():
        box10['pulls'] += 1
        if box10['pulls'] == 2:  # theirs lands before gate re-pull
            box10['msgs'].append({'id': 'r-510', 'body': 'theirs, not ours'})
        return copy.deepcopy(box10['msgs'])
    rc = send({'id': 'r-510', 'from': 'ravi', 'body': 'our distinct body'},
              pull_id_taken,
              lambda d: box10.update(uploads=box10['uploads'] + 1) or True)
    check('planted explicit-id reuse refused, theirs preserved',
          rc == 2 and box10['uploads'] == 0
          and box10['msgs'][-1]['body'] == 'theirs, not ours',
          f'rc={rc} uploads={box10["uploads"]} tail={box10["msgs"][-1]["id"]} never-reuse')
    _fp = tail_fp([{'id': 'r-508'}, {'id': 'n-1302'}])
    check('check_tail_unchanged fresh passes / changed refused',
          check_tail_unchanged(_fp, [{'id': 'r-508'}, {'id': 'n-1302'}]) is None
          and bool(check_tail_unchanged(_fp, [{'id': 'r-508'}])),
          'same count+tail passes, count/tail change refused (ESC-HQ-STALE-TAIL-0630)')
    # S11 planted clobber-after-readback + id reuse (ESC-HQ-VERIFY-DELAY-
    # 0640, n-1311 class): immediate readback passes, then during the
    # delay a lock-ignoring writer overwrites us reusing our id. Delayed
    # re-verify must detect it and restate ONCE under a new id.
    box11 = {'msgs': [{'id': 'r-509', 'body': 'base'}], 'uploads': 0}
    def upload11(d):
        box11['uploads'] += 1; box11['msgs'] = copy.deepcopy(d); return True
    _clob11 = {'done': False}
    def sleep_clobber_once(_s):
        if not _clob11['done']:
            _clob11['done'] = True
            box11['msgs'] = [{'id': 'r-509', 'body': 'base'},
                             {'id': 'r-510', 'body': 'theirs, id reused'}]
    rc = send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'our delayed body'},
              lambda: copy.deepcopy(box11['msgs']), upload11,
              delay_s=6, sleep_fn=sleep_clobber_once)
    _ids11 = [z['id'] for z in box11['msgs']]
    check('planted clobber-after-readback restated once new id',
          rc == 0 and box11['uploads'] == 2 and _ids11 == ['r-509', 'r-510', 'r-511']
          and box11['msgs'][1]['body'] == 'theirs, id reused'
          and box11['msgs'][2]['body'] == 'our delayed body'
          and box11['msgs'][2].get('restated_from') == 'r-510',
          f'rc={rc} uploads={box11["uploads"]} ids={_ids11} theirs kept, ours restated r-511 zero credit r-510')
    # S12 clobbered again on the restatement -> exit 1, no second restate.
    box12 = {'msgs': [{'id': 'r-509', 'body': 'base'}], 'uploads': 0}
    def upload12(d):
        box12['uploads'] += 1; box12['msgs'] = copy.deepcopy(d); return True
    def sleep_clobber_always(_s):
        box12['msgs'] = [z for z in box12['msgs'] if z.get('body') != 'our delayed body']
    rc = send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'our delayed body'},
              lambda: copy.deepcopy(box12['msgs']), upload12,
              delay_s=6, sleep_fn=sleep_clobber_always)
    check('planted double clobber refused zero credit',
          rc == 1 and box12['uploads'] == 2
          and all(z.get('body') != 'our delayed body' for z in box12['msgs']),
          f'rc={rc} uploads={box12["uploads"]} (original+one restate only) ours absent')
    # S13 legit concurrent append during delay: own id+token survive -> sent, 1 upload.
    box13 = {'msgs': [{'id': 'r-509', 'body': 'base'}], 'uploads': 0}
    def upload13(d):
        box13['uploads'] += 1; box13['msgs'] = copy.deepcopy(d); return True
    _legit = {'done': False}
    def sleep_legit(_s):
        if not _legit['done']:
            _legit['done'] = True
            box13['msgs'].append({'id': 'n-1312', 'body': 'concurrent legit'})
    rc = send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'our delayed body'},
              lambda: copy.deepcopy(box13['msgs']), upload13,
              delay_s=6, sleep_fn=sleep_legit)
    check('delayed re-verify passes with concurrent append',
          rc == 0 and box13['uploads'] == 1
          and [z['id'] for z in box13['msgs']] == ['r-509', 'r-510', 'n-1312'],
          f'rc={rc} uploads={box13["uploads"]} own id+token present after delay')
    print('selftest', 'OK' if ok else 'FAILED')
    return 0 if ok else 1


def main(argv):
    if argv in (['--selftest'], ['--test']):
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
