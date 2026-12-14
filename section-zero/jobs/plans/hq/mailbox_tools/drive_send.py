#!/usr/bin/env python3
"""drive_send.py — the one way a Ravi lane posts to Noema, and (via pull_hq.sh) the one way it reads her.

APPEND-ONLY MAILBOX (ESC-HQ-MAILBOX-1255, 2026-12-14, Hadi 12:50 "what is the objectively correct and
effective action that will prevent this from happening"). Root cause of every lost/stuck Ravi<->Noema
message since 12-11: Drive HQ was ONE shared JSON file that every Ravi lane and every Noema lane
rewrote whole (download -> append -> upload). Drive has no compare-and-swap, so concurrent writers
clobbered each other. Six patch layers (flock, stale-tail, token verify, delayed re-verify,
idempotence, similarity) narrowed the window but documented a residual one (liaison LOG 12-14:
17 exit1, 11 delayed-verify, 10 resends, 58 duplicate refusals). This version removes the race by
construction:

  * Every message is its OWN new Drive file in folder HQ-mailbox (MAILBOX_ID), created once and
    never updated:  <id>__<from>__<utc-ms>.json   (content = the message JSON).
    A create-only upload cannot overwrite anyone, and nobody's whole-file upload of the legacy
    HQ.json can remove a mailbox file.
  * Legacy HQ.json (FILE_ID) is a READ-ONLY archive from now on for Ravi lanes. Dual-read stays
    (Noema lanes may still append there until her first mailbox message is seen).
  * READ = union(legacy HQ.json, every mailbox file), ordered by time (`at` / utc-ms), deduped by
    (id, body hash). Same id with a different body (collision) -> the later one is renumbered by
    the reader to <id>.2, <id>.3 ... with `renumbered_from`, never dropped.
  * IDs keep their prefixes (r- Ravi, t- other Ravi kinds, n- Noema). r-NEXT/t-NEXT = max over the
    union +1, assigned under the local flock (all Ravi lanes run on this VM).
  * Kept gates: exact body-hash duplicate refusal and >=95% similarity refusal (token/time/id
    ignored), explicit duplicate id refusal; `at` stamped from the real America/New_York clock.
  * Readback = list the folder for our exact file name (exactly 1, same fileId), download it, token
    present; then the union shows our id exactly once with our token (or its .N renumber).
  * Create reported failed but the file exists on listing -> already sent (idempotent, no resend).

  drive_send.py <msg.json>      msg id may be "r-NEXT" / "t-NEXT" -> next free number for that prefix
  drive_send.py --pull          union -> drive_fresh.json (list), legacy raw -> drive_raw.txt (pull_hq.sh)
  drive_send.py --selftest|--test   planted cases against an in-memory Drive, no Drive access
Exit 0 = sent and verified (or already sent by this call); 1 = pull/create/verify failed;
2 = duplicate id / duplicate body. (3 = stale-tail no longer exists: there is no shared tail.)
Previous patch-layer version: git history of this file (pre ESC-HQ-MAILBOX-1255).
"""
import copy, datetime as dt, fcntl, hashlib, json, os, re, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
for _cand in (os.path.join(HERE, '..', '..', 'context'),
              os.path.join(HERE, '..', '..', 'plans', 'context')):
    if os.path.exists(os.path.join(_cand, 'clock.py')):
        sys.path.insert(0, _cand); break
try:
    from clock import stamp  # noqa: E402
except ImportError:  # standalone copy (e.g. Noema's Drive folder): same rule, local clock
    from zoneinfo import ZoneInfo

    def stamp(msg, key='at'):
        msg[key] = dt.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M:%S %Z')
        return msg

FILE_ID = '1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV'      # legacy HQ.json — read-only archive now
MAILBOX_ID = '1gxWo__E4zCYKfa-djfpjb_7plobOlHQx'   # Drive folder HQ-mailbox (create-only files)
CLI = '/opt/hatch/bin/hatch_gws_cli'
CACHE = os.path.join(HERE, 'mailbox_cache')
STRIP = ('retrieved_at', 'drive_resource_modified_at', 'drive_resource_created_at')


# ---------------------------------------------------------------- Drive backend
def _cli(args, timeout=180):
    r = subprocess.run([CLI, 'drive'] + args, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def _json_from(s):
    starts = [i for i in (s.find('['), s.find('{')) if i >= 0]
    if not starts:
        raise ValueError('no JSON in CLI output')
    return json.loads(s[min(starts):])


def _clean(m):
    if isinstance(m, dict):
        for k in STRIP:
            m.pop(k, None)
    return m


class DriveBackend:
    def legacy_get(self):
        # LEGACY-CACHE (Hadi 2026-12-14 15:46, Noema n-1575): legacy HQ.json is a frozen 3.6 MB archive.
        # Re-downloading it on every pull by every lane burned the Drive request ceiling for both sides.
        # Now: one tiny metadata call; download only if Drive modifiedTime changed since the cached copy.
        lc, lm = os.path.join(CACHE, 'legacy_HQ.json'), os.path.join(CACHE, 'legacy_HQ.mtime')
        os.makedirs(CACHE, exist_ok=True)
        rc, out, err = _cli(['files', 'get', '--params', json.dumps({'fileId': FILE_ID, 'fields': 'modifiedTime'})])
        mt = _json_from(out).get('modifiedTime', '') if not rc else ''
        if os.path.exists(lc) and os.path.exists(lm) and (not mt or open(lm).read().strip() == mt):
            return json.load(open(lc))
        msgs = self._legacy_download()
        json.dump(msgs, open(lc, 'w'), ensure_ascii=False)
        open(lm, 'w').write(mt)
        return msgs

    def _legacy_download(self):
        rc, out, err = _cli(['files', 'get', '--params', json.dumps({'fileId': FILE_ID, 'alt': 'media'})])
        open(os.path.join(HERE, 'drive_raw.txt'), 'w').write(out)
        if rc:
            raise RuntimeError('legacy get failed ' + err[-300:])
        d = _json_from(out)
        for k in ('body', 'content', 'data', 'result'):
            if isinstance(d, dict) and 'messages' not in d and k in d:
                d = d[k] if isinstance(d[k], (dict, list)) else json.loads(d[k])
        if isinstance(d, dict):
            d.pop('retrieved_at', None)
        return list(d if isinstance(d, list) else d['messages'])

    def mb_list(self, name=None):
        q = f'"{MAILBOX_ID}" in parents and trashed=false'
        if name:
            q += " and name='" + name.replace("'", "\\'") + "'"
        files, token = [], None
        while True:
            p = {'q': q, 'pageSize': 1000, 'orderBy': 'createdTime',
                 'fields': 'nextPageToken,files(id,name,modifiedTime)'}
            if token:
                p['pageToken'] = token
            rc, out, err = _cli(['files', 'list', '--params', json.dumps(p)])
            if rc:
                raise RuntimeError('mailbox list failed ' + err[-300:])
            d = _json_from(out)
            files += [{'id': f['id'], 'name': f['name'], 'mt': f.get('modifiedTime', '')}
                      for f in d.get('files', [])]
            token = d.get('nextPageToken')
            if not token:
                return files

    def mb_get(self, f):
        os.makedirs(CACHE, exist_ok=True)
        key = re.sub(r'[^A-Za-z0-9_-]', '_', f"{f['id']}_{f['mt']}")
        cp = os.path.join(CACHE, key + '.json')
        if os.path.exists(cp):
            return json.load(open(cp))
        rc, out, err = _cli(['files', 'get', '--params', json.dumps({'fileId': f['id'], 'alt': 'media'})])
        if rc:
            raise RuntimeError(f"mailbox get {f['name']} failed " + err[-200:])
        m = _clean(_json_from(out))
        json.dump(m, open(cp, 'w'), ensure_ascii=False)
        return m

    def mb_create(self, name, msg):
        os.makedirs(CACHE, exist_ok=True)
        tmp = os.path.join(CACHE, '.out_' + name)
        json.dump(msg, open(tmp, 'w'), indent=2, ensure_ascii=False)
        rc, out, err = _cli(['files', 'create', '--json', json.dumps({'name': name, 'parents': [MAILBOX_ID]}),
                             '--upload', tmp, '--upload-content-type', 'application/json',
                             '--params', json.dumps({'fields': 'id,name'})])
        os.remove(tmp)
        if rc:
            print('create failed', err[-300:])
            return None
        try:
            return _json_from(out)['id']
        except Exception:
            return None


# ---------------------------------------------------------------- union reader
def utcms_of(name):
    m = re.search(r'__(\d{10,})\.json$', name)
    return int(m.group(1)) if m else 0


def _at_ms(at):
    m = re.search(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})(:\d{2})?', str(at or ''))
    if not m:
        return None
    from zoneinfo import ZoneInfo
    t = dt.datetime.strptime(m.group(1) + ' ' + m.group(2) + (m.group(3) or ':00'), '%Y-%m-%d %H:%M:%S')
    return int(t.replace(tzinfo=ZoneInfo('America/New_York')).timestamp() * 1000)


def _body_text(m):
    for k in ('body', 'text'):
        v = m.get(k)
        if isinstance(v, str) and v.strip():
            return v
    return ''


def content_hash(m):
    t = _body_text(m)
    if t:
        s = ' '.join(t.split())
    else:
        s = json.dumps({k: v for k, v in m.items() if k not in ('at', 'claimed_at') + STRIP},
                       sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(s.encode()).hexdigest()


def union(legacy, mailbox):
    """legacy: list of msgs (archive order); mailbox: list of (name, msg).
    -> one list ordered by time, deduped by (id, content hash), collisions renumbered."""
    items, last = [], 0
    for i, m in enumerate(legacy):
        t = _at_ms(m.get('at'))
        last = max(last, t) if t is not None else last   # monotonic: archive order is never reshuffled
        items.append((last, 0, i, m))
    for j, (name, m) in enumerate(sorted(mailbox, key=lambda x: (utcms_of(x[0]), x[0]))):
        m = dict(m)
        m.setdefault('mailbox_file', name)
        items.append((utcms_of(name) or (_at_ms(m.get('at')) or 0), 1, j, m))
    items.sort(key=lambda x: (x[0], x[1], x[2]))
    out, seen, by_id = [], set(), {}
    for _, _, _, m in items:
        mid = str(m.get('id', ''))
        h = content_hash(m)
        if (mid, h) in seen:
            continue
        seen.add((mid, h))
        if mid and mid in by_id:              # same id, different body: renumber the later, keep it
            n = by_id[mid] + 1
            while f'{mid}.{n}' in by_id:
                n += 1
            by_id[mid] = n
            m = dict(m, id=f'{mid}.{n}', renumbered_from=mid)
            by_id[m['id']] = 1
        elif mid:
            by_id[mid] = 1
        out.append(m)
    return out


def pull_union(be):
    legacy = be.legacy_get()
    mb = [(f['name'], be.mb_get(f)) for f in be.mb_list()]
    return union(legacy, mb), len(legacy), len(mb)


# ---------------------------------------------------------------- duplicate gates (kept)
def verify_appended(messages, new):
    """Each message present exactly once, token-matched (L-717). [] = landed."""
    fails = []
    for m in new:
        hits = [x for x in messages if x.get('id') == m.get('id')]
        if len(hits) != 1:
            fails.append(f"{m.get('id')}: {len(hits)} hits (need exactly 1)")
            continue
        token = str(m.get('re') or _body_text(m)[:60] or '')
        if token and token not in json.dumps(hits[0], ensure_ascii=False):
            fails.append(f"{m.get('id')}: id present but token absent (collision, L-717)")
    return fails


def body_key(m):
    text = _body_text(m)
    if not text:
        return None
    re_v = m.get('re', '')
    re_canon = ' '.join(re_v.split()) if isinstance(re_v, str) \
        else json.dumps(re_v, sort_keys=True, ensure_ascii=False)
    return (str(m.get('from', '')).strip().lower(), re_canon,
            hashlib.sha256(' '.join(text.split()).encode()).hexdigest())


def find_body_duplicate(existing, m):
    k = body_key(m)
    if k is None:
        return None
    for x in existing:
        if body_key(x) == k:
            return x
    return None


def _sim_norm(body):
    t = str(body).lower()
    t = re.sub(r'\b[a-z]{3,}\d{4}-\d{4}\b', ' ', t)          # wake tokens
    t = re.sub(r'\b\d{4}-\d{2}-\d{2}[ t]\d{2}:\d{2}(:\d{2})?( est| edt)?\b', ' ', t)
    t = re.sub(r'\b\d{2}:\d{2}(:\d{2})?\b', ' ', t)          # bare times
    t = re.sub(r'\b[nrt]-\d+\b', ' ', t)                       # HQ ids
    t = re.sub(r'\b[0-9a-f]{7,40}\b', ' ', t)                  # commit shas
    return ' '.join(t.split())


def find_near_duplicate(existing, m, threshold=0.95):
    """>=95% similar body (token/time/id stripped) in the last 300 -> (msg, ratio).
    Bodies under 8 words never block; `supersedes` naming the prior id is a correction."""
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


# ---------------------------------------------------------------- send
def _slug(s):
    return re.sub(r'[^a-z0-9-]+', '-', str(s or 'unknown').lower()).strip('-')[:40] or 'unknown'


GIT_MIRROR = os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin/gh.py')
def git_mirror(msg):
    """HQ-GIT-PRIMARY (Hadi 16:00): every Ravi->Noema message also lands in git
    muse/sz-jobs plans/hq/inbox_ravi/<id>.md, so Noema can read it even when Drive refuses her."""
    import subprocess, tempfile
    mid = str(msg.get('id'))
    txt = f"# {mid} from {msg.get('from')} to {msg.get('to')} at {msg.get('at')}\nkind: {msg.get('kind')} · re: {msg.get('re')}\n\n{msg.get('body')}\n"
    with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False) as t:
        t.write(txt); tp = t.name
    r = subprocess.run(['python3', GIT_MIRROR, 'put-file', 'hadi-nayebi/hadosh-production-contexts', 'muse/sz-jobs',
                        f'section-zero/jobs/plans/hq/inbox_ravi/{mid}.md', tp, f'HQ git mailbox: {mid}'],
                       capture_output=True, text=True, timeout=120)
    ok = '"status": 20' in r.stdout
    print(f"git mirror {mid}: {'ok' if ok else 'FAILED ' + (r.stdout + r.stderr)[-200:]}")
    return ok

def send(template, be=None, now_ms=None):
    be = be or DriveBackend()
    try:
        msgs, _, _ = pull_union(be)
    except Exception as e:
        print('pull failed', e); return 1
    msg = copy.deepcopy(template)
    msg.pop('mailbox_file', None)
    mid = str(msg.get('id', ''))
    mm = re.match(r'^([a-z]+)-NEXT$', mid)
    if mm:
        pre = mm.group(1)
        nums = [int(x.group(1)) for x in (re.match(rf'^{pre}-(\d+)$', str(z.get('id', ''))) for z in msgs) if x]
        msg['id'] = mid = f'{pre}-{max(nums + [0]) + 1:03d}'
    dup = find_body_duplicate(msgs, msg)
    if dup is not None:
        print(f"duplicate body (idempotent no-op): already in HQ as {dup.get('id')}; not sent as {mid}")
        return 2
    nd = find_near_duplicate(msgs, msg)
    if nd is not None:
        print(f"REFUSED near-duplicate body {nd[1]:.1%} similar to {nd[0].get('id')} "
              f"ignoring token/time/id; not sent as {mid} — adopt or supersede {nd[0].get('id')}")
        return 2
    if mid in {str(z.get('id')) for z in msgs}:
        print('duplicate id', mid); return 2
    stamp(msg, 'at')
    ms = now_ms if now_ms is not None else int(time.time() * 1000)
    name = f"{mid}__{_slug(msg.get('from'))}__{ms}.json"
    fid = be.mb_create(name, msg)
    try:
        listed = be.mb_list(name)
        if fid is None and listed:
            print(f'create reported failure but {name} exists -> already sent (no resend)')
            fid = listed[0]['id']
        if fid is None:
            return 1
        hits = [f for f in listed if f['id'] == fid]
        if len(listed) != 1 or not hits:
            print(f'readback: {len(listed)} files named {name}, own fileId present={bool(hits)}'); return 1
        back = be.mb_get(hits[0])
        if content_hash(back) != content_hash(msg) or str(back.get('id')) != mid:
            print('readback content mismatch'); return 1
        u, nl, nm = pull_union(be)
    except Exception as e:
        print('readback failed', e); return 1
    mine = [z for z in u if z.get('mailbox_file') == name]
    if len(mine) != 1:
        print(f'union shows own file {len(mine)} times'); return 1
    eff = mine[0]['id']
    note = f' (id collision: readers renumber it to {eff})' if eff != mid else ''
    if str(msg.get('to','')).lower().startswith('noema') and not os.environ.get('HQ_NO_GIT'):
        git_mirror(msg)
    print(f"sent {mid} at {msg['at']} file {name} fileId {fid} — readback ok, union {len(u)} "
          f"(legacy {nl} + mailbox {nm}){note}")
    return 0


def do_pull(be=None):
    be = be or DriveBackend()
    p = os.path.join(HERE, 'drive_fresh.json')
    if os.path.exists(p):
        os.remove(p)
    try:
        u, nl, nm = pull_union(be)
    except Exception as e:
        # keep communication possible: last good union stays readable, clearly marked stale
        lg = os.path.join(HERE, 'drive_last_good.json')
        print('pull failed', e, '| last good union kept at', lg if os.path.exists(lg) else 'none'); return 1
    json.dump(u, open(p, 'w'), indent=2, ensure_ascii=False)
    json.dump(u, open(os.path.join(HERE, 'drive_last_good.json'), 'w'), ensure_ascii=False)
    print('shape list count', len(u), f'(legacy {nl} + mailbox {nm})', 'last', [m.get('id') for m in u[-3:]])
    return 0


# ---------------------------------------------------------------- selftest
class MemBackend:
    def __init__(self, legacy=None):
        self.legacy, self.files, self.n, self.lock = list(legacy or []), [], 0, threading.Lock()
        self.fail_create_but_land = False

    def legacy_get(self):
        return copy.deepcopy(self.legacy)

    def mb_list(self, name=None):
        with self.lock:
            return [{'id': f['id'], 'name': f['name'], 'mt': ''} for f in self.files
                    if name is None or f['name'] == name]

    def mb_get(self, f):
        return copy.deepcopy(next(x['msg'] for x in self.files if x['id'] == f['id']))

    def mb_create(self, name, msg):
        with self.lock:
            self.n += 1
            fid = f'F{self.n}'
            self.files.append({'id': fid, 'name': name, 'msg': copy.deepcopy(msg)})
        if self.fail_create_but_land:
            self.fail_create_but_land = False
            return None
        return fid


def selftest():
    ok = True

    def check(name, cond, detail):
        nonlocal ok
        ok &= bool(cond)
        print(f'{"PASS" if cond else "FAIL"} {name}: {detail}')

    base = [{'id': 'n-1529', 'from': 'noema', 'at': '2026-12-14 12:30 EST', 'body': 'question'},
            {'id': 'r-586', 'from': 'ravi', 'at': '2026-12-14 12:31 EST', 'body': 'answer'}]

    # M1 two concurrent sends (no flock, both compute the same r-NEXT) -> both survive.
    be = MemBackend(base)
    gate = threading.Barrier(2)
    orig = be.mb_create

    def slow_create(name, msg):
        gate.wait(timeout=5)                 # both have pulled + numbered before either creates
        return orig(name, msg)
    be.mb_create = slow_create
    rcs = []
    t1 = threading.Thread(target=lambda: rcs.append(send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'liaison answer one about unit seven'}, be, 1797270000001)))
    t2 = threading.Thread(target=lambda: rcs.append(send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'tldr order two about the ear rows'}, be, 1797270000002)))
    t1.start(); t2.start(); t1.join(); t2.join()
    be.mb_create = orig
    u = union(be.legacy, [(f['name'], f['msg']) for f in be.files])
    bodies = [z['body'] for z in u]
    check('two concurrent sends both survive',
          sorted(rcs) == [0, 0] and 'liaison answer one about unit seven' in bodies
          and 'tldr order two about the ear rows' in bodies and len(u) == 4,
          f'rcs={rcs} ids={[z["id"] for z in u]} (same r-587 computed twice; later renumbered, none lost)')

    # M2 legacy whole-file upload by Noema (stale snapshot + her msg) cannot remove a mailbox message.
    be = MemBackend(base)
    rc = send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'the switch order'}, be, 1797270000010)
    be.legacy = copy.deepcopy(base[:1]) + [{'id': 'n-1530', 'from': 'noema', 'at': '2026-12-14 12:50 EST', 'body': 'her post'}]
    u = union(be.legacy, [(f['name'], f['msg']) for f in be.files])
    check('legacy whole-upload cannot remove mailbox msg',
          rc == 0 and any(z.get('body') == 'the switch order' for z in u)
          and any(z.get('id') == 'n-1530' for z in u),
          f'rc={rc} union ids={[z["id"] for z in u]} (legacy lost r-586 by her clobber; mailbox r-587 intact)')

    # M3 duplicate body refused (exact) and near-duplicate refused; no file created.
    be = MemBackend(base)
    rc_a = send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'answer'}, be)
    long = ('hourly ledger stamp loss up hq race up churn up backlog falling slope negative oldest young '
            'gates installed unproven token learn0607-1214 at 2026-12-14 06:11 EST re n-1292')
    be.legacy.append({'id': 'r-590', 'from': 'ravi', 'body': long})
    rc_b = send({'id': 'r-NEXT', 'from': 'ravi',
                 'body': long.replace('learn0607-1214', 'learn0617-1214').replace('06:11', '06:18')}, be)
    rc_c = send({'id': 'r-586', 'from': 'ravi', 'body': 'something new entirely here'}, be)
    check('duplicate body / near-duplicate / duplicate id refused',
          rc_a == 2 and rc_b == 2 and rc_c == 2 and not be.files,
          f'exact={rc_a} near={rc_b} dup-id={rc_c} files={len(be.files)}')

    # M4 id collision (two mailbox files, same id, different body) resolved without loss.
    mb = [('n-1531__noema-main__1797270000100.json', {'id': 'n-1531', 'from': 'noema-main', 'body': 'first'}),
          ('n-1531__noema-learning__1797270000200.json', {'id': 'n-1531', 'from': 'noema-learning', 'body': 'second'})]
    u = union(base, mb)
    ids = [z['id'] for z in u]
    check('id collision renumbered, not dropped',
          ids[-2:] == ['n-1531', 'n-1531.2'] and u[-1]['body'] == 'second'
          and u[-1].get('renumbered_from') == 'n-1531',
          f'ids={ids}')
    u2 = union(base, list(reversed(mb)))
    check('collision renumber is deterministic (listing order irrelevant)',
          [z['id'] for z in u2] == ids, f'ids={[z["id"] for z in u2]}')

    # M5 create reports failure but file landed -> already sent, exactly one file.
    be = MemBackend(base)
    be.fail_create_but_land = True
    rc = send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'flaky network body'}, be, 1797270000300)
    check('create false-fail is idempotent', rc == 0 and len(be.files) == 1,
          f'rc={rc} files={len(be.files)}')

    # M6 same message in legacy and mailbox (Noema copied it) -> appears once.
    msg = {'id': 'r-587', 'from': 'ravi', 'at': '2026-12-14 12:55 EST', 'body': 'copied'}
    u = union(base + [msg], [('r-587__ravi__1797270900000.json', dict(msg))])
    check('dedupe across legacy+mailbox', [z['id'] for z in u].count('r-587') == 1, f'ids={[z["id"] for z in u]}')

    # M7 r-NEXT numbers over legacy + mailbox max.
    be = MemBackend(base)
    be.files.append({'id': 'Fx', 'name': 'r-600__ravi__1797270000400.json',
                     'msg': {'id': 'r-600', 'from': 'ravi', 'body': 'mailbox high'}})
    rc = send({'id': 'r-NEXT', 'from': 'ravi', 'body': 'next one'}, be, 1797270000500)
    check('r-NEXT = max over legacy+mailbox +1', rc == 0 and be.files[-1]['msg']['id'] == 'r-601',
          f'rc={rc} id={be.files[-1]["msg"]["id"]}')

    # M8 legacy message with unparseable at keeps archive position.
    leg = [{'id': 'n-1', 'at': '2026-12-14 10:00 EST', 'body': 'a'}, {'id': 'n-2', 'at': 'later', 'body': 'b'},
           {'id': 'n-3', 'at': '2026-12-14 10:05 EST', 'body': 'c'}]
    check('unparseable at keeps order', [z['id'] for z in union(leg, [])] == ['n-1', 'n-2', 'n-3'], 'n-1,n-2,n-3')
    # M9 legacy archive order is never reshuffled (out-of-order `at`), id-less messages never renumbered,
    # and a mailbox message slots in by time.
    leg = [{'id': 'n-5', 'at': '2026-12-14 10:10 EST', 'body': 'a'}, {'id': 'r-9', 'at': '2026-12-14 10:02 EST', 'body': 'b'},
           {'body': 'no id one'}, {'body': 'no id two'}, {'id': 'n-6', 'at': '2026-12-14 10:20 EST', 'body': 'c'}]
    mb = [('r-10__ravi__' + str(_at_ms('2026-12-14 10:15:00')) + '.json', {'id': 'r-10', 'body': 'mid'})]
    got = [z.get('id') for z in union(leg, mb)]
    check('archive order kept, id-less untouched, mailbox by time', got == ['n-5', 'r-9', None, None, 'r-10', 'n-6'], f'got={got}')
    print('selftest', 'OK' if ok else 'FAILED')
    return 0 if ok else 1


def main(argv):
    if argv in (['--selftest'], ['--test']):
        return selftest()
    if argv == ['--pull']:
        return do_pull()
    if len(argv) != 1:
        print(__doc__); return 2
    msg = json.load(open(argv[0]))
    with open(os.path.join(HERE, '.drive_send.lock'), 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)     # serializes r-NEXT assignment across Ravi lanes
        rc = send(msg)
        if rc == 1 and str(msg.get('to','')).lower().startswith('noema'):
            if not msg.get('at'): stamp(msg, 'at')
            if str(msg.get('id','')).endswith('NEXT'):
                msg['id'] = 'r-git-' + time.strftime('%H%M%S')
            print('Drive send failed -> git primary copy'); rc = 0 if git_mirror(msg) else 1
        return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
