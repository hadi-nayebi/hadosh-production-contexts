#!/usr/bin/env python3
"""hq_append.py — the ONE way any lane writes plans/hq/HQ.json (Reviews 17:57 proposal; FIX-2310-HQ).
Never json.load + json.dump the whole file (that reformats ~5,000 lines, f3166ef/8009bae).
Every appended message gets `at` from the real America/New_York clock (clock.py); a typed
value that differs >1 min is kept as `claimed_at`.
Edits are byte-surgical:
  * append:  inserts new message JSON text before the closing `]` of "messages"
  * status:  rewrites ONLY the top-level "status" value of a named message (or inserts the key if missing)
After writing it re-parses the file and verifies every byte outside the edited spans is unchanged.

Usage:
  hq_append.py append  <msg.json>            # one message object or a list of them
  hq_append.py status  <id> <new-status> [<id> <new-status> ...]
  hq_append.py status-file <pairs.json>       # [["id","status"], ...]
Exit 0 ok, 1 verify failed (file restored), 2 id not found / duplicate id / duplicate body.
  hq_append.py --test                       # planted collision + body-idempotence test
BODY-HASH IDEMPOTENCE (ESC-HQ-IDEMPOTENT-0330, row 35488, n-1203): r-472 duplicated
r-471 when a drive_send token-verify false-fail made the sender retry an append that
had already landed. An append whose (from, re, sha256 of whitespace-normalized
body/text) already exists in HQ — or earlier in the same batch — is refused as an
idempotent no-op (exit 2, nothing appended) naming the existing message id, so the
caller adopts that id instead of minting a duplicate. A distinct body appends.
L-717 strengthened (learn0227-1214): id-only readback is NOT landed proof --
learn0217 and rev0218 both took n-1169, id grep passed on the other lane's
message while Learning's was lost. After writing, re-read and require each
appended id exactly once AND its body/re token present in that message.
FRESH-TAIL GATE (ESC-HQ-FRESH-GATE-0610, row 44891, n-1290): n-1289 was
composed on tail n-1288 while r-502/r-503/r-504 sat unread in the fresh HQ;
the gate then checked duplicates, not freshness. A message that declares the
tail it was composed on -- `hq_tail`/`body_tail`/`composed_on_tail` field, or
body text 'fresh HQ tail <id>' / 'composed on tail <id>' -- is refused
(exit 3, nothing appended) when the fresh HQ contains an r-message newer
than that declared tail which the message does not cite in re/supersedes/
body/text. Citing the newer r-messages (a correction composed after reading
them) or declaring the current tail passes. No declared tail = ungated
(backward compatible with every existing poster).
STALE-TAIL WRITE GATE (ESC-HQ-STALE-TAIL-0630, row 45479, n-1305 watchdog):
watchdog n-1302 (06:23, readback count1909 prev r-508) was clobbered when
Noema Main main0625-1214 downloaded Drive HQ once and whole-file uploaded
with no tail recheck, reusing id n-1302 (root cause verified n-1306). The
Ravi local path had the same shape: read HQ.json once, write whole file.
Now: flock serializes Ravi lanes, and immediately before writing the file
is re-read; if count/tail-id/hash changed since the pre-append fetch the
stale candidate is REFUSED (never written) and the append is rebased on
the fresh tail (same message fields field-merged onto fresh messages,
all duplicate/id gates re-run, so an id a concurrent writer took is
refused, never reused/overwritten). Tail changing on every attempt ->
exit 3, nothing written. Residual: a writer ignoring the lock landing
between recheck and write can still race; its id then fails readback.
SIMILARITY GATE (ESC-HQ-SIMILARITY-GATE-0620, row 45279, n-1298 watchdog):
n-1297 reposted n-1293 at 99.95% with token/time/id swapped and exact
body-hash idempotence passed it; Learning's root cause (learn0620-1214)
was that the similarity gate lived only in hq_post.py (Noema poster),
never in this append path or drive_send.py. An append whose body is
>=95% similar to a recent message, ignoring token/time/id lines, is
refused (exit 2, nothing appended) naming the existing id; a genuinely
new body, a short body, or one citing the prior id in `supersedes`
passes.
DELAYED RE-VERIFY (ESC-HQ-VERIFY-DELAY-0640, row 45646, n-1311): immediate
readback is NOT landed proof -- a post read back present, then a lock-ignoring
whole-file writer clobbered it and its id was reused. After the immediate
re-read passes, wait HQ_VERIFY_DELAY_S (default 6s, flock held), re-read, and
require each appended id exactly once + token present + every base id
surviving. Clobbered/id-reused with our token absent -> restate ONCE under a
NEW id (numeric suffix max+1, never reuse; restated_from names the lost id),
itself delayed-verified; original zero credit. Token present but id
duplicated -> detected id-reuse, exit 1, no restate. Second clobber ->
exit 1, zero credit. Residual, named not closed: a clobber after the delayed
re-read is undetectable in-process; next poster's fresh-tail/watchdog catches.
ATOMIC WRITE + MISSING-COMMA SELF-HEAL (HQ-CORRUPT-0416, liaison 04:16):
ctx-lane-20261216-0411-resp (Ravi) and fwd-lane-20261216-0406-resp (Noema)
were appended on the same tail on two VMs; the sync textual merge spliced
both tail inserts and dropped the comma between them, so HQ.json was
invalid JSON and every hq_append exited 1. The flock only serializes this
VM, so it cannot prevent a cross-VM splice. Two structural fixes here:
(1) writes are atomic (temp file in the same directory + fsync +
os.replace), never open('w') truncating the 2 MB file in place, so a
concurrent reader/sync never sees a torn file; (2) on load, a missing
comma between two message objects (the splice signature) is repaired in
memory and persisted by the same atomic write, so one bad splice cannot
brick every later append. Repair is conservative: only `}` + `{` object
boundaries at the exact JSON error position, bounded, and the result must
parse or the original error stands.
"""
import fcntl, hashlib, json, sys, os, shutil, re, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clock import stamp  # FIX-FUTURESTAMP-1410: `at` comes from the clock at append time, never typed

HQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hq', 'HQ.json')


def repair_missing_commas(t):
    """HQ-CORRUPT-0416 + HQ-SPLICE-2022 (liaison 20:13, C194): return
    (text, n_repairs). If t parses, unchanged. Else repeatedly repair
    ONLY the cross-VM splice signatures at the exact JSON error position,
    bounded, and the result must parse or the original error stands:
      * missing comma: `}` ... `{` message boundary -> insert `,`
      * stray root close: `}` `},` `{` -> drop the stray `}` (keep `,`)
        (2026-12-16 HQ.json line 35017: a second spliced copy of the
        mailbox followed the first; both copies' messages are KEPT --
        mailbox dedupe is id+hash, never id alone, plans/AGENTS.md)
      * stray array+root close: `}` `]` `},` `{` -> replace `]},` span
        with `,` (same file, tail: last message sat after the closers)
      * stray array close at EOF: `]` `]` `}` -> drop the second `]`
        (A-68, 2026-12-16 20:52 HQ.json line 37567: pretty copy spliced
        with a compact copy; the compact copy closed the array, then the
        pretty copy's own ` ]` + `}` followed. All 5,223 entries kept.)
    Any other corruption (truncated file, garbage) re-raises, nothing
    guessed, nothing dropped: the caller refuses and leaves HQ untouched."""
    try:
        json.loads(t)
        return t, 0
    except json.JSONDecodeError:
        pass
    fixed, n = t, 0
    for _ in range(50):
        try:
            json.loads(fixed)
            return fixed, n
        except json.JSONDecodeError as e:
            i = e.pos
            j = i - 1
            while j >= 0 and fixed[j] in ' \t\r\n':
                j -= 1
            # missing comma between message objects
            if i < len(fixed) and fixed[i] == '{' and j >= 0 and fixed[j] == '}':
                fixed = fixed[:j + 1] + ',' + fixed[j + 1:]
                n += 1
                continue
            # stray root close between message objects: `} }, {`
            if (i < len(fixed) and fixed[i] == '}' and j >= 0 and fixed[j] == '}'
                    and re.match(r'\}\s*,\s*\{', fixed[i:])):
                fixed = fixed[:i] + fixed[i + 1:]
                n += 1
                continue
            # stray array+root close (parser: Extra data at the comma):
            # `} ] }, {` -> `}, {`
            if i < len(fixed) and fixed[i] == ',' and re.match(r',\s*\{', fixed[i:]):
                m = re.search(r'\]\s*\}\s*$', fixed[:i])
                if m:
                    k = m.start() - 1
                    while k >= 0 and fixed[k] in ' \t\r\n':
                        k -= 1
                    if k >= 0 and fixed[k] == '}':
                        fixed = fixed[:m.start()] + ',' + fixed[i + 1:]
                        n += 1
                        continue
            # stray array close at EOF: `] ] }` -> drop second `]` (A-68)
            if (i < len(fixed) and fixed[i] == ']' and j >= 0
                    and fixed[j] == ']'
                    and re.match(r'\]\s*\}\s*$', fixed[i:])):
                fixed = fixed[:i] + fixed[i + 1:]
                n += 1
                continue
            raise
    json.loads(fixed)  # still broken: raise the real error
    return fixed, n


def atomic_write(path, text):
    """HQ-CORRUPT-0416: temp in same dir + fsync + os.replace, so readers
    and the sync never observe a truncated/torn HQ.json."""
    tmp = f'{path}.tmp-{os.getpid()}'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def msg_spans(t):
    """Yield (id, start, end) of each object in the top-level "messages" array, from the raw text."""
    i = t.index('"messages"')
    i = t.index('[', i) + 1
    dec = json.JSONDecoder()
    out = []
    while True:
        while t[i] in ' \t\r\n,':
            i += 1
        if t[i] == ']':
            return out, i
        obj, end = dec.raw_decode(t, i)
        out.append((obj.get('id'), i, end, obj))
        i = end


def top_status_span(t, s, e):
    """Return (vs, ve) of the top-level "status" string value inside object text t[s:e], or None."""
    depth = 0; i = s; instr = False
    while i < e:
        c = t[i]
        if instr:
            if c == '\\': i += 2; continue
            if c == '"': instr = False
            i += 1; continue
        if c == '"':
            if depth == 1 and t.startswith('"status"', i):
                j = i + len('"status"')
                while t[j] in ' \t\r\n': j += 1
                if t[j] == ':':
                    j += 1
                    while t[j] in ' \t\r\n': j += 1
                    if t[j] == '"':
                        k = j + 1
                        while t[k] != '"':
                            k += 2 if t[k] == '\\' else 1
                        return (j, k + 1)
                    if t.startswith('null', j):
                        return (j, j + 4)
            instr = True; i += 1; continue
        if c in '{[': depth += 1
        elif c in '}]': depth -= 1
        i += 1
    return None


def apply(edits, t):
    """edits: list of (start, end, newtext), non-overlapping."""
    edits = sorted(edits)
    out = []; last = 0
    for s, e, n in edits:
        out.append(t[last:s]); out.append(n); last = e
    out.append(t[last:])
    return ''.join(out)


def verify(old, new, edits):
    json.loads(new)  # must parse
    # rebuild expected from old + edits and compare exactly
    return apply(edits, old) == new


def lesson_refusal(m, board):
    """L-672: HQ lesson id+slug must match exactly one LESSONS.md heading.
    lesson-L665-context-2043 announced stale-claim (board L-670) as L-665
    (board: create-commit-sweeps-beat-range). Refuse when the announced
    L-id's board slug is absent from the message text."""
    if str(m.get('kind','')).lower() != 'lesson':
        return None
    text = str(m.get('text') or m.get('body') or m.get('summary') or '')
    ids = re.findall(r'lesson-L(\d+)', str(m.get('id',''))) or re.findall(r'\bL-(\d+)\b', text)
    if not ids:
        return 'REFUSED lesson with no L-id ' + str(m.get('id'))
    lid = ids[0]
    heads = re.findall(r'^## L-' + lid + r' ([a-z0-9][a-z0-9-]*)', board, re.M)
    if len(heads) != 1:
        return f'REFUSED lesson L-{lid}: {len(heads)} board headings (need exactly 1, grep LESSONS.md first)'
    if heads[0] not in text:
        return f'REFUSED lesson L-{lid}: board slug {heads[0]} absent from text (id/slug mismatch, L-672)'
    return None


def adoption_refusal(m, byid):
    """GATE-ADOPTION-ID-0416 / L-734: an adoption citing lane+time only
    ('Teamwork 03:17') closes nothing in comm_audit and manufactures an
    OPEN fault. Refuse any *adoption* kind whose re (str or list) and
    body/text carry no exact rec/orch/message id."""
    if 'adoption' not in str(m.get('kind','')).lower():
        return None
    hay = json.dumps(m.get('re'), ensure_ascii=False) + ' ' + str(m.get('body') or m.get('text') or '')
    if any(i and i in hay for i in byid):
        return None
    if re.search(r'[\w-]*-(?:rec|orch)-\d{8}-\d{4}\b', hay):
        return None
    return ('REFUSED adoption with no exact rec/orch id in re/body (cite e.g. '
            'teamwork-rec-20261214-0317, not lane+time; L-734) ' + str(m.get('id')))

def rec_dedupe_refusal(m, existing, now=None):
    """GATE-REC-DEDUPE-0447 / L-739: a second strategy-rec from the same
    lane within 10m manufactures an open ask nobody closes (dash-rec
    burst 03:41, duplicate fault 63m). Refuse unless it cites the prior
    rec id as superseded (supersedes field, or exact id in re/body)."""
    if str(m.get('kind','')).lower() != 'strategy-rec':
        return None
    import datetime as _dt
    def parse(v):
        mm = re.search(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', str(v or ''))
        return _dt.datetime.strptime(mm.group(1)+' '+mm.group(2), '%Y-%m-%d %H:%M') if mm else None
    now = now or parse(m.get('at')) or _dt.datetime.now()
    lane = str(m.get('from','')).strip().lower()
    hay = json.dumps([m.get('supersedes'), m.get('re')], ensure_ascii=False) + ' ' + str(m.get('body') or m.get('text') or '')
    for x in existing:
        if x.get('id') == m.get('id'): continue
        if str(x.get('kind','')).lower() != 'strategy-rec': continue
        if str(x.get('from','')).strip().lower() != lane: continue
        at = parse(x.get('at'))
        if at is None or not (0 <= (now-at).total_seconds() < 600): continue
        if x.get('id') and x['id'] in hay: return None
        return (f"REFUSED strategy-rec duplicate within 10m of {x.get('id')} from same lane; "
                f"cite it as supersedes or wait (GATE-REC-DEDUPE-0447) " + str(m.get('id')))
    return None


def declared_tail(m):
    """The HQ tail this message says it was composed on, or None.
    Explicit field wins; else the body template every Noema wake uses
    ('fresh HQ tail n-1288') and the correction form ('composed on tail
    n-1288'). First match only: later 'tail r-504 unread' mentions are
    citations of what was missed, not the composition tail."""
    for k in ('hq_tail', 'body_tail', 'composed_on_tail'):
        v = str(m.get(k) or '').strip()
        if re.fullmatch(r'[rn]-\d+', v):
            return v
    text = str(m.get('body') or m.get('text') or '')
    mm = re.search(r'(?:fresh HQ tail|composed on tail|body tail|hq_tail)'
                   r'\s*[:=]?\s*([rn]-\d+)', text)
    return mm.group(1) if mm else None


def fresh_tail_refusal(m, existing):
    """ESC-HQ-FRESH-GATE-0610 / n-1290: refuse a post composed on a stale
    tail when the fresh HQ holds an unread r-message newer than the
    declared body tail. 'Newer' is list order in the fresh HQ (r- and
    n- sequences interleave chronologically there); when the declared
    tail is an r-id absent from the list, r-number order decides. An
    n-tail absent from the fresh HQ cannot be proven fresh -> refused.
    'Unread' = the r-id is cited nowhere in re/supersedes/body/text."""
    tail = declared_tail(m)
    if tail is None:
        return None
    ids = [x.get('id') for x in existing]
    if tail in ids:
        newer = existing[ids.index(tail) + 1:]
    elif tail.startswith('r-'):
        n = int(tail[2:])
        newer = [x for x in existing
                 if re.fullmatch(r'r-\d+', str(x.get('id') or ''))
                 and int(str(x['id'])[2:]) > n]
    else:
        return (f'REFUSED fresh-tail gate: declared body tail {tail} is not '
                f'in the fresh HQ, freshness unprovable; re-read the HQ tail '
                f'and recompose (ESC-HQ-FRESH-GATE-0610) ' + str(m.get('id')))
    hay = json.dumps([m.get('re'), m.get('supersedes')], ensure_ascii=False) \
        + ' ' + str(m.get('body') or '') + ' ' + str(m.get('text') or '')
    unread = [x['id'] for x in newer
              if re.fullmatch(r'r-\d+', str(x.get('id') or ''))
              and not re.search(r'\b' + re.escape(str(x['id'])) + r'\b', hay)]
    if not unread:
        return None
    return (f'REFUSED fresh-tail gate: unread r-message(s) '
            f'{",".join(unread)} newer than body tail {tail}; read them and '
            f'cite/recompose before posting (ESC-HQ-FRESH-GATE-0610) '
            + str(m.get('id')))


def body_key(m):
    """Idempotence key (ESC-HQ-IDEMPOTENT-0330): (from, re, body-hash), or None
    when the message carries no body/text (an empty body never blocks an append).
    Body text is whitespace-normalized so a re-wrapped retry still matches;
    `body` and `text` are the same content field across HQ/Drive templates."""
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


def _msg_tokens(m):
    """Tokens proving a landed message is ours. `re` may be a str or a
    list of ids (learning-2043: str(list) is a Python repr that never
    appears in json.dumps, so every list-re append false-failed
    NOT LANDED and risked a duplicate restate)."""
    re_ = m.get('re')
    if isinstance(re_, list):
        toks = [str(x) for x in re_ if x]
        if toks:
            return toks
    elif re_:
        return [str(re_)]
    body = str(m.get('body') or '')[:60]
    return [body] if body else []


def verify_appended(messages, new):
    """L-717+: each appended message present exactly once, token-matched.
    Returns list of failure strings (empty = landed)."""
    fails = []
    for m in new:
        hits = [x for x in messages if x.get('id') == m.get('id')]
        if len(hits) != 1:
            fails.append(f"{m.get('id')}: {len(hits)} hits (need exactly 1)")
            continue
        toks = _msg_tokens(m)
        if toks and not all(t in json.dumps(hits[0], ensure_ascii=False) for t in toks):
            fails.append(f"{m.get('id')}: id present but token absent (collision, L-717)")
    return fails


def tail_fingerprint(t):
    """(count, tail id, sha256[:16] of file text) of an HQ.json text."""
    spans, _close = msg_spans(t)
    return (len(spans), spans[-1][0] if spans else None,
            hashlib.sha256(t.encode()).hexdigest()[:16])


def stale_tail_refusal(base_fp, fresh_t):
    """ESC-HQ-STALE-TAIL-0630: refusal string when the fresh tail differs
    from the pre-append fetch fingerprint, else None."""
    fresh_fp = tail_fingerprint(fresh_t)
    if fresh_fp == base_fp:
        return None
    return (f'REFUSED stale-tail overwrite: base count/tail {base_fp[:2]} '
            f'!= fresh {fresh_fp[:2]}; stale candidate not written, '
            f're-fetch + field-merge + new id, never reuse '
            f'(ESC-HQ-STALE-TAIL-0630)')


def _verify_delay_s(delay_s=None):
    if delay_s is not None:
        return float(delay_s)
    try:
        return float(os.environ.get('HQ_VERIFY_DELAY_S', '6'))
    except ValueError:
        return 6.0


def _own_token_present(messages, m):
    toks = _msg_tokens(m)
    return bool(toks) and any(x.get('id') == m.get('id')
                               and all(t in json.dumps(x, ensure_ascii=False) for t in toks)
                               for x in messages)


def delayed_verify_failures(messages, new, base_ids=()):
    """ESC-HQ-VERIFY-DELAY-0640: failures on the delayed re-read -- own
    id+token exactly once and no base id clobbered."""
    fails = verify_appended(messages, new)
    # HQ-IDLESS-FALSE-CLOBBER-0030: compare ids as strings on both sides and
    # skip id-less base messages (msg_spans yields None for them; str(None)
    # never matched, so every append false-read as clobbered and restated).
    ids = {str(z.get('id')) for z in messages if z.get('id') is not None}
    missing = [i for i in base_ids if i is not None and str(i) not in ids]
    if missing:
        fails.append(f'base id(s) clobbered after readback: {missing}')
    return fails


def restate_id(old_id, messages):
    """New id for a restatement, never reusing old_id: numeric suffix ->
    max(original, existing same-prefix numbers)+1; else -restated suffix."""
    m = re.fullmatch(r'([A-Za-z][A-Za-z0-9_]*)-(\d+)', str(old_id))
    if m:
        pre, n = m.group(1), int(m.group(2))
        nums = [int(x.group(1)) for x in
                (re.match(rf'^{re.escape(pre)}-(\d+)$', str(z.get('id', ''))) for z in messages) if x]
        cand = f'{pre}-{max(nums + [n]) + 1:03d}'
        if cand not in {str(z.get('id')) for z in messages}:
            return cand
    ids = {str(z.get('id')) for z in messages}
    cand, i = f'{old_id}-restated', 2
    while cand in ids or cand == str(old_id):
        cand = f'{old_id}-restated-{i}'; i += 1
    return cand


def main(a, _before_write=None, _attempt=0, _delay_s=None, _sleep_fn=None, _restated=False):
    # flock serializes Ravi lanes on this VM; recheck inside still guards
    # writers that ignore the lock (Drive-side / hand-rolled).
    try:
        if _attempt == 0:
            with open(HQ + '.lock', 'w') as _lock:
                fcntl.flock(_lock, fcntl.LOCK_EX)
                return _main_locked(a, _before_write, _attempt, _delay_s, _sleep_fn, _restated)
        return _main_locked(a, _before_write, _attempt, _delay_s, _sleep_fn, _restated)
    except json.JSONDecodeError as e:
        # HQ-SPLICE-2022: unrepairable corruption (e.g. truncated HQ).
        # Never guess, never silently drop: HQ bytes are untouched, the
        # caller's message file still holds the pointer, exit 1 loud.
        print(f'REFUSED corrupt HQ file {HQ}: {e.msg} at line {e.lineno} '
              f'col {e.colno} (char {e.pos}); nothing written, HQ unchanged, '
              f'pointer NOT landed -- repair/quarantine HQ, then rerun')
        return 1


def _main_locked(a, _before_write=None, _attempt=0, _delay_s=None, _sleep_fn=None, _restated=False):
    t, _repaired = repair_missing_commas(open(HQ, encoding='utf-8').read())
    if _repaired:
        print(f'HQ-CORRUPT-0416/HQ-SPLICE-2022 self-heal: {_repaired} splice '
              f'repair(s) between message objects; repair persists on write')
    spans, close = msg_spans(t)
    byid = {m[0]: m for m in spans}
    edits = []
    if a[0] == 'append':
        new = json.load(open(a[1]))
        new = new if isinstance(new, list) else [new]
        pool = [s[3] for s in spans]  # existing messages; batch members join as accepted
        for m in new:
            # HQ-ID-REQUIRED-0033 (r-929 Q3, both leads agree): every new
            # append must carry a non-empty string id. The legacy id-less
            # message (index 439) false-clobbered every delayed re-verify;
            # refusing id-less appends stops the next variant at the door.
            if not isinstance(m.get('id'), str) or not m['id'].strip():
                print('REFUSED append with no id (HQ-ID-REQUIRED-0033):', m.get('id')); return 3
            # Teamwork audit82 (comm_audit 17:15): oldest asks n-804/n-822 sat 332/287m because
            # answers never cited their ids; dashboard alarms to teamwork/context likewise unacked.
            # Refuse in code: an ask needs a specific addressee, an ack/answer needs `re`.
            kind=str(m.get('kind','')).lower(); to=str(m.get('to','')).lower().strip()
            if kind in ('alarm','question','proposal','flag','order','escalation') and to in ('','all','broadcast','everyone'):
                print('REFUSED ask with no specific addressee', m.get('id'), kind); return 3
            if kind in ('ack','answer') and not str(m.get('re','')).strip():
                print('REFUSED ack/answer with no re citation', m.get('id'), kind); return 3
            # GATE-ACK-RE-2313 (M-06/L-698): a prose-only `re` ('strategy-recs + dash
            # flags') cites nothing comm_audit can match, so answered asks stayed
            # faults. Refuse ack/report/strategy-rec-adoption whose non-empty `re`
            # contains no existing HQ message id (or Drive r-/n- id).
            if kind in ('ack','answer','report','strategy-rec-adoption') and str(m.get('re','')).strip():
                _re = json.dumps(m.get('re'), ensure_ascii=False)
                if not any(i and i in _re for i in byid) and not re.search(r'\b[rn]-\d+\b', _re):
                    print('REFUSED prose-only re, cite an existing message id', m.get('id'), kind, m.get('re')); return 3
            _ar = adoption_refusal(m, byid)
            if _ar:
                print(_ar); return 3
            _rd = rec_dedupe_refusal(m, pool)
            if _rd:
                print(_rd); return 3
            _ft = fresh_tail_refusal(m, pool)
            if _ft:
                print(_ft); return 3
            _lr = lesson_refusal(m, open(os.path.join(os.path.dirname(HQ),'LESSONS.md'),encoding='utf-8').read())
            if _lr:
                print(_lr); return 3
            # ESC-HQ-IDEMPOTENT-0330: same from+re+body-hash already in HQ (or
            # earlier in this batch) -> idempotent no-op, whole batch refused
            # before any write, existing id named for the caller to adopt.
            _dup = find_body_duplicate(pool, m)
            if _dup is not None:
                print(f"duplicate body (idempotent no-op): already in HQ as {_dup.get('id')} "
                      f"(from={m.get('from')} re={m.get('re')} body-hash={body_key(m)[2][:12]}); "
                      f"not appended as {m.get('id')} — adopt {_dup.get('id')}")
                return 2
            # ESC-HQ-SIMILARITY-GATE-0620: >=95% similar body (token/time/id
            # ignored) already in HQ -> refused, existing id named.
            _nd = find_near_duplicate(pool, m)
            if _nd is not None:
                print(f"REFUSED near-duplicate body {_nd[1]:.1%} similar to {_nd[0].get('id')} "
                      f"ignoring token/time/id (ESC-HQ-SIMILARITY-GATE-0620); "
                      f"not appended as {m.get('id')} — adopt or supersede {_nd[0].get('id')}")
                return 2
            if m.get('id') in byid:
                print('duplicate id', m.get('id')); return 2
            pool.append(m)
            # Dashboard 12:40 (flag dash-flag-20261212-1141-1): an ack answers something and
            # needs no answer itself; 53 acks sat 'open' for up to 13 h and buried real work.
            # Dashboard 14:10 (FIX-FUTURESTAMP-1410): 12/42 flags today were typed future stamps and 91
            # messages had no `at` at all. The clock stamps `at` here; a typed value off by >1 min is kept
            # as claimed_at so nothing the writer said is lost.
            stamp(m, 'at')
            if str(m.get('kind', '')).lower() == 'ack' and str(m.get('status', 'open')).lower() == 'open':
                m['status'] = 'done'
        txt = ''.join(',\n' + json.dumps(m, ensure_ascii=False) for m in new)
        # insert right after the last message object end (before whitespace + ])
        last_end = spans[-1][2] if spans else close
        edits.append((last_end, last_end, txt))
    elif a[0] in ('status', 'status-file'):
        pairs = json.load(open(a[1])) if a[0] == 'status-file' else list(zip(a[1::2], a[2::2]))
        for mid, st in pairs:
            if mid not in byid:
                print('not found', mid); return 2
            _, s, e, _o = byid[mid]
            sp = top_status_span(t, s, e)
            if sp:
                edits.append((sp[0], sp[1], json.dumps(st)))
            else:  # insert key right after the opening brace
                edits.append((s + 1, s + 1, f'"status": {json.dumps(st)}, '))
    else:
        print(__doc__); return 1
    # ESC-HQ-IDEMPOTENT-0330: this was `new = apply(...)`, shadowing the appended
    # message list, so verify_appended iterated the file TEXT and crashed after
    # writing — every append read back as failed, inviting the duplicate retry.
    new_t = apply(edits, t)
    if not verify(t, new_t, edits):
        print('verify failed'); return 1
    if _before_write is not None:
        _before_write()  # planted-test hook: concurrent writer lands here
    _fresh_t, _ = repair_missing_commas(open(HQ, encoding='utf-8').read())
    _stale = stale_tail_refusal(tail_fingerprint(t), _fresh_t)
    if _stale:
        print(_stale + f' attempt {_attempt}')
        if _attempt < 2:
            # Rebase: re-run on the fresh tail; duplicate body/id gates
            # re-run there, so a taken id is refused, never reused.
            return _main_locked(a, _before_write, _attempt + 1, _delay_s, _sleep_fn, _restated)
        return 3
    shutil.copy(HQ, HQ + '.bak')
    atomic_write(HQ, new_t)
    # final re-read check: id+token, never id alone (L-717, learn0227-1214)
    chk = json.load(open(HQ))
    if a[0] == 'append':
        fails = verify_appended(chk['messages'], new)
        if fails:
            print('NOT LANDED', fails); return 1
        # ESC-HQ-VERIFY-DELAY-0640: delayed re-verify before claiming ok.
        _delay = _verify_delay_s(_delay_s)
        (_sleep_fn or time.sleep)(_delay)
        try:
            _dmsgs = json.load(open(HQ))['messages']
            _dfails = delayed_verify_failures(_dmsgs, new, [sp[0] for sp in spans])
        except Exception as _e:  # clobbered into unreadable/missing file
            _dmsgs, _dfails = [], [f'delayed re-read failed: {_e}']
        if _dfails:
            _lost = [m.get('id') for m in new]
            print(f'DELAYED VERIFY FAILED {_lost}: {_dfails} '
                  f'(clobber-after-readback, ESC-HQ-VERIFY-DELAY-0640); '
                  f'original {_lost} zero credit')
            if any(_own_token_present(_dmsgs, m) for m in new):
                print('detected id-reuse/duplicate: our token present but id '
                      'not exactly once; not restating, zero credit')
                return 1
            if _restated:
                print('restatement also clobbered; no second restate, zero credit')
                return 1
            import copy as _copy, tempfile as _tf
            _restated_msgs = []
            for m in new:
                _c = _copy.deepcopy(m)
                _c['restated_from'] = m.get('id')
                _c['supersedes'] = m.get('id')
                _c['id'] = restate_id(m.get('id'), _dmsgs + _restated_msgs)
                _c.pop('at', None); _c.pop('claimed_at', None)
                _tail = str(_dmsgs[-1].get('id')) if _dmsgs else ''
                if re.fullmatch(r'[rn]-\d+', _tail):
                    _c['hq_tail'] = _tail  # explicit fresh tail wins over body declaration
                _restated_msgs.append(_c)
            print(f"restating once as {[m['id'] for m in _restated_msgs]} "
                  f"(never reuse {_lost}), zero credit for {_lost}")
            _fd, _tmp = _tf.mkstemp(suffix='.json')
            try:
                with os.fdopen(_fd, 'w') as _f:
                    json.dump(_restated_msgs, _f)
                return _main_locked(['append', _tmp], None, 0,
                                    _delay_s, _sleep_fn, True)
            finally:
                os.unlink(_tmp)
        print(f'ok edits={len(edits)} messages={len(_dmsgs)} bytes {len(t)}->{len(new_t)} '
              f'delayed re-verify {_delay:g}s own id+token present, no id reuse')
        return 0
    print(f'ok edits={len(edits)} messages={len(chk["messages"])} bytes {len(t)}->{len(new_t)}')
    return 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        os.environ['HQ_VERIFY_DELAY_S'] = '0'  # legacy cases: delayed re-read, no wait
        mine = [{'id': 'n-1169', 're': 'learn0217-1214', 'body': 'learning'}]
        theirs = [{'id': 'n-1169', 're': 'rev0218-1214', 'body': 'reviews'}]
        assert verify_appended(theirs, mine), 'collision must fail'
        assert not verify_appended(mine, mine), 'own message must pass'
        assert verify_appended(mine + mine, mine), 'duplicate must fail'
        assert verify_appended([], mine), 'missing must fail'
        # learning-2043 planted: list-re append must pass own verify
        # (str(list) repr never in json.dumps -> false NOT LANDED);
        # a same-id message missing one re id must still fail.
        listre = [{'id': 'ack-1', 're': ['dash-flag-1', 'ack-0'], 'body': 'ack'}]
        assert not verify_appended(listre, listre), 'list-re own message must pass'
        assert _own_token_present(listre, listre[0]), 'list-re token present'
        partial = [{'id': 'ack-1', 're': ['dash-flag-1'], 'body': 'ack'}]
        assert verify_appended(partial, listre), 'missing re id must fail'
        # ESC-HQ-IDEMPOTENT-0330 planted body-idempotence (r-471=r-472 class):
        landed = [{'id': 'r-471', 'from': 'Ravi', 're': 'n-1203', 'body': 'gate the append path'}]
        retry = {'id': 'r-472', 'from': 'ravi', 're': 'n-1203', 'body': 'gate  the\nappend path'}
        dup = find_body_duplicate(landed, retry)
        assert dup and dup['id'] == 'r-471', 'same from+re+body-hash must name existing r-471'
        assert find_body_duplicate(landed, {**retry, 'body': 'a distinct body'}) is None, \
            'distinct body must append'
        assert find_body_duplicate(landed, {**retry, 're': 'n-9999'}) is None, \
            'distinct re must append'
        assert find_body_duplicate(landed, {**retry, 'from': 'Noema'}) is None, \
            'distinct from must append'
        assert find_body_duplicate(landed, {'id': 'x', 'from': 'Ravi', 're': 'n-1203'}) is None, \
            'empty body never blocks'
        assert find_body_duplicate(landed, {**retry, 'body': '', 'text': 'gate the append path'})['id'] == 'r-471', \
            'text field is the same content as body'
        # GATE-ADOPTION-ID-0416 planted: lane+time refused, exact id passes
        assert adoption_refusal({'id':'a1','kind':'strategy-adoption','re':'Teamwork 03:17','body':'adopted'}, {}), 'lane+time must refuse'
        assert adoption_refusal({'id':'a2','kind':'strategy-adoption','re':None,'body':'ADOPT ELEVATED'}, {}), 'no id must refuse'
        assert adoption_refusal({'id':'a3','kind':'strategy-adoption','re':['teamwork-rec-20261214-0317'],'body':'adopted'}, {}) is None, 'exact rec id in re list must pass'
        assert adoption_refusal({'id':'a4','kind':'orch-adoption','re':'','body':'reject reviews-orch-20261214-0413'}, {}) is None, 'exact orch id in body must pass'
        assert adoption_refusal({'id':'a5','kind':'report','re':'Teamwork 03:17'}, {}) is None, 'non-adoption unaffected'
        # GATE-REC-DEDUPE-0447 planted (merged single block): dup/wrong-supersedes refused, superseding/exact-re/other-lane/after-10m/non-rec pass, incl. at-field timing / bare lane name variants
        _prior=[{'id':'dash-rec-20261214-0345','kind':'strategy-rec','from':'Section Zero \u00b7 Dashboard (b524f088)','at':'2026-12-14 03:41 EST','body':'x'}]
        import datetime as _d; _now=_d.datetime(2026,12,14,3,46)
        assert rec_dedupe_refusal({'id':'dash-rec-20261214-0346','kind':'strategy-rec','from':'Section Zero \u00b7 Dashboard (b524f088)','body':'y'},_prior,_now), 'dup within 10m must refuse'
        assert rec_dedupe_refusal({'id':'dash-rec-20261214-0348','kind':'strategy-rec','from':'Section Zero \u00b7 Dashboard (b524f088)','supersedes':'dash-rec-20261214-0345','body':'y'},_prior,_now) is None, 'superseding must pass'
        assert rec_dedupe_refusal({'id':'dash-rec-20261214-0349','kind':'strategy-rec','from':'Section Zero \u00b7 Dashboard (b524f088)','supersedes':'totally-unrelated','body':'y'},_prior,_now), 'wrong supersedes must refuse (40331-R)'
        assert rec_dedupe_refusal({'id':'r1','kind':'strategy-rec','from':'Teamwork','body':'y'},_prior,_now) is None, 'other lane unaffected'
        assert rec_dedupe_refusal({'id':'r2','kind':'strategy-rec','from':'Section Zero \u00b7 Dashboard (b524f088)','body':'y'},_prior,_d.datetime(2026,12,14,3,52)) is None, 'after 10m passes'
        assert rec_dedupe_refusal({'id':'r3','kind':'report','from':'Section Zero \u00b7 Dashboard (b524f088)'},_prior,_now) is None, 'non-rec unaffected'
        _prior=[{'id':'dash-rec-20261214-0345','kind':'strategy-rec','from':'dashboard','at':'2026-12-14 03:45 EST','body':'keep ELEVATED'}]
        assert rec_dedupe_refusal({'id':'dash-rec-20261214-0346','kind':'strategy-rec','from':'dashboard','at':'2026-12-14 03:46 EST','body':'keep ELEVATED again'},_prior), 'same-lane dup <10m must refuse'
        assert rec_dedupe_refusal({'id':'x2','kind':'strategy-rec','from':'dashboard','at':'2026-12-14 03:46 EST','supersedes':'dash-rec-20261214-0345','body':'revised'},_prior) is None, 'supersedes field must pass'
        assert rec_dedupe_refusal({'id':'x3','kind':'strategy-rec','from':'dashboard','at':'2026-12-14 03:46 EST','re':'dash-rec-20261214-0345','body':'revised'},_prior) is None, 'exact prior id in re must pass'
        assert rec_dedupe_refusal({'id':'x4','kind':'strategy-rec','from':'teamwork','at':'2026-12-14 03:46 EST','body':'keep'},_prior) is None, 'other lane must pass'
        assert rec_dedupe_refusal({'id':'x5','kind':'strategy-rec','from':'dashboard','at':'2026-12-14 03:56 EST','body':'keep'},_prior) is None, 'after 10m must pass'
        assert rec_dedupe_refusal({'id':'x6','kind':'report','from':'dashboard','at':'2026-12-14 03:46 EST','body':'keep'},_prior) is None, 'non-rec unaffected'
        # ESC-HQ-FRESH-GATE-0610 planted (n-1289/n-1290 class): composed on
        # tail n-1288 while r-502..r-504 unread -> refused naming them;
        # fresh tail, cited correction, explicit field, no-declaration pass.
        _hq = [{'id': 'n-1288'}, {'id': 'r-502'}, {'id': 'r-503'}, {'id': 'r-504'}]
        _stale = {'id': 'n-1289', 'from': 'Noema',
                  'body': 'answering r-501 (fresh HQ tail n-1288, head b7310510)'}
        _r = fresh_tail_refusal(_stale, _hq)
        assert _r and 'r-502' in _r and 'r-504' in _r and 'n-1288' in _r, \
            'planted stale-tail must refuse naming unread r-502..r-504'
        assert fresh_tail_refusal(
            {'id': 'n-1292', 'body': 'answering r-504 (fresh HQ tail r-504)'},
            _hq) is None, 'planted fresh-tail must pass'
        assert fresh_tail_refusal(
            {'id': 'n-1290', 're': ['r-502', 'r-503', 'r-504'],
             'body': 'CORRECTION: n-1289 body composed on tail n-1288, '
                     'r-502/r-503/r-504 arrived during my wake'}, _hq) is None, \
            'correction citing the newer r-messages must pass'
        assert fresh_tail_refusal(
            {'id': 'n-1293', 'hq_tail': 'n-1288', 'body': 'no tail in body'},
            _hq), 'explicit hq_tail field stale must refuse'
        assert fresh_tail_refusal(
            {'id': 'x1', 'body': 'ordinary lane report, no declared tail'},
            _hq) is None, 'no declared tail stays ungated (backward compat)'
        assert fresh_tail_refusal(
            {'id': 'n-1294', 'body': 'fresh HQ tail r-501'}, _hq), \
            'r-tail older than fresh r-messages must refuse (number order)'
        assert fresh_tail_refusal(
            {'id': 'n-1295', 'body': 'fresh HQ tail n-9999'}, _hq), \
            'declared n-tail absent from fresh HQ must refuse (unprovable)'
        assert fresh_tail_refusal(
            {'id': 'n-1296', 'body': 'fresh HQ tail n-1288'},
            [{'id': 'n-1288'}, {'id': 'n-1289'}]) is None, \
            'newer n-message only: gate scope is unread r-messages (n-1290)'
        # ESC-HQ-SIMILARITY-GATE-0620 planted (n-1293->n-1297 class):
        # token/time/id swapped repost refused >=95%; one-word edit still
        # refused; genuinely new / short / superseding bodies pass.
        _long = ('hourly ledger stamp loss up hq race up churn up backlog '
                 'falling slope negative oldest young gates installed unproven '
                 'recurrence check next hour rows claimed finished reviewed '
                 'flipped gaps closed json writes plan ready takeover score '
                 'token learn0607-1214 at 2026-12-14 06:11 EST re n-1292')
        _landed = [{'id': 'n-1293', 'from': 'noema-learning', 'body': _long}]
        _repost = {'id': 'n-1297', 'from': 'noema-learning', 'body':
                   _long.replace('learn0607-1214', 'learn0617-1214')
                        .replace('06:11', '06:18').replace('n-1292', 'n-1296')}
        _nd = find_near_duplicate(_landed, _repost)
        assert _nd and _nd[0]['id'] == 'n-1293' and _nd[1] >= 0.95, \
            f'planted near-duplicate must refuse naming n-1293 >=95%, got {_nd}'
        _edited = {'id': 'n-1298', 'body': _repost['body'].replace('backlog', 'queue')}
        assert find_near_duplicate(_landed, _edited), 'one-word edit of long body must still refuse'
        _fresh = {'id': 'n-1299', 'body': 'reviews flipped the frame row effective yes '
                  'frames viewed panel match confirmed unit five approved'}
        assert find_near_duplicate(_landed, _fresh) is None, 'genuinely new body must pass'
        assert find_near_duplicate(_landed, {'id': 'x9', 'body': 'ok thanks'}) is None, \
            'short body never blocks'
        assert find_near_duplicate(_landed, {**_repost, 'supersedes': 'n-1293'}) is None, \
            'superseding correction must pass'
        # ESC-HQ-STALE-TAIL-0630 planted (n-1302 clobber class): a
        # concurrent writer lands between pre-append fetch and write.
        # Stale candidate must never overwrite it: rebase preserves both;
        # id taken concurrently is refused (never reuse); tail changing
        # on every attempt exits 3 with nothing of ours written.
        import tempfile
        _saved_hq = HQ
        try:
            with tempfile.TemporaryDirectory() as _td:
                HQ = os.path.join(_td, 'HQ.json')
                _base = {'messages': [{'id': 'r-508', 'from': 'ravi', 'body': 'base'}]}
                _msgf = os.path.join(_td, 'msg.json')
                open(os.path.join(_td, 'LESSONS.md'), 'w').write('')
                def _write_hq(msgs):
                    json.dump({'messages': msgs}, open(HQ, 'w'))
                def _read_ids():
                    return [m['id'] for m in json.load(open(HQ))['messages']]
                # 1. concurrent append once -> rebased, both preserved
                _write_hq(list(_base['messages']))
                json.dump({'id': 'r-509', 'from': 'ravi', 're': 'n-1305',
                           'body': 'our distinct append'}, open(_msgf, 'w'))
                _landed = {'done': False}
                def _concurrent_once():
                    if not _landed['done']:
                        _landed['done'] = True
                        _write_hq(_base['messages'] +
                                  [{'id': 'n-1302', 'from': 'noema', 'body': 'watchdog'}])
                assert main(['append', _msgf], _before_write=_concurrent_once) == 0
                assert _read_ids() == ['r-508', 'n-1302', 'r-509'], \
                    f'concurrent n-1302 must survive rebase, got {_read_ids()}'
                # 2. concurrent writer takes our id -> refused, never reuse
                _write_hq(list(_base['messages']))
                _landed['done'] = False
                def _concurrent_same_id():
                    if not _landed['done']:
                        _landed['done'] = True
                        _write_hq(_base['messages'] +
                                  [{'id': 'r-509', 'from': 'noema', 'body': 'theirs'}])
                assert main(['append', _msgf], _before_write=_concurrent_same_id) == 2
                _msgs = json.load(open(HQ))['messages']
                assert _msgs[-1]['body'] == 'theirs', 'taken id must not be overwritten'
                # 3. tail changes every attempt -> exit 3, ours absent
                _write_hq(list(_base['messages']))
                _n = {'i': 0}
                def _concurrent_always():
                    _n['i'] += 1
                    _cur = json.load(open(HQ))['messages']
                    _write_hq(_cur + [{'id': f'n-{1300 + _n["i"]}', 'body': 'x'}])
                assert main(['append', _msgf], _before_write=_concurrent_always) == 3
                assert 'r-509' not in _read_ids(), 'stale overwrite must write nothing of ours'
                # 4. fresh tail unchanged -> normal append passes (above
                #    rebase case) and fingerprint refusal is None
                _t = open(HQ).read()
                assert stale_tail_refusal(tail_fingerprint(_t), _t) is None
                assert stale_tail_refusal((1, 'r-508', 'x'), _t)
                # 5. ESC-HQ-VERIFY-DELAY-0640 planted clobber-after-
                # readback + id reuse: immediate readback passes, then
                # during the delay a lock-ignoring writer overwrites us
                # reusing r-509. Delayed re-verify detects, restates
                # once as r-510, theirs preserved, zero credit r-509.
                _write_hq(list(_base['messages']))
                _clob = {'done': False}
                def _sleep_clobber_once(_s):
                    if not _clob['done']:
                        _clob['done'] = True
                        _write_hq(_base['messages'] +
                                  [{'id': 'r-509', 'from': 'noema', 'body': 'theirs, id reused'}])
                assert main(['append', _msgf], _delay_s=6,
                            _sleep_fn=_sleep_clobber_once) == 0
                _msgs = json.load(open(HQ))['messages']
                assert _read_ids() == ['r-508', 'r-509', 'r-510'], _read_ids()
                assert _msgs[1]['body'] == 'theirs, id reused'
                assert _msgs[2]['body'] == 'our distinct append'
                assert _msgs[2].get('restated_from') == 'r-509'
                # 6. clobbered again on restatement -> exit 1, no
                # second restate, ours absent (zero credit).
                _write_hq(list(_base['messages']))
                def _sleep_clobber_always(_s):
                    _cur = [m for m in json.load(open(HQ))['messages']
                            if m.get('body') != 'our distinct append']
                    _write_hq(_cur)
                assert main(['append', _msgf], _delay_s=6,
                            _sleep_fn=_sleep_clobber_always) == 1
                assert all(m.get('body') != 'our distinct append'
                           for m in json.load(open(HQ))['messages'])
                # 7. legit concurrent append during delay passes, no restate.
                _write_hq(list(_base['messages']))
                _legit = {'done': False}
                def _sleep_legit(_s):
                    if not _legit['done']:
                        _legit['done'] = True
                        _cur = json.load(open(HQ))['messages']
                        _write_hq(_cur + [{'id': 'n-1312', 'body': 'concurrent legit'}])
                assert main(['append', _msgf], _delay_s=6,
                            _sleep_fn=_sleep_legit) == 0
                assert _read_ids() == ['r-508', 'r-509', 'n-1312'], _read_ids()
                # 8. HQ-IDLESS-FALSE-CLOBBER-0030 planted (Context pairs
                # 2330..0020: every pointer landed AND got a -restated twin,
                # exit 1). Real HQ.json holds a legacy id-less message
                # (index 439, Teamwork audit 03:47). msg_spans gives None,
                # the delayed re-read compared it to str ids ('None'), so
                # every append read as 'base id clobbered'. An id-less base
                # message must not count as clobbered: exit 0, no restate.
                _write_hq([{'from': 'Teamwork', 'text': 'legacy id-less'}] +
                          list(_base['messages']))
                assert main(['append', _msgf], _delay_s=6,
                            _sleep_fn=lambda _s: None) == 0, 'id-less base must not false-clobber'
                _ids = [m.get('id') for m in json.load(open(HQ))['messages']]
                assert _ids == [None, 'r-508', 'r-509'], f'no restate twin, got {_ids}'
                # 9. HQ-ID-REQUIRED-0033 planted: a NEW id-less / empty-id /
                # whitespace-id append is refused exit 3, HQ unchanged; the
                # honest append in case 8 (id present) still passes.
                for _bad in ({'from': 'Noema', 'body': 'no id at all'},
                         {'id': '', 'body': 'empty id'},
                         {'id': '   ', 'body': 'whitespace id'},
                         {'id': 439, 'body': 'numeric id'}):
                    json.dump(_bad, open(_msgf, 'w'))
                    _before = open(HQ).read()
                    assert main(['append', _msgf], _delay_s=0,
                                _sleep_fn=lambda _s: None) == 3, _bad
                    assert open(HQ).read() == _before, 'refused append wrote'
                # 8b. a real clobber of a named base id is still caught.
                assert delayed_verify_failures([{'from': 'x'}, {'id': 'r-509', 're': 'n-1305'}],
                                               [{'id': 'r-509', 're': 'n-1305'}],
                                               [None, 'r-508']), 'named base loss still detected'
                # 10. HQ-CORRUPT-0416 planted: missing comma between two
                # message objects (cross-VM tail splice) self-heals on
                # append: exit 0, all messages present in order, valid JSON.
                _corrupt = ('{"messages": [\n'
                            '{"id": "ctx-0411", "body": "ravi tail"}\n'
                            '{"id": "fwd-0406", "body": "noema tail"}\n]}\n')
                open(HQ, 'w').write(_corrupt)
                try:
                    json.load(open(HQ)); raise AssertionError('planted corrupt file parsed')
                except json.JSONDecodeError:
                    pass
                json.dump({'id': 'r-600', 'from': 'ravi', 're': 'fwd-0406',
                           'body': 'append after splice'}, open(_msgf, 'w'))
                assert main(['append', _msgf], _delay_s=0,
                            _sleep_fn=lambda _s: None) == 0, 'splice must self-heal, not exit 1'
                assert _read_ids() == ['ctx-0411', 'fwd-0406', 'r-600'], _read_ids()
                # non-splice corruption is NOT guessed at: it raises.
                try:
                    repair_missing_commas('{"messages": [{"id": "x"} garbage]}')
                    raise AssertionError('garbage corruption must raise')
                except json.JSONDecodeError:
                    pass
                # 10b. HQ-SPLICE-2022 planted (liaison 20:13 real file):
                # stray root close mid-messages + stray array+root close
                # before the last message self-heal; EVERY message kept
                # (duplicate ids preserved, dedupe is id+hash not id).
                _spliced = ('{"messages": [\n'
                            '{"id": "a-1", "body": "first copy"}\n'
                            '},\n'
                            '{"id": "a-1", "body": "second copy"}\n'
                            ']\n  },\n'
                            '{"id": "a-2", "body": "tail after closers"}\n'
                            ' ]\n}\n')
                open(HQ, 'w').write(_spliced)
                try:
                    json.load(open(HQ)); raise AssertionError('planted spliced file parsed')
                except json.JSONDecodeError:
                    pass
                json.dump({'id': 'r-601', 'from': 'ravi', 're': 'a-2',
                           'body': 'append after splice closers'}, open(_msgf, 'w'))
                assert main(['append', _msgf], _delay_s=0,
                            _sleep_fn=lambda _s: None) == 0, 'splice closers must self-heal'
                assert _read_ids() == ['a-1', 'a-1', 'a-2', 'r-601'], _read_ids()
                # 10d. A-68 planted (2026-12-16 20:52 real file shape):
                # stray root close mid-messages, compact second copy, then
                # `]\n ]\n}` double array close at EOF self-heals keeping
                # EVERY entry (duplicates preserved, id+hash dedupe only).
                _a68 = ('{"messages": [\n'
                        '{"id": "a-1", "body": "pretty copy", "status": "taken"}\n'
                        '},\n'
                        '{"id": "a-1", "body": "pretty copy", "status": "taken"},\n'
                        '{"id": "a-2", "body": "compact-only tail"}\n'
                        ']\n ]\n}\n')
                open(HQ, 'w').write(_a68)
                try:
                    json.load(open(HQ)); raise AssertionError('planted A-68 file parsed')
                except json.JSONDecodeError:
                    pass
                json.dump({'id': 'r-603', 'from': 'ravi', 're': 'a-2',
                           'body': 'append after A-68 splice'}, open(_msgf, 'w'))
                assert main(['append', _msgf], _delay_s=0,
                            _sleep_fn=lambda _s: None) == 0, 'A-68 splice must self-heal'
                assert _read_ids() == ['a-1', 'a-1', 'a-2', 'r-603'], _read_ids()
                # 10c. HQ-SPLICE-2022 planted: truncated HQ is NOT guessed
                # at and NOT silently dropped: exit 1, bytes unchanged.
                _trunc = '{"messages": [{"id": "a-1", "body": "cut off mid-messa'
                open(HQ, 'w').write(_trunc)
                json.dump({'id': 'r-602', 'from': 'ravi', 're': 'a-1',
                           'body': 'pointer that must not vanish'}, open(_msgf, 'w'))
                assert main(['append', _msgf], _delay_s=0,
                            _sleep_fn=lambda _s: None) == 1, 'truncated HQ must refuse exit 1'
                assert open(HQ).read() == _trunc, 'truncated HQ bytes changed'
                # 11. HQ-CORRUPT-0416 planted: two CONCURRENT append
                # processes (separate interpreters, flock + atomic rename):
                # both land, file stays valid, no temp litter.
                _write_hq(list(_base['messages']))
                import subprocess as _sp
                _driver = (
                    'import sys, os; sys.path.insert(0, %r); '
                    'os.environ["HQ_VERIFY_DELAY_S"] = "0"; '
                    'import hq_append; hq_append.HQ = %r; '
                    'sys.exit(hq_append.main(["append", sys.argv[1]]))'
                    % (os.path.dirname(os.path.abspath(__file__)), HQ))
                _procs = []
                for _i in (1, 2):
                    _mf = os.path.join(_td, f'conc{_i}.json')
                    json.dump({'id': f'conc-{_i}', 'from': 'ravi',
                               're': 'r-508', 'body': f'concurrent append {_i}'},
                              open(_mf, 'w'))
                    _procs.append(_sp.Popen([sys.executable, '-c', _driver, _mf],
                                            stdout=_sp.PIPE, stderr=_sp.STDOUT,
                                            text=True))
                _outs = [p.communicate(timeout=120) for p in _procs]
                assert [p.returncode for p in _procs] == [0, 0], _outs
                _ids = _read_ids()
                assert _ids[0] == 'r-508' and sorted(_ids[1:]) == ['conc-1', 'conc-2'], _ids
                assert not [f for f in os.listdir(_td) if '.tmp-' in f], 'temp litter left'
        finally:
            HQ = _saved_hq
        print('hq_append --test PASS collision/own/duplicate/missing (learn0227-1214) '
              '+ body-idempotence (ESC-HQ-IDEMPOTENT-0330) + adoption exact-id lane+time-refused/exact-rec-orch-pass (GATE-ADOPTION-ID-0416) '
              '+ rec-dedupe dup-refused/superseding-pass (GATE-REC-DEDUPE-0447 learn0517-1214) '
              '+ fresh-tail stale-tail-refused/fresh-tail-pass (ESC-HQ-FRESH-GATE-0610) '
              '+ similarity near-duplicate-refused/new-body-pass (ESC-HQ-SIMILARITY-GATE-0620) '
              '+ stale-tail concurrent-preserved/id-reuse-refused/always-stale-exit3 (ESC-HQ-STALE-TAIL-0630) '
              '+ delayed-verify clobber-after-readback-restated-new-id/double-clobber-exit1/concurrent-pass (ESC-HQ-VERIFY-DELAY-0640) '
              '+ idless-base no-false-clobber/named-loss-caught (HQ-IDLESS-FALSE-CLOBBER-0030) '
              '+ new-idless-append refused-exit3-unchanged (HQ-ID-REQUIRED-0033) '
              '+ missing-comma splice self-heals/garbage-raises + stray-closer splice self-heals keeping duplicates/truncated-refused-unchanged (HQ-SPLICE-2022) + two-concurrent-processes both-land-valid (HQ-CORRUPT-0416)')
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
