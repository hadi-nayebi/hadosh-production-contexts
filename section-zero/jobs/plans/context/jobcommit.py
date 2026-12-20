#!/usr/bin/env python3
"""One commit per job step on muse/sz-jobs, under the JOB id (Hadi 15:40-15:44: git is the workplace).

GITQ-1837 (Hadi 18:36, GitHub quota ran out 18:33): this script NO LONGER CALLS GITHUB. It runs the
local helper rewrites and ENQUEUES the step in context/gitq/QUEUE.jsonl; the single serialized
pusher (context/pusher.py, ~60 s cycles, budget-capped) makes the real commit under this job id.
Exit 0 = queued, 1 = failed, 3 = claim lost (another owner holds the local claim lock), 4 = duplicate id,
29 = binary/non-UTF8 --files refused (pusher would silently skip it; row 46020),
30 = status-done flip under another lane's live review claim (row 46194), 31 = duplicate front-matter keys (row 48079),
33 = --files path missing locally AND on muse/sz-jobs (refused by name, never silently dropped;
a path missing locally but present on the branch queues as a deletion),
34 = batch_gate mirror refusal (alloc pairing / duplicate id / rules 15-21, 29),
35 = lane TLDR claims submitted without the instance file in --files (seal would not land, Context 0508),
37 = deletion of a live instance (fresh lifecycle CLAIMED/RUNNING/SUBMITTED/IN_REVIEW; W1DEL-1557a),
38 = job_types/_reviews/*.md filename the review census grammar cannot parse (resp-v10, 2026-12-17),
--test runs planted tests.
Old direct-to-GitHub version: jobcommit_direct.DISABLED.py (do not use).


  jobcommit.py <JOB-ID> "<what changed>" [--files plans/context/B036.md ...] [--author ravi|noema] [--job-only] [--dry-run]
  --job-only (row 2324): commit ONLY the job file; no beat sweep, no beat normalize.
  Default ON for a create commit (status pending, attempts 0, no --files); --with-beats opts out.
  --dry-run: print the exact file set and enqueue nothing.

Commits, in ONE commit, straight to the shared branch (GitHub git-data API, non-force):
  * the job file  plans/jobs/ctx/<row>.md  whose front matter `id:` == JOB-ID
  * the beat file(s) named in the job's `beat:` field (B036 / B036-B039) when changed,
    ONLY when no --files is passed; with --files, exactly those files (L-130)
  * any --files you pass (paths relative to plans/ or absolute under it);
    a --files path deleted locally but still on muse/sz-jobs queues as a
    deletion (pusher sends a Trees API sha:null entry); a path that exists
    neither locally nor on the branch is refused by name (exit 33)
Message:  <JOB-ID> <stage>/<status>: <what> (+A -D lines <files>)
          trailer lines `beat-bytes: B036.md 12034->12890` (read by jobgrowth.py)
Call it at CLAIM, after EVERY write, and at END. Noema sees each step at once.

Concurrency: if the branch moved, re-base on the new head. A job file that someone else
claimed in between is NOT overwritten (first commit wins): their copy is written locally and
the step is reported LOST. A beat file changed remotely is 3-way merged (union of both sides'
added lines), so nobody's sourced lines are lost. Never touches any other branch.
Before committing it runs the jobviews body-note and beat_fm front-matter rewrites for this job's
files, so helper rewrites land in the job's own commit (no local-only drift).
Exit 0 = committed (prints sha), 2 = nothing changed, 3 = lost to first-commit-wins, 1 = failed,
4 = refused: two or more job files share this id.
"""
import sys, os, re, glob, json, base64, hashlib, difflib, subprocess, tempfile, datetime
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import gitq
from zoneinfo import ZoneInfo

R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-jobs'
def plans_root(env=None, here=None):
    """Plans root = $SZ_PLANS_ROOT, else the tree this file lives in
    (plans/context/jobcommit.py -> plans/). The old hardcoded polish path
    exists only on Ravi's VM and goes stale on Noema's: lane claim commits
    for instances minted after the local polish copy refused exit 33
    'exists neither locally nor on muse/sz-jobs' four wakes running
    (ASSET-PLAN-U3-noema-R13, Forward 1515/1527/1536/1545) while the
    instance sat CLAIMABLE at fresh head. Relative derivation is identical
    on Ravi's VM (script inside polish/plans) and correct in a lane sync."""
    env = os.environ if env is None else env
    root = env.get('SZ_PLANS_ROOT', '').strip()
    if root:
        return os.path.join(os.path.expanduser(root), '')
    here = here or os.path.dirname(os.path.realpath(__file__))
    return os.path.join(os.path.dirname(here), '')

L = plans_root()
PRE = 'section-zero/jobs/plans/'
LOG = L + 'context/jobcommit.log'


def blob_sha(data): return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()

def fmval(t, k):
    m = re.search(rf'^{k}: ?"?([^"\n]*)', t, re.M); return m.group(1).strip() if m else ''

def find_jobs(job_id):
    hits = [p for p in sorted(glob.glob(L + 'jobs/ctx/*.md')) if fmval(open(p).read(3000), 'id') == job_id]
    if not hits:
        p = L + 'jobs/ctx/' + job_id + '.md'
        if os.path.exists(p): hits = [p]
    return hits

def find_job(job_id):
    h = find_jobs(job_id); return h[0] if h else None

def normalize(job_path, beat_paths):
    """Run the helper rewrites (jobviews body note, beat_fm front matter) for THIS job's files
    before committing, so they land in the job's own commit instead of drifting locally."""
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    try:
        import jobviews
        t = open(job_path).read(); m = re.match(r'^(---\n.*?\n---\n?)(.*)$', t, re.S)
        if m:
            fm, body = jobviews.parse(job_path); line = jobviews.state_text(fm, body)
            lines = body.splitlines(); i = next((k for k, l in enumerate(lines) if l.strip()), None)
            if i is None: new = m.group(1) + f'\n{line}\n'
            elif lines[i].strip() == line: new = t
            else:
                if re.match(r'^(done|done-partial|done-skip|duplicate-done|RUNNING|claimed|pending|deferred|skip-\S+)\b', lines[i].strip()):
                    lines[i] = line
                else:
                    lines = [line, ''] + lines
                new = m.group(1) + '\n' + '\n'.join(lines).lstrip('\n') + '\n'
            if new != t: open(job_path, 'w').write(new)
    except Exception as e:
        print(f'jobcommit: jobviews normalize skipped ({e})')
    try:
        import beat_fm
        from zoneinfo import ZoneInfo as _Z
        for bp in beat_paths:
            if '-ALT-' in bp or not re.match(r'B\d', os.path.basename(bp)): continue
            v, t, b = beat_fm.compute(bp)
            m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
            cur = {}
            if m:
                for l in m.group(1).splitlines():
                    k, _, x = l.partition(':'); cur[k.strip()] = x.strip().strip('"')
            if all(str(cur.get(k)) == str(x) for k, x in v.items()): continue  # only refresh on a real change
            now = datetime.datetime.now(_Z('America/New_York')).strftime('%Y-%m-%d %H:%M')
            fm = '---\n' + '\n'.join(f'{k}: {x}' for k, x in v.items()) + f'\nupdated: "{now}"\n---\n'
            tmp = bp + '.fmtmp'; open(tmp, 'w').write(fm + b); os.replace(tmp, bp)
    except Exception as e:
        print(f'jobcommit: beat_fm normalize skipped ({e})')

NO_BEATS = ('DISPATCH', 'SWEEP', 'HUB-', 'MERGE-', 'CONVERGE', 'ACT-', 'GITQ', 'TRIAGE', 'SYNC')

def beat_files(beat, job_id=''):
    """Beat files named by the job's beat field. Ranges include letter-suffix beats
    (B081-B082c -> B081, B081a.., B082, B082a, B082b, B082c). Cleanup/admin jobs never sweep beats."""
    if job_id.upper().startswith(NO_BEATS): return []
    m = re.findall(r'B(\d{3})([a-z]?)', beat or '')
    names = []
    if len(m) == 2 and '-' in beat:
        lo, hi = (int(m[0][0]), m[0][1]), (int(m[1][0]), m[1][1] or '~')
        for p in glob.glob(L + 'context/B[0-9][0-9][0-9]*.md'):
            mm = re.match(r'B(\d{3})([a-z]?)\.md$', os.path.basename(p))
            if mm and lo <= (int(mm.group(1)), mm.group(2)) <= hi: names.append(p)
    else:
        names = [L + 'context/B%s%s.md' % x for x in m]
    return sorted(p for p in set(names) if os.path.exists(p))

def claim_ok(jp, owner):
    """First LOCAL claim wins: a lock file next to the job file records the claiming owner."""
    t = open(jp).read()
    if fmval(t, 'status') not in ('claimed', 'running'): return True
    lk = jp + '.claim'
    try:
        fd = os.open(lk, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, owner.encode()); os.close(fd); return True
    except FileExistsError:
        return open(lk).read().strip() == owner


def dup_fm_keys(text):
    """DUP-FM GATE (GATE-DUP-FM-STRATEGY-0947 row 48079): duplicate top-level
    front-matter keys (rows 3303/3304/3119/3213/3262 each 2x updated, fresh +
    stale) made last-wins parsers report oldest14.2h and manufacture SURGE.
    Refuse the commit; dedupe to one key (freshest updated) first."""
    m = re.match(r'---\n(.*?)\n---', text, re.S)
    if not m: return []
    seen, dups = set(), []
    for k in re.findall(r'^([A-Za-z_]+):', m.group(1), re.M):
        if k in seen and k not in dups: dups.append(k)
        seen.add(k)
    return dups

def fm_yaml_error(text):
    """FM-YAML GATE (A-405/A-407/A-418/A-428): instance front matter that a
    YAML parser refuses ("mapping values are not allowed here", unquoted
    colon in a critique note) landed three times on 2026-12-17 (repaired
    STAR-1405a 20 files, STAR-1442y 10 files, deleted W1DEL-1557a 6 files);
    each time lane_wake could not read the rounds and the review-deadline
    sweep refused. Refuse at enqueue instead. Line-anchored fences
    (queueR388: check strings may hold a bare ---). Returns '' when the
    front matter parses to a mapping (or yaml is unavailable), else the
    first line of the parser error."""
    if not text or not text.startswith('---'):
        return 'no front matter'
    parts = re.split(r'(?m)^---\s*$', text, maxsplit=2)
    if len(parts) < 3:
        return 'front matter not closed by a --- line'
    try:
        import yaml
    except ImportError:
        return ''
    try:
        d = yaml.safe_load(parts[1])
    except Exception as e:
        return str(e).splitlines()[0][:160]
    if not isinstance(d, dict):
        return f'front matter is {type(d).__name__}, not a mapping'
    # A-606: an unquoted history entry with one ': ' parses as a dict
    # inside the list instead of refusing -- history is list[str] in
    # every engine writer, so a non-string entry is the same split
    # defect and routes to fm_yaml_repair, never through the gate.
    hist = d.get('history')
    if hist is not None and not (isinstance(hist, list)
                                  and all(isinstance(x, str) for x in hist)):
        return 'history is not a list of strings (history-split, A-606)'
    return ''

def test_fm_yaml_gate():
    good = "---\ninstance_id: X-ravi-R1\nlifecycle: CLAIMABLE\ncheck: 'a --- b: c'\ncritique:\n- 'pass 1 ravi: clean'\n---\nbody\n"
    bad = "---\ninstance_id: X-ravi-R1\nlifecycle: CLAIMABLE\ncritique:\n- pass 1 ravi: flagged C13: shared target\n---\nbody\n"
    bad2 = "---\ninstance_id: X-ravi-R1\nnote: held_on: OPS-X-R2 DONE\n---\n"
    ok = (fm_yaml_error(good) == '' and fm_yaml_error(bad) != '' and fm_yaml_error(bad2) != ''
          and fm_yaml_error('no fm\n') != '' and fm_yaml_error('---\na: 1\n') != '')
    print('FM-YAML-GATE-TEST', 'PASS' if ok else 'FAIL', repr(fm_yaml_error(bad))[:80])
    return ok

_HIST_TS = r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:\+00:00|Z)?'

def fm_yaml_repair(text):
    """FM-YAML REPAIR ROUTE (A-606 history-split, 2026-12-18): the one
    sanctioned repair for instance front matter fm_yaml_error refuses
    because the history list was split by a union merge / textual append:
    scalar keys (style_sha/kill_at/seal_output/...) landed inside the
    history list with further '- <ts> ...' entries after them
    (PDF-LEGIBILITY-U4-noema-CAL9), a quoted entry was split around
    later entries and a wrapped entry mangled to '- ? <ts> ...' +
    '  : ...' (PDF-LEGIBILITY-U5-noema-CAL9), or an unquoted entry
    carries ': ' (kill-scan 'cause: ...' entries, 8 more records).
    batch_gate.py is the Noema-route gate (mirror_check docstring);
    this is the Ravi-route equivalent beside fm_yaml_error, and the
    enqueue gate still REFUSES corrupt fm -- repair is this explicit
    route, never a silent rewrite at enqueue and never a hand edit.
    Returns (repaired_text, report) or (None, refusal_reason).
    Conservative: history must be the last block, every line after it a
    timestamped history item, an indented continuation, or a top-level
    scalar key; anything else (nested block, non-timestamp item,
    duplicate scalar) refuses untouched. Verification before return:
    repaired fm parses, history timestamps multiset preserved, scalar
    lines preserved verbatim, pre-history fm and body byte-identical."""
    if not fm_yaml_error(text):
        return None, 'front matter already parses; no repair'
    parts = re.split(r'(?m)^---\s*$', text, maxsplit=2)
    if len(parts) < 3:
        return None, 'front matter not closed by a --- line; unrepairable here'
    fm_lines = parts[1].splitlines()
    hist_at = [i for i, l in enumerate(fm_lines) if l == 'history:']
    if len(hist_at) != 1:
        return None, f'want exactly one top-level history: block, found {len(hist_at)}; unrepairable here'
    h = hist_at[0]
    pre_keys = set(re.findall(r'(?m)^([A-Za-z_][A-Za-z0-9_]*):', '\n'.join(fm_lines[:h])))
    entries, scalars, seen_scalar = [], [], set()
    item_rx = re.compile(r"^- (?:\? )?('?)(" + _HIST_TS + r")\b(.*)$")
    for line in fm_lines[h + 1:]:
        if not line.strip():
            continue
        m = item_rx.match(line)
        if m:
            entries.append({'ts': m.group(2), 'text': m.group(2) + m.group(3),
                            'open_quote': bool(m.group(1)) and not m.group(3).rstrip().endswith("'")})
            continue
        if line.startswith((' ', '\t')):
            frag = line.strip()
            # A fragment closing an earlier split-quoted entry (U5
            # "  claim'") belongs to that entry, not the balanced one
            # it landed after; other continuations belong to the last.
            target = None
            if entries and not entries[-1]['open_quote']:
                target = next((e for e in entries if e['open_quote']), None)
            target = target or (entries[-1] if entries else None)
            if target is None:
                return None, f'continuation with no history entry: {line!r}; unrepairable here'
            if frag.startswith(': '):  # wrapped 'change' + ': different' (U5)
                target['text'] = target['text'].rstrip() + frag
            else:
                target['text'] = target['text'].rstrip() + ' ' + frag
            if frag.endswith("'"):
                target['open_quote'] = False
            continue
        km = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):[ \t]+\S.*$', line)
        if km:
            if km.group(1) in pre_keys or km.group(1) in seen_scalar:
                return None, f'duplicate scalar {km.group(1)} after history; unrepairable here'
            seen_scalar.add(km.group(1)); scalars.append(line); continue
        return None, f'unrecognised line after history: {line!r}; unrepairable here'
    if not entries:
        return None, 'no timestamped history entries after history:; unrepairable here'
    cleaned = []
    for e in entries:
        t = re.sub(r'\s+', ' ', e['text']).strip()
        if t.endswith("'") and not t.endswith("''"):
            t = t[:-1].rstrip()
        cleaned.append((e['ts'], t))
    deduped = list(dict.fromkeys(cleaned))  # union-merge twins, keep first
    deduped.sort(key=lambda x: x[0])  # stable: merged log back in time order
    new_fm = fm_lines[:h] + ['history:'] + \
        ["- '" + t.replace("'", "''") + "'" for _, t in deduped] + scalars
    repaired = '---\n' + '\n'.join(new_fm) + '\n---' + parts[2]
    if fm_yaml_error(repaired):
        return None, f'repair candidate still does not parse ({fm_yaml_error(repaired)}); refused untouched'
    import yaml
    hist = yaml.safe_load(re.split(r'(?m)^---\s*$', repaired, maxsplit=2)[1]).get('history')
    if hist != [t for _, t in deduped]:
        return None, 'repair candidate history does not round-trip; refused untouched'
    if sorted(ts for ts, _ in cleaned) != sorted(ts for ts, _ in deduped) and \
            len(cleaned) - len(deduped) != len(cleaned) - len(set(cleaned)):
        return None, 'repair candidate lost a history timestamp; refused untouched'
    return repaired, (f'history-split repair: {len(cleaned)} entries '
                      f'({len(cleaned) - len(deduped)} union twin(s) dropped), '
                      f'{len(scalars)} scalar line(s) preserved verbatim '
                      f'({", ".join(sorted(seen_scalar)) or "none"}), fm parses')

def test_fm_yaml_repair():
    # Planted A-606 shapes: (1) scalar inside history + orphan entries
    # after it (LEGIBILITY-U4 shape), (2) split-quoted entry + '- ?'
    # wrapped entry (LEGIBILITY-U5 shape), (3) unquoted ': ' entry
    # (kill-scan shape), (4) nested block after history refuses,
    # (5) already-clean fm is a no-op refusal, never rewritten.
    head = "---\ninstance_id: X-noema-R1\nlifecycle: SUBMITTED\nside: noema\n"
    tail = "---\nbody\n"
    u4 = head + ("history:\n"
        "- 2026-12-17T18:06:55+00:00 PLANNED->PENDING minted\n"
        "style_sha: f0105a9228c2ead5d3ad8077128488ebadd8a2f48ae45bcf4d43af4e183481c9\n"
        "- 2026-12-18T02:47:26+00:00 RUNNING->SUBMITTED output x/checklist.json\n"
        "kill_at: '2026-12-18T03:04:21+00:00'\n") + tail
    u5 = head + ("history:\n"
        "- '2026-12-18T01:12:35+00:00 CLAIMED->KILLED no seal; targeted-fetch inputs before\n"
        "- '2026-12-18T04:20:06+00:00 KILLED->CLAIMABLE reactivated inputs unchanged'\n"
        "  claim'\n"
        "- ? 2026-12-18T02:32:23+00:00 KILLED->CLAIMABLE reactivated, skill_sha db41 verified sha256\n"
        "    of landed skill file, change\n"
        "  : different worker claims oldest-ready\n"
        "style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764\n") + tail
    kill = head + ("history:\n"
        "- 2026-12-17T21:41:18+00:00 PLANNED->PENDING minted\n"
        "- 2026-12-18T02:16:58+00:00 CLAIMED->KILLED kill-scan past kill_at 2026-12-17T23:46:28+00:00, no seal; cause: claimer Learning-1817 wake ended; change: reactivate attempts+1\n"
        "claimed_head: 80bf1f88d22e9795d5e77d39c002a1f036b4abc6\n") + tail
    nested = head + ("history:\n- 2026-12-17T18:06:55+00:00 PLANNED->PENDING minted: x\n"
        "side_review:\n  by: Context-agent\n") + tail
    import yaml
    def hist_of(t):
        return yaml.safe_load(re.split(r'(?m)^---\s*$', t, maxsplit=2)[1])
    kill1 = kill.replace('; change: reactivate attempts+1', '')  # one ': ' = dict entry, parses
    r4, rep4 = fm_yaml_repair(u4); r5, rep5 = fm_yaml_repair(u5); rk, repk = fm_yaml_repair(kill)
    rk1, _ = fm_yaml_repair(kill1)
    ok = (fm_yaml_error(u4) != '' and r4 and fm_yaml_error(r4) == ''
          and hist_of(r4)['style_sha'].startswith('f0105a92')
          and [x.split()[0] for x in hist_of(r4)['history']] ==
              ['2026-12-17T18:06:55+00:00', '2026-12-18T02:47:26+00:00']
          and fm_yaml_error(u5) != '' and r5 and fm_yaml_error(r5) == ''
          and hist_of(r5)['history'][0].endswith('inputs before claim')
          and 'change: different worker' in hist_of(r5)['history'][1]
          and [x.split()[0] for x in hist_of(r5)['history']] == sorted(
              x.split()[0] for x in hist_of(r5)['history'])
          and fm_yaml_error(kill) != '' and rk and fm_yaml_error(rk) == ''
          and 'cause: claimer Learning-1817' in hist_of(rk)['history'][1]
          and hist_of(rk)['claimed_head'].startswith('80bf1f88')
          and 'history-split' in fm_yaml_error(kill1) and rk1 and fm_yaml_error(rk1) == ''
          and isinstance(hist_of(rk1)['history'][1], str)
          and fm_yaml_repair(nested)[0] is None
          and fm_yaml_repair(r4)[0] is None
          and r4.endswith(tail) and r5.endswith(tail))
    print('FM-YAML-REPAIR-TEST', 'PASS' if ok else 'FAIL', rep4, '|', rep5, '|', repk)
    return ok

def test_dup_fm_gate():
    bad = '---\nid: X-1\nupdated: "2026-12-14 09:38 EST"\nupdated: "2026-12-13 19:30 EST"\n---\nbody\n'
    bad2 = '---\nid: X-1\nstatus: pending\nstatus: done\n---\nbody\n'
    good = '---\nid: X-1\nstatus: pending\nreview:\n  effective: yes\nupdated: "2026-12-14 09:38 EST"\n---\nbody\n'
    bad3 = '---\ninstance_id: X-ravi-R2\nlifecycle: CLAIMED\nlifecycle: CLAIMABLE\nclaimed_by: TestB-0407\nclaimed_by: \'\'\n---\nbody\n'
    ok = dup_fm_keys(bad) == ['updated'] and dup_fm_keys(bad2) == ['status'] and dup_fm_keys(good) == [] and dup_fm_keys(bad3) == ['lifecycle', 'claimed_by']
    print('DUP-FM-GATE-TEST', 'PASS' if ok else 'FAIL', dup_fm_keys(bad), dup_fm_keys(bad2), dup_fm_keys(good))
    return ok

def seal_without_instance(rels_texts, existing=None):
    """SEAL-FILES GATE (2026-12-16 Context 0508/0511): a lane TLDR claiming
    `stamps: ... submitted` for a picked instance, committed WITHOUT
    job_instances/<id>.md in the same --files set, loses the seal: the TLDR
    lands, the instance stays CLAIMED, lane_wake FINISH-OWN-FIRST blocks the
    lane and the cross-review waits on a SUBMITTED that never happened.
    rels_texts = [(relpath, text)]; returns [(instance_id, tldr_rel)].
    Historical-wake exception (n-3077/r-2433, mirror of batch_gate rule 10):
    a wake stamped before 20261219 whose instance is already in the tree
    (existing = plans-relative rels landed) may queue without carrying it;
    instance absent (Forward 20261217-1409 / PDF-LEGIBILITY-U6-noema-R18)
    and fresh 20261219+ wakes stay refused. existing=None = no exception."""
    rels = {r for r, _ in rels_texts}
    out = []
    for rel, text in rels_texts:
        _wm = re.match(r'^hq/lane_(?:tldr|wakeup)/[^/]+/(\d{8})-\d{4}\.md$', rel)
        if not _wm: continue
        m = re.search(r'^picked: ([A-Z][A-Za-z0-9-]+) \(', text, re.M)
        # A-444: 'submitted none (BLOCKED)' / 'submitted none' is NOT a seal;
        # only a submitted clock time claims the instance was sealed.
        s = re.search(r'^stamps:.*\bsubmitted\s+\d{1,2}:\d{2}\b', text, re.M)
        if m and s and f'job_instances/{m.group(1)}.md' not in rels:
            if (_wm.group(1) < '20261219' and existing is not None
                    and f'job_instances/{m.group(1)}.md' in existing):
                continue
            out.append((m.group(1), rel))
    return out

def test_seal_files_gate():
    tldr = '[LANE TLDR] Context 0508\npicked: PDF-SEG-IMAGE-U6S1-ravi-R4-R (PDF-SEG-IMAGE@v11)\nstamps: claimed 05:08 \u00b7 submitted 05:09\n'
    none_t = '[LANE TLDR] Context 0511\npicked: none \u2014 exit 5\nstamps: claimed none \u00b7 submitted none\n'
    blocked = '[LANE TLDR] X\npicked: PDF-SEG-IMAGE-U6S1-ravi-R4-R (v11)\nstamps: claimed 05:08 \u00b7 submitted none (BLOCKED)\n'
    ok = (seal_without_instance([('hq/lane_tldr/Context/20261216-0508.md', tldr)]) == [('PDF-SEG-IMAGE-U6S1-ravi-R4-R', 'hq/lane_tldr/Context/20261216-0508.md')]
          and seal_without_instance([('hq/lane_tldr/Context/20261216-0508.md', tldr),
                                     ('job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R.md', 'x')]) == []
          and seal_without_instance([('hq/lane_tldr/Context/20261216-0511.md', none_t)]) == []
          and seal_without_instance([('hq/lane_tldr/Context/20261216-0508-resp.md', tldr)]) == []
          and seal_without_instance([('hq/lane_wakeup/TestB/20261217-1600.md', blocked)]) == []
          and seal_without_instance([('hq/lane_wakeup/TestB/20261217-1601.md',
              blocked.replace('submitted none (BLOCKED)', 'submitted none'))]) == []
          # historical-wake exception (n-3077/r-2433): pre-20261219 + instance in tree queues
          and seal_without_instance([('hq/lane_tldr/Context/20261216-0508.md', tldr)],
              existing={'job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R.md'}) == []
          # instance absent from tree (1409/R18 shape) stays refused
          and seal_without_instance([('hq/lane_tldr/Context/20261216-0508.md', tldr)],
              existing={'job_instances/OTHER.md'}) != []
          # fresh 20261219+ wake gets no exception
          and seal_without_instance([('hq/lane_tldr/Context/20261219-0508.md', tldr)],
              existing={'job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R.md'}) != [])
    print('SEAL-FILES-GATE-TEST', 'PASS' if ok else 'FAIL')
    return ok

_REVIEW_NAME_OK = (
    re.compile(r"^.+-(ravi|noema)-r\d+\.md$"),          # canonical review
    re.compile(r"^.+-(ravi|noema)-resp\d+\.md$"),       # owner response resp<N>
    re.compile(r"^.+-(ravi|noema)-resp-[a-z]+\.md$"),   # named owner note resp-<word>
)
_REVIEW_NONCANONICAL = re.compile(r"(?:^|-)(?:attack|probe|crossreview)(?:-|$)")

def review_name_offenders(rels):
    """REVIEW-NAME GATE (MANIFESTO-2200-GATE, 2026-12-17): PDF-RAISE10-ravi-
    resp-v10.md landed 19:10 and review_census.py REFUSED for 3 hours --
    resp-v10 matches neither resp<N> nor resp-<word>. Mirror the census
    filename grammar (job_types/review_census.py latest_reviews) at the
    queue door: a present job_types/_reviews/*.md whose name the census
    cannot parse refuses (exit 38) instead of landing and refusing every
    census after it. Deletions never reach here (callers pass present
    files only), so removing a bad name stays queueable. rels are
    plans-relative; returns offending relpaths."""
    out = []
    for rel in rels:
        m = re.match(r"^job_types/_reviews/([^/]+\.md)$", rel)
        if not m or m.group(1) == "README.md":
            continue
        name = m.group(1)
        if any(rx.match(name) for rx in _REVIEW_NAME_OK):
            continue
        if _REVIEW_NONCANONICAL.search(name[:-3]):
            continue
        out.append(rel)
    return out

def test_review_name_gate():
    bad = "job_types/_reviews/PDF-RAISE10-ravi-resp-v10.md"
    ok_names = [
        "job_types/_reviews/PDF-RAISE10-ravi-resp-vten.md",
        "job_types/_reviews/PDF-RAISE10-ravi-resp-legib.md",
        "job_types/_reviews/PDF-RAISE10-ravi-resp10.md",
        "job_types/_reviews/PDF-RAISE10-noema-r11.md",
        "job_types/_reviews/REVIEW-CHECK-GATE-noema-attack-1213.md",
        "job_types/_reviews/X-ONE-ravi-probe-1.md",
        "job_types/_reviews/X-ONE-ravi-crossreview-job3.md",
        "job_types/_reviews/README.md",
        "job_types/_later/PDF-RAISE10-ravi-resp-v10.md",
        "context/jobcommit.py",
    ]
    refused = review_name_offenders([bad] + ok_names)
    also_bad = review_name_offenders(["job_types/_reviews/X-ONE-noema-rX.md"])
    print("planted resp-v10:", "REFUSED" if refused == [bad] else "PASSED-BAD", refused)
    print("planted resp-vten/canonical/resp10/attack/probe/crossreview/README:",
          "PASS" if not review_name_offenders(ok_names) else "REFUSED-BAD")
    print("planted rX:", "REFUSED" if also_bad else "PASSED-BAD", also_bad)
    ok = refused == [bad] and not review_name_offenders(ok_names) and bool(also_bad)
    print("REVIEW-NAME-GATE-TEST", "PASS" if ok else "FAIL")
    return ok

def lesson_dup_ids(text):
    """LESSON GATE (row 7321, Teamwork audit 31): duplicate L-### heading ids in LESSONS.md.
    Same heading pattern as plans/hq/lesson_id.py HEAD; manual heading writes bypassed
    lesson_id.py append three times on 2026-12-12 (L-287, L-295 x3, L-297), so the commit
    path itself refuses. Returns sorted duplicate ids as 'L-###' strings."""
    seen, dups = set(), []
    for x in re.findall(r'^(?:#+ |- )\**L-(\d+)\b', text, re.M):
        if x in seen and x not in dups: dups.append(x)
        seen.add(x)
    return ['L-%03d' % int(x) for x in dups]


def dup_review_target(jt):
    """DUP-REVIEW GATE (row 9159, Teamwork audit 39; repeat of L-349/8300):
    a REVIEW-family row still open (pending/claimed/running/done-unreviewed)
    whose named target row already carries a review verdict is a dead
    duplicate handoff (8685->8675 REVIEW-1914 yes, 8773->8763 REVIEW-1913
    yes, both pending >50m). Returns target row number or None. A closing
    flip (status done/duplicate) passes so the duplicate can be retired."""
    if fmval(jt, 'family') != 'REVIEW': return None
    if fmval(jt, 'status') in ('done', 'duplicate', 'skipped', 'deferred'): return None
    m = re.search(r'(?:Review [^\n]*?row|target row|reviews? row) (\d{4})\b', jt)
    if not m: return None
    tp = L + f'jobs/ctx/{m.group(1)}.md'
    if not os.path.exists(tp): return None
    tt = open(tp, errors='ignore').read(4000)
    return m.group(1) if re.search(r'^\s+effective:\s*"?\s*(yes|no)\b', tt, re.M) else None


def dup_gap_copies(text):
    """DUP-GAP GATE (REV-FIX-2243 row 10080): producer paste re-appended exact copies of
    already-stamped gap lines (B051/B052/B054/B056 regrew 1/2/2/3 counted gaps), so the
    commit path refuses a beat file holding an exact duplicate gap line (same text once
    CLOSED stamps are stripped) where one copy is stamped and another is not. Exact-text
    only: a broad gap-key match trips 23 beat files with legitimate repeated keys
    (measured 2026-12-12 22:57 EST); exact match trips only genuine regrowth
    (B063 code_transfer, B067 std.clutter.frame at install). Returns [(key, [lines])]."""
    seen = {}
    for i, ln in enumerate(text.splitlines(), 1):
        m = re.match(r'^- \*\*([^*]+)\*\*:', ln)
        if not m:
            continue
        norm = re.sub(r'\s+', ' ', re.sub(r'✅ CLOSED.*$', '', ln)).strip().rstrip('—- ')
        seen.setdefault(norm, []).append((i, 'CLOSED' in ln, m.group(1).strip()))
    return [(v[0][2], [i for i, _, _ in v]) for v in seen.values()
            if len(v) > 1 and any(c for _, c, _ in v) and not all(c for _, c, _ in v)]

_REQ19 = {'job','beat','pass','start','end','minutes','new_items','sourced_items','verified_ok','verified_wrong','duplicates','playbook_defects','effective','reviewer','json_writes','events_added','gaps_closed','plan_ready','authority_read'}
def short_review_block(text):
    """SHORT-REVIEW GATE (REV-2343 RETURN): 3/7-key prose verdicts flipped rows done
    again (10045/10153/10174/10194, short_review_blocks 155->161) despite the 19-key
    brief rule (L-264). A front-matter review: block claiming effective with <19 keys
    refuses the commit; expand it from measured counts, never flip on prose."""
    m = re.match(r'---\n(.*?)\n---', text, re.S)
    if not m: return []
    fm = m.group(1)
    rm = re.search(r'^review:\n((?:  .*\n?)+)', fm, re.M)
    if not rm: return []
    keys = set(re.findall(r'^  (\w+):', rm.group(1), re.M))
    if 'effective' in keys and not _REQ19.issubset(keys):
        return sorted(_REQ19 - keys)
    return []

_OLD_LETTER = {'B035a':'B035.1','B049a':'B049.1','B052a':'B052.1','B053a':'B053.1','B075a':'B075.1','B079a':'B079.1','B082a':'B082.1','B082b':'B082.2','B082c':'B082.3','B082d':'B082.4','B086a':'B086.1','B086b':'B086.2','B086c':'B086.3','B086d':'B086.4','B086e':'B086.5','B092a':'B092.1','B092b':'B092.2','B094a':'B094.1','B094b':'B094.2','B094c':'B094.3','B094d':'B094.4','B094e':'B094.5','B094f':'B094.6','B094g':'B094.7','B094h':'B094.8','B094i':'B094.9','B094j':'B094.10','B097a':'B097.1'}
def old_letter_on_pass_lines(text, job_id):
    """OLD-LETTER GATE (REV-0013 RETURN, L-406 repeat): new bullets in rows
    10373-10377 wrote B086e/B092a/B092b/B094e after the point rename.
    Only lines carrying this job's own pass tag are judged, so legacy
    history in the same beat file never trips it. Returns [(old,new)]."""
    out=[]
    for ln in text.splitlines():
        if f'pass: {job_id}' not in ln: continue
        for old,new in _OLD_LETTER.items():
            if re.search(rf'\b{old}\b', ln): out.append((old,new))
    return sorted(set(out))


def future_updated_gate(text, now=None):
    """FUTURE-STAMP GATE (Dashboard 2026-12-13 00:16, row 10510): 6 rows stamped
    updated 00:20 at 00:16 collect (10373-10377, 10424) - workers typing an
    estimated end time; 12th future-stamp flag class in FLAGS.md, each prior
    one closed when the clock caught up. The commit path refuses a job file
    whose updated: minute is ahead of America/New_York now. GATE-FUTURE-
    ROUNDUP-1248 (row 50755): the old >120s tolerance legalised rounding up
    to the next 5m whenever that was +1/+2m (snapshot827 future_updated6);
    any future minute refuses, current minute passes; never round up."""
    # GATE-FUTURE-STAMP-0913 (row 47785): single-quoted and T-separator
    # stamps (updated: '2026-12-14T09:16 EST') matched nothing here and
    # rode past every fm gate; claim_gate.py already allowed [ T].
    m = re.search(r'^updated:\s*["\']?(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})', text, re.M)
    if not m: return None
    stamp_s = m.group(1) + ' ' + m.group(2)
    try: stamp = datetime.datetime.strptime(stamp_s, '%Y-%m-%d %H:%M')
    except ValueError: return None
    now = now or datetime.datetime.now(ZoneInfo("America/New_York")).replace(tzinfo=None)
    return stamp_s if stamp > now.replace(second=0, microsecond=0) else None


def stale_version_field(path, text):
    """REV-0343 RETURN: consolidation_v2.json copied from v1 still said version v1
    (unit-07 03:42; unit-04 v4 said v3 REV-0213) - jobstats counted it after the
    fact, nothing refused the commit. Filename vN must equal internal version."""
    m = re.search(r'/units/unit-\d+/(?:desc|consolidation)_v(\d+)\.json$', path)
    if not m: return None
    try: ver = str(json.loads(text).get('version', ''))
    except Exception: return None
    return ver if ver and ver != 'v' + m.group(1) else None

def prechecked_gate(text, job_id, status):
    """REV-0413 RETURN: producer pre-checked maturity recurred nth time since
    L-233 (B019 9/9 lines, B018 2, produced 03:00-03:03); jobstats counted it
    after the fact (REV-0313), nothing refused the producer commit. A commit
    flipping own row to done-unreviewed may not carry maturity: checked on its
    own pass lines - checked is the reviewer's flip, in the done commit."""
    if status != 'done-unreviewed': return 0
    # REV-1413 RETURN: pass tag MANIFESTO-1400 (job MANIFESTO-1400-1213)
    # bypassed exact-id match, B099 caption_hold pre-checked landed.
    # Count pass token == job_id OR a hyphen-prefix of it.
    n=0
    for ln in text.splitlines():
        if 'maturity: checked' not in ln: continue
        m=re.search(r'pass:\s*([A-Za-z0-9_.-]+)',ln)
        if m and (m.group(1)==job_id or job_id.startswith(m.group(1)+'-')): n+=1
    return n

def empty_verdict_block(text):
    """REV-0613 RETURN: producer-written review block with empty effective/reviewer
    (row 9221 TX-B035-BRIDGE 06:05, verified 0/0 minutes 300) passed every gate;
    short_review_block only fires when effective is claimed. A review block is a
    verdict: empty effective or reviewer refuses the commit at any status."""
    m = re.match(r'---\n(.*?)\n---', text, re.S)
    if not m: return []
    rm = re.search(r'^review:\n((?:  .*\n?)+)', m.group(1), re.M)
    if not rm: return []
    out = []
    for k in ('effective', 'reviewer'):
        v = re.search(rf'^  {k}:\s*"?([^"\n]*)"?\s*$', rm.group(1), re.M)
        if v is not None and not v.group(1).strip(): out.append(k)
    return out

def body_review_no_fm_block(text):
    """REV-0943 RETURN: rows 11772/6064 flipped pending/done at 09:49 on a body
    '## REVIEW ... effective:' prose verdict with NO fm 19-key review block;
    short_review_block only fires when an fm block exists, so prose verdicts
    bypass every parser. A body REVIEW verdict requires the fm block."""
    m=re.match(r'---\n(.*?)\n---\n?(.*)',text,re.S)
    if not m: return False
    if re.search(r'^review:\n',m.group(1),re.M): return False
    return bool(re.search(r'^## REVIEW .*effective:',m.group(2),re.M))

def missing_target_file(text):
    """REV-0643 RETURN: row 12600 CONVERGE flipped done with no target_file and
    unverifiable HQ/hub numbers in its claim (HQ.json 1169 entries, r-087 absent);
    a done/done-unreviewed row must name the file it changed (CORE R17)."""
    m=re.match(r'---\n(.*?)\n---',text,re.S)
    if not m: return False
    fm=m.group(1)
    st=re.search(r'^status:\s*(\S+)',fm,re.M)
    if not st or st.group(1) not in ('done','done-unreviewed'): return False
    tf=re.search(r'^target_file:\s*"?([^"\n]*)"?\s*$',fm,re.M)
    return not (tf and tf.group(1).strip())

def future_body_stamp(text, now=None):
    """REV-0743 RETURN: row 11832 body 'done-partial 07:45' stamped 3m ahead of
    its 07:42 result (2nd future-stamp class in 24h after UNITS.md 11:33, L-511;
    claim_gate --future-stamps is manual and fm gate sees only updated:).
    A done/done-partial/done-unreviewed HH:MM body stamp >5m ahead of NY now
    refuses the commit. Deadline/by lines never match this pattern.
    F1 (Context 0902, 2026-12-16): mirror gh.py PUSHER-STAMP-ISOLATE-0426 —
    a dateless body stamp belongs to the file's own id family and date.
    Report row TLDR-0902 minted 2026-12-15 carries 'done 09:05 TLDR-0902';
    read as today it refused the 2026-12-16 09:04 commit (exit 21) and the
    worker waited for the clock. Only refuse when the stamp id is the same
    family as the file id AND the file's updated date is today (or absent)."""
    import datetime as _dt
    from zoneinfo import ZoneInfo as _ZI
    now = now or _dt.datetime.now(_ZI("America/New_York")).replace(tzinfo=None)
    fm_id = re.search(r'^id:\s*(\S+)', text, re.M)
    fm_upd = re.search(r'^updated:\s*"?(\d{4}-\d{2}-\d{2})', text, re.M)
    def _fam(i):
        return re.sub(r'\d+[a-z]?$', '', i or '')
    for ln in text.splitlines():
        m=re.match(r'\s*done(?:-partial|-unreviewed)?\s+(\d{2}):(\d{2})\b\s*(\S+)?',ln)
        if m:
            if fm_id and m.group(3) and _fam(m.group(3)) != _fam(fm_id.group(1)):
                continue
            if fm_upd and fm_upd.group(1) != now.strftime('%Y-%m-%d'):
                continue
            t=now.replace(hour=int(m.group(1)),minute=int(m.group(2)),second=0,microsecond=0)
            if t>now.replace(second=0,microsecond=0): return ln.strip()[:60]  # row50755: any future minute
    return None

def test_future_body_stamp():
    """F1 planted: stale report row (updated yesterday, 'done 09:05 TLDR-0902')
    passes at today 09:04; same stamp with updated today refuses; a stamp
    naming another family passes; no fm at all still refuses a future stamp."""
    import datetime as _dt
    now = _dt.datetime(2026, 12, 16, 9, 4)
    stale = '---\nid: TLDR-0902\nupdated: "2026-12-15 09:05"\n---\ndone 09:05 TLDR-0902\n'
    today = '---\nid: TLDR-0902\nupdated: "2026-12-16 09:04"\n---\ndone 09:05 TLDR-0902\n'
    other = '---\nid: TLDR-0902\nupdated: "2026-12-16 09:04"\n---\ndone 09:05 TLDR-B0902\n'
    bare = 'done 09:05\n'
    past = '---\nid: TLDR-0902\nupdated: "2026-12-16 09:04"\n---\ndone 09:03 TLDR-0902\n'
    ok = (future_body_stamp(stale, now) is None
          and bool(future_body_stamp(today, now))
          and future_body_stamp(other, now) is None
          and bool(future_body_stamp(bare, now))
          and future_body_stamp(past, now) is None)
    print('FUTURE-BODY-STAMP-TEST', 'PASS' if ok else 'FAIL')
    return ok

def body_claim_future_stamp(text, now=None):
    """GATE-BODY-FUTURE-STAMP-0543 (row 41171, learn0607-1214, L-745):
    future_body_stamp() only sees a line-initial 'done HH:MM' >5m ahead;
    body claim stamps '10:23 EST dispatcher: claimed' (39571) and 10:25
    (40771) -- UTC labelled EST -- landed past the fm gate. Refuse a ctx
    row whose BODY carries a claim/report/done/review stamp >2m ahead of
    America/New_York now, full-datetime or bare HH:MM EST forms. Exempt
    (L-646): deadline/dl/waiting_for tokens, and lines quoting a planted/
    evidence/example stamp -- those name a time, they do not claim it."""
    import datetime as _dt
    from zoneinfo import ZoneInfo as _ZI
    now = now or _dt.datetime.now(_ZI("America/New_York")).replace(tzinfo=None)
    m = re.match(r'---\n.*?\n---\n?(.*)', text, re.S)
    body = m.group(1) if m else text
    _row_day = None
    _um = re.search(r'^updated:\s*["\']?(\d{4}-\d{2}-\d{2})', text[:len(text) - len(body)] if m else '', re.M)
    if _um:
        try:
            _row_day = _dt.datetime.strptime(_um.group(1), '%Y-%m-%d').date()
        except ValueError:
            _row_day = None
    verb = re.compile(r'\b(claimed|claim|report|done|reviewed|flipped|landed)\b', re.I)
    for ln in body.splitlines():
        low = ln.lower()
        if not verb.search(ln):
            continue
        if any(k in low for k in ('deadline', 'waiting_for', 'planted', 'evidence', 'example', 'exempt')):
            continue
        ln2 = re.sub(r'\bdl\s*\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}', '', ln)
        ln2 = re.sub(r'\bdl\s*\d{2}:\d{2}\b', '', ln2)
        for dm in re.finditer(r'(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})', ln2):
            try:
                stamp = _dt.datetime.strptime(dm.group(1) + ' ' + dm.group(2), '%Y-%m-%d %H:%M')
            except ValueError:
                continue
            if stamp > now.replace(second=0, microsecond=0):
                return ln.strip()[:80]
        # AUDIO-GATE-0715: a dated stamp was already judged above; the bare loop
        # re-read its HH:MM as TODAY (old '2026-12-13 18:47 EST' refused at 07:40).
        ln2 = re.sub(r'\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}', '', ln2)
        # A-337: a bare HH:MM EST in a row whose fm updated: is a PRIOR day is
        # that day's clock, not today's (TLDR-0811 collided with Dec-13 row
        # 13623 'done-unreviewed 08:22 EST' and refused every lane commit
        # exit 28 until 08:22 on Dec-17).
        if _row_day is not None and _row_day < now.date():
            continue
        for dm in re.finditer(r'(?<!\d)(\d{2}):(\d{2})\s*EST\b', ln2):
            stamp = now.replace(hour=int(dm.group(1)), minute=int(dm.group(2)), second=0, microsecond=0)
            if stamp > now.replace(second=0, microsecond=0):
                return ln.strip()[:80]
    return None

def test_body_claim_future_stamp():
    """GATE-BODY-FUTURE-STAMP-0543 planted: '10:23 EST dispatcher: claimed'
    at 05:46 NY refused; NY-time claim stamp passes; deadline/waiting_for
    dl tokens exempt; fm deadline never scanned."""
    import datetime as _dt
    now = _dt.datetime(2026, 12, 14, 5, 46)
    bad = '---\nid: X\nstatus: claimed\ndeadline: "2026-12-14 06:45 EST"\n---\n- 10:23 EST dispatcher: claimed row\n'
    bad2 = '---\nid: X\nstatus: claimed\n---\n- claimed 2026-12-14 10:25 EST by dispatcher\n'
    good = '---\nid: X\nstatus: claimed\n---\n- claimed 2026-12-14 05:46 EST by learning\n'
    exempt = '---\nid: X\nstatus: pending\n---\n- claimed slot, deadline 2026-12-14 06:45 EST, waiting_for dl 2026-12-14 07:00 EST\n'
    # A-337 plants: prior-day row's bare HH:MM EST is not today's clock; a
    # same-day row's bare future HH:MM EST still refuses.
    old_row = '---\nid: TLDR-0811\nupdated: "2026-12-13 08:45"\n---\nresult: done-unreviewed 08:22 EST; plan-ready\n'
    today_row = old_row.replace('2026-12-13 08:45', '2026-12-14 05:40')
    ok = (bool(body_claim_future_stamp(bad, now)) and bool(body_claim_future_stamp(bad2, now))
          and not body_claim_future_stamp(good, now) and not body_claim_future_stamp(exempt, now)
          and body_claim_future_stamp(old_row, _dt.datetime(2026, 12, 17, 8, 14)) is None
          and bool(body_claim_future_stamp(today_row, now)))
    print('BODY-FUTURE-STAMP-TEST', 'PASS' if ok else 'FAIL')
    return ok

def future_stamp_refusal(job_id, jt, files, now=None):
    """GATE-FUTURE-STAMP-0913 (row 47785, dash-flag-20261214-0913-1): row
    47437's claim write (fm updated 09:16 + body 'claimed 09:16 EST') sat
    in the shared tree at the 09:13:33 collect snapshot, although
    future_updated_gate (>120s) existed -- the claimed/running/paused
    'held locally' return in main() exited 0 BEFORE every future-stamp
    gate, and by the done flip the clock had caught up, so no gate ever
    fired (closing by catch-up). This refusal runs in main() before the
    held-locally and dry-run returns, on the claim/flip write path
    itself: committing job + every ctx row in the commit set, fm updated
    (exit 16) and body claim/report stamp (exit 28), >2m ahead of
    America/New_York. Returns (exit_code, message) or None; the later
    exit16/28 gates stay as backstop for files added after this point
    (held .files list)."""
    now_s = (now or datetime.datetime.now(ZoneInfo("America/New_York")).replace(tzinfo=None)).strftime('%Y-%m-%d %H:%M')
    _fut = future_updated_gate(jt, now)
    if _fut:
        return 16, (f'jobcommit: REFUSED {job_id} - updated "{_fut}" is a future minute vs '
                    f'America/New_York now {now_s} on the claim/flip write path; restamp from the '
                    'clock at write (python3 plans/context/clock.py touch <rowfile>), never an '
                    'estimated end, then commit again')
    for _f in files:
        if not re.search(r'jobs/ctx/[^/]+\.md$', _f):
            continue
        _t = open(_f, errors='ignore').read()
        _fut = future_updated_gate(_t, now)
        if _fut:
            return 16, (f'jobcommit: REFUSED {job_id} - {_f} updated "{_fut}" is a future minute vs '
                        f'America/New_York now {now_s} on the claim/flip write path; restamp that '
                        'row from the clock at write, then commit again')
        _bc = body_claim_future_stamp(_t, now)
        if _bc:
            return 28, (f'jobcommit: REFUSED {job_id} - {_f} body claim stamp "{_bc}" is >2m ahead '
                        f'of America/New_York now {now_s} on the claim/flip write path; stamp from '
                        'the NY clock at write (L-745), then commit again')
    return None

def test_claim_future_stamp_gate():
    """GATE-FUTURE-STAMP-0913 planted (47437 shape): claimed row with fm
    updated +10m refused exit16 by main() before held-locally (no .files
    written); clean fm + body claimed stamp +10m refused exit28; good
    claimed row held locally exit0; T-separator/single-quote fm stamps
    caught by future_updated_gate; +1m/+4m round-up refused (row 50755). Temp tree only,
    globals restored, zero GitHub/queue calls."""
    global L, LOG
    now = datetime.datetime.now(ZoneInfo("America/New_York")).replace(tzinfo=None)
    fut = (now + datetime.timedelta(minutes=10)).strftime('%Y-%m-%d %H:%M')
    good_s = now.strftime('%Y-%m-%d %H:%M')
    unit_ok = (future_updated_gate(f'updated: "{fut} EST"', now) == fut
               and future_updated_gate(f"updated: '{fut.replace(' ', 'T')} EST'", now) == fut
               and future_updated_gate(f'updated: "{good_s} EST"', now) is None
               and future_updated_gate('updated: "%s EST"' % (now + datetime.timedelta(minutes=1)).strftime('%Y-%m-%d %H:%M'), now) is not None
               and future_updated_gate('updated: "%s EST"' % (now + datetime.timedelta(minutes=3)).strftime('%Y-%m-%d %H:%M'), now) is not None
               and future_updated_gate('updated: "%s EST"' % (now + datetime.timedelta(minutes=4)).strftime('%Y-%m-%d %H:%M'), now) is not None)
    print('planted fm future/T-quote/good/+1m/+3m(row54863)/+4m-refused unit (row50755):', 'PASS' if unit_ok else 'FAIL')
    results = {}
    with tempfile.TemporaryDirectory() as d:
        ctx = os.path.join(d, 'jobs', 'ctx'); os.makedirs(ctx)
        os.makedirs(os.path.join(d, 'context'))
        old_L, old_LOG = L, LOG
        L, LOG = d + '/', os.path.join(d, 'jobcommit.log')
        try:
            def plant(name, updated, body_claim):
                p = os.path.join(ctx, name + '.md')
                open(p, 'w').write('---\nid: PLANTED-%s\nrow: %s\nfamily: GATE\nbeat: B054\n'
                                   'owner: learning\nstatus: claimed\nlane: learning\n'
                                   'target_file: "plans/context/jobcommit.py"\n'
                                   'updated: "%s EST"\n---\n\n# planted\n\n- claimed %s EST by learning\n'
                                   % (name, name, updated, body_claim))
                rc = main(['PLANTED-' + name, 'planted claim'])
                return rc, os.path.exists(p + '.files')
            results['bad_fm'] = plant('9101', fut, good_s)
            results['bad_body'] = plant('9102', good_s, fut)
            results['good'] = plant('9103', good_s, good_s)
        finally:
            L, LOG = old_L, old_LOG
    print('planted claimed fm +10m via main:', results['bad_fm'], '(want (16, False))')
    print('planted claimed body +10m via main:', results['bad_body'], '(want (28, False))')
    print('planted claimed good via main:', results['good'], '(want (0, True) held locally)')
    ok = unit_ok and results['bad_fm'] == (16, False) and results['bad_body'] == (28, False) \
        and results['good'] == (0, True)
    print('CLAIM-FUTURE-STAMP-GATE-TEST', 'PASS' if ok else 'FAIL')
    return ok

def gate_row_missing(text, ctx_dir=None):
    """REV-1613-1213 RETURN (L-614 repeat): AUDIO-BASE-100 gate named with
    11 rows waiting, no row; same day JSON-COMPARTMENTS gate parked 380 rows
    with no row until Noema flagged it (minted 16:18). A parked_reason or
    waiting_for naming an ALL-CAPS gate id refuses unless
    plans/jobs/ctx/<GATE>.md exists (gate rows are named files)."""
    m=re.match(r'---\n(.*?)\n---',text,re.S)
    if not m: return []
    fm=m.group(1); out=[]
    ctx_dir=ctx_dir or os.path.join(L,'jobs/ctx')
    for key in ('parked_reason','waiting_for'):
        v=re.search(rf'^{key}:\s*"?([A-Z][A-Z0-9-]{{3,}})(?::|\s|"|$)',fm,re.M)
        if v and v.group(1) not in ('OPEN','NEEDS-SOURCE'):
            if not os.path.exists(os.path.join(ctx_dir, v.group(1)+'.md')):
                out.append(v.group(1))
    return sorted(set(out))


def stamp_token_missing(text, base=None):
    """REV-1743-1213 RETURN: Forward stamp-token check failed twice in 24h
    (GAPCLOSE-FWD1723-1213 + FWD1733: Check grep fwdNNNN-1213 >=1 in
    12750.md, actual 0; stamp used fwdNNNN-20261213). A done-unreviewed row
    whose own Check grep token is absent from a named plans/*.md file
    refuses. Exempt: rows already reviewed effective:no (correction owed)."""
    if re.search(r'effective:\s*"?no"?', text): return []
    if not re.search(r'^status:\s*done-unreviewed', text, re.M): return []
    base = base or os.path.dirname(L.rstrip('/'))  # polish/ ; plans/ under it
    out = []
    for ln in text.splitlines():
        m = re.search(r'Check:?\s+grep\s+([a-z][a-z0-9]*\d{4}-1213)\s+(.+?)>=1', ln)
        if not m: continue
        tok, rest = m.group(1), m.group(2)
        for f in re.findall(r'(plans/[\w./-]+\.md)', rest):
            p = os.path.join(base, f)
            if os.path.exists(p) and tok not in open(p, errors='ignore').read():
                out.append(f'{tok} absent in {f}')
    return out



_ATOM_STOP = set('the and for with from that this src source cites cite cited line lines locked plans plan context checked via also into over under then than when what where which while each other same only just per beat atom row rows file files unit panel above below there their they them layer layers why transcript absolute film second compartment anywhere duplicate evidence exists already anchor anchors beat-local cross-beat offset'.split())
def _atom_kw(s):
    s = re.sub(r'[\w./-]+\.md:\d+(?:-\d+)?', ' ', s)
    kw = {w for w in re.findall(r'[a-z][a-z-]{3,}', s.lower()) if w not in _ATOM_STOP}
    kw |= set(re.findall(r'\bb\d{3}(?:\.\d+)?\b', s.lower()))
    return kw
def _resolve_cite(path):
    """Resolve an atom src cite path under plans/. Returns (path, ambiguous)."""
    if path.startswith('plans/'):
        c = os.path.join(os.path.dirname(L.rstrip('/')), path)
        return (c if os.path.exists(c) else None), False
    if '/' in path:
        for c in (L + path, L + 'context/' + path, L + 'plan/' + path):
            if os.path.exists(c): return c, False
        return None, False
    for c in (L + 'context/' + path, L + path, L + 'plan/atoms/' + path):
        if os.path.exists(c): return c, False
    hits = glob.glob(L + 'context/**/' + path, recursive=True)
    if len(hits) == 1: return hits[0], False
    return None, len(hits) > 1
def atom_src_cite_errors(atom_path, text=None):
    """ATOM-SRC-CITE GATE (GATE-SRC-CITE-0143, REV-0143): cite drift x2 in one
    claim (ATOM-B047-1 src B047.md:24 now a not-built line, static at :31;
    ATOM-B048-1 src B048.md:21 blank, cut timing at :28). Every file.md:line
    cite in a plan atom must resolve to a non-blank line sharing a keyword
    with the claim segment after the cite (or a quoted claim on the line);
    bare cites with <2 claim keywords get the blank/range check only, and
    ambiguous bare basenames (style.md, TRANSCRIPT_LOCKED.md) are skipped
    rather than guessed. Returns refusal strings."""
    text = open(atom_path, errors='ignore').read() if text is None else text
    logical = []
    for ln in text.splitlines():
        if ln.startswith('  ') and logical: logical[-1] += ' ' + ln.strip()
        else: logical.append(ln)
    errs = []
    for ln in logical:
        quoted = ' '.join(re.findall(r'"([^"]{4,})"', ln))
        for m in re.finditer(r'([\w./-]+\.md):(\d+)(?:-(\d+))?', ln):
            path, a = m.group(1), int(m.group(2))
            b = int(m.group(3) or a)
            rp, amb = _resolve_cite(path)
            if amb: continue
            if not rp:
                errs.append(f'{m.group(0)} cited file does not exist'); continue
            lines = open(rp, errors='ignore').read().splitlines()
            if a < 1 or a > len(lines):
                errs.append(f'{m.group(0)} line out of range ({path} has {len(lines)} lines)'); continue
            cited = '\n'.join(lines[a-1:b])
            if not cited.strip():
                errs.append(f'{m.group(0)} cited line is blank'); continue
            seg = re.split(r'[\w./-]+\.md:\d+', ln[m.end():])[0]
            seg = seg.split(';')[0].split('. ')[0][:200]
            kw = _atom_kw(seg) | _atom_kw(quoted)
            if len(kw) < 2: continue
            ck = _atom_kw(cited)
            if not any(x == y or (len(x) >= 5 and len(y) >= 5 and x[:5] == y[:5])
                       for x in kw for y in ck):
                errs.append(f'{m.group(0)} cited line shares no keyword with claim '
                            f'{sorted(kw)[:6]}: {cited.strip()[:70]!r}')
    return errs
def test_atom_src_cite():
    """Planted drifted/blank cites refused, good cites pass (REV-0143 cases)."""
    drifted = "- Source: plans/context/B047.md:24 \u2014 static picture, camera still, bracket bottom-left\n"
    blank = "- Source: plans/context/B048.md:21 cut timing + camera onset measured\n"
    good = ("- Source: plans/context/B047.md:31 \u2014 static picture, camera still, bracket bottom-left\n"
            "- Source: plans/context/B048.md:28 cut timing + camera onset measured\n"
            "- Transcript src: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md:20 (locked B047 line)\n")
    d, bl, g = (atom_src_cite_errors('planted.md', x) for x in (drifted, blank, good))
    print('planted drifted B047.md:24:', 'REFUSED' if d else 'PASSED-BAD', d)
    print('planted blank   B048.md:21:', 'REFUSED' if bl else 'PASSED-BAD', bl)
    print('planted good    B047.md:31+B048.md:28+transcript:20:', 'PASS' if not g else 'REFUSED-BAD', g)
    ok = bool(d) and bool(bl) and not g
    print('ATOM-SRC-CITE-TEST', 'PASS' if ok else 'FAIL')
    return ok

def esc_claim_gate(text, now=None):
    """GATE-ESC-CLAIM-0347 (row 35797, M-04 recurrence >=6): an ESC row
    re-dated again and again with nobody claiming it (19273/30352/33985
    dl 02:30->03:00->03:20->03:50, claimed_by empty throughout) because
    strategy.py only flagged ESC-UNCLAIMED. Claim-or-reown in code: a
    pending ESC*/GATE-ESC* row whose deadline is <=15 min away (or past)
    with claimed_by empty refuses the commit -- stamping a new deadline
    on it is refused until claimed_by names who owns it. Claimed rows,
    far-deadline rows and non-ESC rows pass. GATE-ESCACK-GHOST-2043 (61492):
    pending ack-debt rows with ack_owner==lane pass -- owner is named and the
    row is queue-claimable; forcing claimed_by recreates the claimed-no-agent
    ghost. Returns refusal str or ''."""
    rid = fmval(text, 'id')
    if not (rid.startswith('ESC-') or rid.startswith('GATE-ESC-')): return ''
    if fmval(text, 'status') != 'pending': return ''
    if fmval(text, 'claimed_by').strip(' "'): return ''
    if fmval(text, 'ack_owner').strip(' "') and fmval(text, 'ack_owner').strip(' "') == fmval(text, 'lane').strip(' "'): return ''
    m = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', fmval(text, 'deadline'))
    if not m: return ''
    dl = datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M')
    now = now or datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    if (dl - now).total_seconds() > 15 * 60: return ''
    return (f'{rid} deadline {m.group(1)} EST within 15m/past with claimed_by empty: '
            'claim it (claimed_by: <lane>) before re-dating -- flag != claim (M-04)')

def test_esc_claim_gate():
    now = datetime.datetime(2026, 12, 14, 4, 30)
    bad = '---\nid: ESC-X-1\nstatus: pending\ndeadline: "2026-12-14 04:40 EST"\n---\n'
    claimed = bad.replace('status: pending', 'status: pending\nclaimed_by: dispatcher')
    far = bad.replace('04:40', '06:40')
    past = bad.replace('04:40', '04:10')
    nonesc = bad.replace('ESC-X-1', 'FIX-X-1')
    ack = bad.replace('status: pending', 'status: pending\nlane: main\nack_owner: main\nclaimed_by: ""')
    ackbad = ack.replace('ack_owner: main', 'ack_owner: context')
    ok = bool(esc_claim_gate(bad, now)) and bool(esc_claim_gate(past, now)) \
        and not esc_claim_gate(claimed, now) and not esc_claim_gate(far, now) \
        and not esc_claim_gate(nonesc, now) and not esc_claim_gate(ack, now) \
        and bool(esc_claim_gate(ackbad, now))
    print('ESC-CLAIM-GATE planted bad/past refused, claimed/far/nonesc pass:', 'PASS' if ok else 'FAIL')
    return ok

_REVIEW_CLAIM_ALIASES = [
    {'learning', 'learn'}, {'reviews', 'review', 'rev'}, {'context', 'ctx'},
    {'teamwork'}, {'dispatcher', 'disp'}, {'dashboard', 'dash'}, {'manifesto'},
]
def _identity_tokens(s):
    return set(re.findall(r'[a-z]+', (s or '').lower())) - {'ravi'}
def _expand_aliases(tokens):
    out = set(tokens)
    for group in _REVIEW_CLAIM_ALIASES:
        if tokens & group: out |= group
    return out
def review_claim_flip_gate(text, flipper_ids=(), now=None):
    """GATE-REVIEW-CLAIM-FLIP-0713 (row 46194, M-07 recurrence REV-0713-1214,
    L-757): row 42491 review_claimed_by reviews 07:16 EST, flipped done by
    ravi-manifesto-0700 07:17 anyway -- the claim stamp lane_queue.py writes
    (claim-review, 40m TTL) was enforced nowhere at flip, so two reviewers
    did the same row. jobcommit is the entry point every flip uses: a
    status-done flip refuses while fm review_claimed_by is live (<=40m)
    and the flipper identity in the commit does not match the claim.
    Flipper identity = fm reviewed_by / reviewer + the committing job id
    (REVIEW-LEARN-0813-1, REV-0713-1214, MANIFESTO-0700-1214), matched on
    lane-alias tokens; author is excluded (ravi covers every Ravi lane).
    Own-claim flips pass; expired/unparseable claims pass (lane_queue
    treats them as not live); done-unreviewed (producer) flips never gate.
    A legitimate claimer whose job id carries no lane token stamps
    reviewed_by: <claim lane> and passes. Returns refusal str or ''."""
    if fmval(text, 'status') != 'done': return ''
    claim_by = fmval(text, 'review_claimed_by').strip(' "')
    if not claim_by: return ''
    m = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2})', fmval(text, 'review_claimed_at'))
    if not m: return ''
    at = datetime.datetime.strptime(m.group(1), '%Y-%m-%d %H:%M')
    now = now or datetime.datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)
    if (now - at).total_seconds() > 40 * 60: return ''
    claim_tokens = _expand_aliases(_identity_tokens(claim_by))
    flipper_tokens = set()
    for ident in (fmval(text, 'reviewed_by'), fmval(text, 'reviewer')) + tuple(flipper_ids):
        flipper_tokens |= _identity_tokens(ident)
    if claim_tokens & _expand_aliases(flipper_tokens): return ''
    rid = fmval(text, 'id') or '?'
    return (f'{rid} status done flip refused: review claim live by {claim_by} at '
            f'{m.group(1)} EST (<=40m) and flipper identity '
            f'{"/".join(x for x in (fmval(text, "reviewed_by"), fmval(text, "reviewer")) + tuple(flipper_ids) if x) or "?"} '
            f'does not match it -- let {claim_by} flip it, wait out the 40m claim, '
            f'or if the claim is yours stamp reviewed_by: {claim_by} (L-757)')

def test_review_claim_flip_gate():
    now = datetime.datetime(2026, 12, 14, 7, 17)
    base = ('---\nid: ANCHOR-U05-P4\nrow: 42491\nstatus: done\n'
            'review_claimed_by: "reviews"\nreview_claimed_at: "2026-12-14 07:16 EST"\n'
            'reviewed_by: ravi-manifesto-0700\n---\n')
    other = review_claim_flip_gate(base, ('MANIFESTO-0700-1214',), now)
    print('planted live other-claim flip (reviews claim, manifesto flip):',
          'REFUSED' if other else 'PASSED-BAD', other)
    own_text = base.replace('"reviews"', '"learning"').replace('ravi-manifesto-0700', 'learning')
    own = review_claim_flip_gate(own_text, ('REVIEW-LEARN-0717-1',), now)
    print('planted own-claim flip (learning claim, REVIEW-LEARN flip):',
          'PASS' if not own else 'REFUSED-BAD', own)
    own_job_only = review_claim_flip_gate(
        base.replace('reviewed_by: ravi-manifesto-0700\n', ''), ('REV-0717-1214',), now)
    print('planted own-claim flip by job id only (reviews claim, REV flip):',
          'PASS' if not own_job_only else 'REFUSED-BAD', own_job_only)
    expired = review_claim_flip_gate(
        base.replace('07:16', '06:36'), ('MANIFESTO-0700-1214',), now)
    print('planted expired claim flip (41m old, manifesto flip):',
          'PASS' if not expired else 'REFUSED-BAD', expired)
    producer = review_claim_flip_gate(
        base.replace('status: done', 'status: done-unreviewed'), ('46194',), now)
    print('planted producer done-unreviewed under live claim:',
          'PASS' if not producer else 'REFUSED-BAD', producer)
    ok = bool(other) and not own and not own_job_only and not expired and not producer
    print('REVIEW-CLAIM-FLIP-GATE-TEST', 'PASS' if ok else 'FAIL')
    return ok

# UNLANDED-PIN GATE (MAIN-2021r, A-52 regression 2026-12-16): mint-on-claim
# TestB-1957 copy-minted ASSET-ADOPT-U7T-noema-R8 CLAIMABLE pinning REF.md
# blob 9f14e9ad (the A-52 fix, still only in the local tree); the instance
# landed in batch 178e410 (20:04) and REF.md in 8204f1d (20:07), so Noema's
# Forward lane claimed at head bcc6622 and BLOCKED R8 on "REF regressed".
# A CLAIMABLE instance must never land before the inputs it pins. At
# enqueue: every source pin of a CLAIMABLE instance in the commit set is
# landed (remote_map blob), already in the set, or auto-added when the local
# text file's blob equals the pin; an unlanded binary pin or a local blob
# differing from an unlanded pin refuses (C147 mint / C110 lifecycle).
PIN_RX = re.compile(r'path:\s*["\']?([^\s"\',}]+)["\']?\s*,?\s*\n?\s*sha:\s*["\']?([0-9a-f]{7,40})')

def unlanded_pin_errors(files, root=None, remote=None):
    """-> (auto_add_paths, errors). files = realpaths in the commit set."""
    root = root or L
    if remote is None:
        try: remote = json.load(open(REMOTE_MAP))
        except Exception: remote = {}
    have = {os.path.realpath(f) for f in files}
    add, errs = [], []
    for f in files:
        if not re.search(r'job_instances/[^/]+\.md$', f): continue
        try: text = open(f, errors='ignore').read()
        except OSError: continue
        m = re.match(r'---\n(.*?)\n---', text, re.S)
        fm = m.group(1) if m else ''
        if not re.search(r'^lifecycle:\s*CLAIMABLE\b', fm, re.M): continue
        src = re.search(r'^source:\s*\n((?:[ -].*\n?)*)', fm, re.M)
        for path, sha in PIN_RX.findall(src.group(1) if src else ''):
            rel = path[len('plans/'):] if path.startswith('plans/') else path
            rb = remote.get(PRE + rel) or ''
            if rb and rb.startswith(sha): continue
            lp = os.path.realpath(os.path.join(root, rel))
            if lp in have: continue
            try: data = open(lp, 'rb').read()
            except OSError:
                errs.append(f'{os.path.basename(f)} pins {path}@{sha[:12]}: not landed and absent locally'); continue
            if not blob_sha(data).startswith(sha):
                errs.append(f'{os.path.basename(f)} pins {path}@{sha[:12]}: not landed (remote {rb[:12] or "absent"}) and local blob {blob_sha(data)[:12]} differs - repin or land the pinned input first')
            elif b'\0' in data[:8000]:
                errs.append(f'{os.path.basename(f)} pins binary {path}@{sha[:12]} not landed - put it to git (gh.py put-file) before releasing the instance CLAIMABLE')
            else:
                add.append(lp); have.add(lp)
    return add, errs

def test_unlanded_pin():
    import tempfile
    d = tempfile.mkdtemp() + '/'
    os.makedirs(d + 'job_instances'); os.makedirs(d + 'context/units/u7')
    ref = b'REF cites plans/context/units/u7/sb.pdf\n'; open(d + 'context/units/u7/REF.md', 'wb').write(ref)
    pdf = b'%PDF\0bin'; open(d + 'context/units/u7/sb.pdf', 'wb').write(pdf)
    def inst(name, lc, pins):
        src = ''.join(f'- path: {p}\n  sha: {s}\n' for p, s in pins)
        open(d + f'job_instances/{name}.md', 'w').write(f'---\ninstance_id: {name}\nlifecycle: {lc}\nsource:\n{src}---\nbody\n')
        return os.path.realpath(d + f'job_instances/{name}.md')
    rb, pb = blob_sha(ref), blob_sha(pdf)
    ok = True
    a, e = unlanded_pin_errors([inst('R8', 'CLAIMABLE', [('plans/context/units/u7/REF.md', rb)])], d, {})
    ok &= (a == [os.path.realpath(d + 'context/units/u7/REF.md')] and not e)   # 1 the 178e410 shape: unlanded text pin rides the same commit
    a, e = unlanded_pin_errors([inst('R8', 'CLAIMABLE', [('plans/context/units/u7/REF.md', rb)])], d, {PRE + 'context/units/u7/REF.md': rb})
    ok &= (a == [] and not e)                                                   # 2 landed pin: nothing added
    a, e = unlanded_pin_errors([inst('R8', 'CLAIMABLE', [('plans/context/units/u7/REF.md', '5cc9e14b35ba')])], d, {})
    ok &= (a == [] and len(e) == 1 and 'differs' in e[0])                       # 3 local differs from unlanded pin: refuse
    a, e = unlanded_pin_errors([inst('R8', 'CLAIMABLE', [('plans/context/units/u7/sb.pdf', pb)])], d, {})
    ok &= (a == [] and len(e) == 1 and 'binary' in e[0])                        # 4 unlanded binary pin: refuse
    a, e = unlanded_pin_errors([inst('R8', 'SUBMITTED', [('plans/context/units/u7/REF.md', '5cc9e14b35ba')])], d, {})
    ok &= (a == [] and not e)                                                   # 5 only the CLAIMABLE release moment is gated
    print('unlanded-pin gate', 'PASS 5/5' if ok else 'FAIL')
    return ok

def binary_offenders(paths):
    """BINARY-QUEUE GATE (GATE-BINARY-QUEUE-0643, row 46020; BINARY-ROUTE
    2026-12-16, Noema n-2017): pusher.py now lands queued binary as a
    base64 blob in the same commit, but only instance outputs may ride
    that route -- a PNG under job_instances/<id>/ seals with its
    instance; binary anywhere else still refuses at enqueue (evidence
    png/jpg paths outside instances never land, false landed claim).
    Returns [(path, reason)]."""
    out = []
    for p in paths:
        if os.path.isdir(p):
            cands = [os.path.join(d, x) for d, _, fs in os.walk(p)
                     for x in sorted(fs) if not x.endswith('.pyc')]
        else:
            cands = [p]
        for f in cands:
            if not os.path.isfile(f):
                continue
            if '/job_instances/' in f.replace(os.sep, '/'):
                continue   # BINARY-ROUTE: instance output seals with its instance
            data = open(f, 'rb').read()
            try:
                data.decode('utf-8')
            except UnicodeDecodeError as e:
                out.append((f, f'non-UTF8 at byte {e.start}'))
                continue
            if b'\x00' in data:
                out.append((f, 'NUL byte (binary)'))
    return out

def refuse_binary(job_id, paths):
    """Print the BINARY-QUEUE refusal naming the pusher non-UTF8 skip;
    True when refused."""
    bad = binary_offenders(paths)
    for f, why in bad:
        rel = os.path.relpath(f, L) if f.startswith(os.path.realpath(L)) else f
        print(f'jobcommit: REFUSED {job_id} - binary/non-UTF8 --files entry {rel} ({why}): '
              'the pusher binary route carries only job_instances/<id>/ outputs (sealed with '
              'their instance); binary elsewhere never lands on muse/sz-jobs while QUEUED '
              'counted it; move it under its instance folder, or deliver it via Drive/shared '
              'pack and cite its link/hash in a text file, then commit again')
    return bool(bad)

def test_binary_queue_gate():
    """Planted: loose binary png refused at enqueue (helper + main wiring,
    exit 29 before any job lookup), UTF-8 text passes, and a png under
    job_instances/<id>/ passes (BINARY-ROUTE seals it with its instance)."""
    with tempfile.TemporaryDirectory() as d:
        png = os.path.join(d, 'planted.png')
        open(png, 'wb').write(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\xff\xd8\xff\xe0')
        txt = os.path.join(d, 'planted.md')
        open(txt, 'w', encoding='utf-8').write('# planted text — café ✅\n')
        bad, good = binary_offenders([png]), binary_offenders([txt])
        print('planted binary png:', 'REFUSED' if bad else 'PASSED-BAD', bad)
        print('planted text md:', 'PASS' if not good else 'REFUSED-BAD', good)
        print('planted dir holding png:', 'REFUSED' if binary_offenders([d]) else 'PASSED-BAD')
        rc_bad = main(['PLANTED-BINARY-TEST', 'planted', '--files', png])
        print('planted binary png via main --files: exit', rc_bad, '(want 29)')
        rc_txt = main(['PLANTED-BINARY-TEST', 'planted', '--files', txt])
        print('planted text md via main --files: exit', rc_txt,
              '(want != 29; 1 = no such job, gate passed)')
        inst = os.path.join(d, 'job_instances', 'PLANTED-1', 'P1.png')
        os.makedirs(os.path.dirname(inst))
        open(inst, 'wb').write(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\xff\xd8')
        print('planted instance png:', 'PASS' if not binary_offenders([inst]) else 'REFUSED-BAD')
        ok = bool(bad) and not good and bool(binary_offenders([d])) \
            and not binary_offenders([inst]) \
            and rc_bad == 29 and rc_txt != 29
    print('BINARY-QUEUE-GATE-TEST', 'PASS' if ok else 'FAIL')
    return ok

def control_seal_errors(texts, job_id='', what='', staged=()):
    """CONTROL-ADOPT gate (row 55103, Noema n-1576 v27/v29, Hadi 15:26/15:44):
    adopt, do not re-invent. Any seal: line carried by a ctx row in the commit
    set must validate against plans/context/control/seal_validate.py, and a
    commit message carrying Job-Type:/Seal-* trailers must validate against
    commit_schema_validate.py + job_schemas.json. No seal/trailers = grandfathered
    (existing rows predate the schema); a present-but-non-conforming seal is
    prepared-not-delivered and refuses. lane_filter_inject is adopted via
    --test (its dials feed lane_queue consumers, not the commit door)."""
    errs = []
    cdir = os.path.join(L, 'context', 'control')
    if cdir not in sys.path: sys.path.insert(0, cdir)
    try:
        import seal_validate as _sv
    except Exception as e:
        return [f'control seal validator unreadable: {e}']
    for text in texts:
        for line in re.findall(r'^seal:.*$', text or '', re.M):
            errs += [f'{line.strip()[:80]}: {e}' for e in _sv.validate(line)]
    if what and ('Job-Type:' in what or 'Seal-' in what):
        try:
            import commit_schema_validate as _cv
            reg = _cv.load_registry(os.path.join(cdir, 'job_schemas.json'))
            msg = what if re.match(r'^[A-Z]+-?[0-9][A-Z0-9_-]*\s', what) else f'{job_id} {what}'
            staged_set = set()
            for s in staged:
                staged_set.add(s); staged_set.add(os.path.basename(s))
                staged_set.add('plans/' + s if not s.startswith('plans/') else s)
            e2, _jt = _cv.validate(reg, msg, staged_set)
            errs += e2
        except Exception as e:
            errs.append(f'control commit-schema validator unreadable: {e}')
    return errs

def test_control_gate():
    """Planted: bad seal + bad commit-schema refused, conforming accepted,
    no-seal grandfathered; control selftests seal/filter/commit re-run."""
    bad_seal = control_seal_errors(['seal: type=review verdict=pass ok=5 wrong=0 flip_commit=pending-postgrep'])
    good_seal = control_seal_errors(['seal: type=review verdict=pass ok=5 wrong=0 flip_commit=abc1234'])
    none_seal = control_seal_errors(['status: done\nno seal here'])
    bad_msg = control_seal_errors([], 'JOB-999', 'rotate\n\nJob-Type: hygiene\nCategory: hygiene\nFilm-Delta: film moved\nSchema-Version: 1')
    good_msg = control_seal_errors([], 'JOB-999', 'rotate\n\nJob-Type: hygiene\nCategory: hygiene\nFilm-Delta: none\nSchema-Version: 1')
    ok = bool(bad_seal) and not good_seal and not none_seal and bool(bad_msg) and not good_msg
    print('CONTROL-GATE planted', 'PASS' if ok else 'FAIL', bad_seal, bad_msg)
    for script in ('seal_validate.py', 'lane_filter_inject.py', 'commit_schema_validate.py'):
        r = subprocess.run([sys.executable, os.path.join(L, 'context', 'control', script), '--selftest'],
                           capture_output=True, text=True)
        tail = (r.stdout.strip().splitlines() or [''])[-1]
        print('CONTROL selftest', script, r.returncode, tail)
        ok = ok and r.returncode == 0
    return ok


REMOTE_MAP = os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/remote_map.json')
MIRROR = os.path.expanduser('~/workspace/section-zero/repo')
_remote_map_cache = [None]

def remote_has(rel):
    """Is plans/<rel> on muse/sz-jobs? Read-only, no GitHub call: the pusher's
    remote_map.json (branch head at its last landed cycle) OR the local mirror's
    FETCH_HEAD tree (only when that fetch was muse/sz-jobs). Either source saying
    yes queues a deletion -- the pusher re-checks against the live head at push
    time, so a stale yes is a no-op there; a stale no refuses loudly here and the
    caller requeues after a fetch, never a silent drop."""
    if _remote_map_cache[0] is None:
        try: _remote_map_cache[0] = json.load(open(REMOTE_MAP))
        except Exception: _remote_map_cache[0] = {}
    if (PRE + rel) in _remote_map_cache[0]:
        return True
    try:
        fh = open(os.path.join(MIRROR, '.git', 'FETCH_HEAD')).read()
        if f"branch '{BR}'" not in fh:
            return False
        r = subprocess.run(['git', '-C', MIRROR, 'ls-tree', 'FETCH_HEAD', '--', PRE + rel],
                           capture_output=True, text=True, timeout=15)
        return bool(r.stdout.strip())
    except Exception:
        return False

def classify_extra(extra, remote_has_fn=None):
    """Split --files paths into (present, deletes, missing_everywhere).
    DELETE-QUEUE (2026-12-15): the old `[p for p in extra if os.path.exists(p)]`
    silently dropped locally-deleted paths, so deletions queued twice (the 4
    retired TLDR drafts) never reached git and QUEUED under-counted. A missing
    path that is on the branch is a deletion; missing everywhere is a caller
    error refused by name (exit 33), never dropped."""
    present, deletes, missing = [], [], []
    for p in extra:
        if os.path.exists(p):
            present.append(p); continue
        rel = os.path.relpath(p, os.path.realpath(L))
        if rel.startswith('..'):
            missing.append(p); continue
        (deletes if (remote_has_fn or remote_has)(rel) else missing).append(p)
    return present, deletes, missing

LIVE_LIFECYCLES = ('CLAIMED', 'RUNNING', 'SUBMITTED', 'IN_REVIEW')
_INST_REL = re.compile(r'^job_instances/[^/]+\.md$')

def _lifecycle_of(text):
    """(lifecycle, claimed_by) from instance front matter (head fallback)."""
    m = re.match(r'---\n(.*?)\n---', text or '', re.S)
    fm = m.group(1) if m else (text or '')[:4000]
    lc = re.search(r'^lifecycle:\s*["\']?([A-Z_]+)', fm, re.M)
    by = re.search(r'^claimed_by:\s*["\']?([^"\'\n]*)', fm, re.M)
    return (lc.group(1) if lc else ''), (by.group(1).strip() if by else '')

def remote_instance_state(rel):
    """Freshest readable branch state of job_instances/<id>.md:
    (lifecycle, claimed_by, source) or None when no source can read it.
    Sources: mirror FETCH_HEAD (only when that fetch was muse/sz-jobs),
    then the pusher remote_map sha + blob cache. Read-only, no GitHub."""
    if not _INST_REL.match(rel): return None
    try:
        fh = open(os.path.join(MIRROR, '.git', 'FETCH_HEAD')).read()
        if f"branch '{BR}'" in fh:
            r = subprocess.run(['git', '-C', MIRROR, 'show', f'FETCH_HEAD:{PRE}{rel}'],
                               capture_output=True, text=True, timeout=15)
            if r.returncode == 0 and r.stdout:
                lc, by = _lifecycle_of(r.stdout)
                return lc, by, 'fresh git FETCH_HEAD'
    except Exception:
        pass
    try:
        if _remote_map_cache[0] is None:
            _remote_map_cache[0] = json.load(open(REMOTE_MAP))
        sha = _remote_map_cache[0].get(PRE + rel)
        cache = os.path.join(os.path.dirname(REMOTE_MAP), 'cache', sha or '')
        if sha and os.path.exists(cache):
            lc, by = _lifecycle_of(open(cache, errors='ignore').read())
            return lc, by, 'pusher remote_map+cache'
    except Exception:
        pass
    return None

def live_delete_offenders(delete_rels, state_fn=None):
    """DELETE-LIVE GATE (W1DEL-1556a/1557a, 2026-12-17): the delete batch
    deleted OPS-LANE-WAKEUP-ravi-R6 while Context-1555 had CLAIMED it
    (CLAIM-Context-1555 queued 23 s earlier) and its seal then hit
    FileNotFound. Refuse queueing a deletion of any instance whose fresh
    lifecycle is CLAIMED/RUNNING/SUBMITTED/IN_REVIEW. BLOCKED/HELD/
    CLAIMABLE/PENDING/DONE stay deletable (the batch-flaw rule deletes
    BLOCKED batches). Unknown state passes HERE (a stale/absent mirror
    must not block legit deletes on either side); the pusher re-checks
    against the live head at push time and fails closed there.
    Returns [(rel, lifecycle, claimed_by, source)]."""
    out = []
    for rel in delete_rels:
        if not _INST_REL.match(rel): continue
        st = (state_fn or remote_instance_state)(rel)
        if st and st[0] in LIVE_LIFECYCLES:
            out.append((rel, st[0], st[1], st[2]))
    return out

def test_delete_live_gate():
    """Planted both ways: every live lifecycle refuses; BLOCKED/HELD/
    CLAIMABLE/PENDING/DONE/unknown/non-instance/.files deletes pass."""
    states = {'job_instances/A-ravi-R1.md': ('CLAIMED', 'Context-1555', 'planted'),
              'job_instances/B-ravi-R1.md': ('RUNNING', 'TestB-1', 'planted'),
              'job_instances/C-ravi-R1.md': ('SUBMITTED', 'TestB-1', 'planted'),
              'job_instances/D-ravi-R1.md': ('IN_REVIEW', 'TestB-1', 'planted'),
              'job_instances/E-ravi-R1.md': ('BLOCKED', 'TestB-0', 'planted'),
              'job_instances/F-ravi-R1.md': ('HELD', '', 'planted'),
              'job_instances/G-ravi-R1.md': ('CLAIMABLE', '', 'planted'),
              'job_instances/H-ravi-R1.md': ('DONE', 'TestB-1', 'planted')}
    rels = list(states) + ['job_instances/UNKNOWN-ravi-R1.md',
                           'job_instances/A-ravi-R1.files/submit.md', 'hq/note.md']
    got = live_delete_offenders(rels, state_fn=lambda r: states.get(r))
    ok = [g[0] for g in got] == rels[:4] and got[0][1:] == ('CLAIMED', 'Context-1555', 'planted')
    ok = ok and _lifecycle_of("---\nlifecycle: CLAIMED\nclaimed_by: Context-1555\n---\n") == ('CLAIMED', 'Context-1555')
    ok = ok and _lifecycle_of("---\nlifecycle: BLOCKED\nclaimed_by: ''\n---\n") == ('BLOCKED', '')
    # main-level plant: queueing the delete of a CLAIMED instance exits 37
    # before anything enqueues; the same delete at BLOCKED passes the gate.
    import contextlib, io
    global L, LOG
    with tempfile.TemporaryDirectory() as d:
        old_L, old_LOG, old_rh, old_ris = L, LOG, remote_has, remote_instance_state
        old_q = (gitq.L, gitq.QD, gitq.QUEUE, gitq.LOCK)
        L, LOG = d + '/', os.path.join(d, 'jobcommit.log')
        gitq.L = d + '/'; gitq.QD = d + '/gitq/'
        gitq.QUEUE = gitq.QD + 'QUEUE.jsonl'; gitq.LOCK = gitq.QD + 'QUEUE.lock'
        globals()['remote_has'] = lambda rel: True
        try:
            for lc, want in (('CLAIMED', 37), ('BLOCKED', None)):
                globals()['remote_instance_state'] = \
                    lambda rel, lc=lc: (lc, 'Context-1555', 'planted')
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = main(['PLANTED-DEL', 'planted delete', '--files',
                               'plans/job_instances/A-ravi-R1.md'])
                ok = ok and (rc == want if want else rc != 37) \
                    and (want is None or 'A-ravi-R1' in buf.getvalue())
        finally:
            L, LOG = old_L, old_LOG
            gitq.L, gitq.QD, gitq.QUEUE, gitq.LOCK = old_q
            globals()['remote_has'], globals()['remote_instance_state'] = old_rh, old_ris
    print('DELETE-LIVE-GATE-TEST', 'PASS' if ok else f'FAIL {got}')
    return ok

def test_plans_root():
    """Planted (watchdog1548): env override wins; relative derivation from
    a lane-sync tree names that tree, never the hardcoded polish path;
    jobcommit and gitq agree."""
    ok = plans_root({'SZ_PLANS_ROOT': '/tmp/some/plans'}) == '/tmp/some/plans/'
    ok = plans_root({}, here='/wake/repo/section-zero/jobs/plans/context') == \
        '/wake/repo/section-zero/jobs/plans/' and ok
    ok = 'polish' not in plans_root({}, here='/wake/plans/context') and ok
    ok = gitq.plans_root({}, here='/wake/plans/context') == \
        plans_root({}, here='/wake/plans/context') and ok
    print('planted plans_root env/relative/no-polish/gitq-agree:',
          'PASS' if ok else 'FAIL')
    return ok

def test_delete_queue():
    """Planted: deletion of an existing remote path queues as deletes, a
    missing-everywhere path is refused by name (exit 33 via main), a normal
    add is unchanged. Temp tree + temp queue only; no GitHub, nothing queued
    in the real QUEUE.jsonl."""
    import contextlib, io
    global L, LOG
    results = {}
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'job_types', 'tldr'))
        keep = os.path.join(d, 'keep.md'); open(keep, 'w').write('# keep\n')
        gone = os.path.join(d, 'job_types', 'tldr', 'TLDR-MAIN.md')   # deleted locally
        nowhere = os.path.join(d, 'no-such-file-xyz.md')
        old_L, old_LOG = L, LOG
        old_q = (gitq.L, gitq.QD, gitq.QUEUE, gitq.LOCK)
        L, LOG = d + '/', os.path.join(d, 'jobcommit.log')
        gitq.L = d + '/'; gitq.QD = d + '/gitq/'
        gitq.QUEUE = gitq.QD + 'QUEUE.jsonl'; gitq.LOCK = gitq.QD + 'QUEUE.lock'
        try:
            fake_remote = lambda rel: rel == 'job_types/tldr/TLDR-MAIN.md'
            present, deletes, missing = classify_extra([keep, gone, nowhere], fake_remote)
            results['classify'] = (present == [keep] and deletes == [gone] and missing == [nowhere])
            print('planted classify present/delete/missing:', 'PASS' if results['classify'] else 'FAIL',
                  [os.path.basename(x) for x in present + deletes + missing])
            e = gitq.enqueue('PLANTED-DELETE', 'report/done: planted', 'ravi', [keep], deletes=[gone])
            queued = [json.loads(l) for l in open(gitq.QUEUE)]
            results['enqueue'] = (e['files'] == ['keep.md']
                                  and e['deletes'] == ['job_types/tldr/TLDR-MAIN.md']
                                  and queued[0]['deletes'] == e['deletes'])
            print('planted enqueue files+deletes:', 'PASS' if results['enqueue'] else 'FAIL', e['files'], e['deletes'])
            e2 = gitq.enqueue('PLANTED-ADD', 'report/done: planted add', 'ravi', [keep])
            results['add'] = e2['files'] == ['keep.md'] and e2['deletes'] == []
            print('planted normal add unchanged:', 'PASS' if results['add'] else 'FAIL', e2['files'], e2['deletes'])
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(['PLANTED-DELETE', 'planted', '--files', 'plans/no-such-file-xyz.md'])
            out = buf.getvalue()
            results['refuse'] = rc == 33 and 'no-such-file-xyz.md' in out
            print('planted missing-everywhere via main: exit', rc, '(want 33, path named)',
                  'PASS' if results['refuse'] else 'FAIL ' + out.strip())
        finally:
            L, LOG = old_L, old_LOG
            gitq.L, gitq.QD, gitq.QUEUE, gitq.LOCK = old_q
    ok = all(results.values()) and len(results) == 4
    print('DELETE-QUEUE-TEST', 'PASS' if ok else 'FAIL')
    return ok


# ROWLESS (PAPER-2015, Hadi 19:51 effective-not-busy): a commit whose files are only
# catalog work -- type/review/resp/_later/_plan_jobs/claim-lock files under job_types/,
# shared scripts (*.py outside jobs/ and job_instances/), inbox_ravi notes, lane TLDR
# reports + session logs (hq/lane_tldr/, incl. picked-none wakes with no job row),
# and instance stamp files (job_instances/<instance>.md, lifecycle/times only) -- needs no
# plans/jobs/ctx row: the lock + the file are the record. Plan drafts (plan/)
# and hq/FOCUS.md are the same paperwork class (wake2044: a catalog commit
# carrying the plan status + FOCUS census was refused rowless and would have
# needed a ctx row for two status lines). Instance folders
# (job_instances/<instance>/... mint/production output), production rows (jobs/),
# beat/context files keep the row requirement.
ROWLESS_OK = (re.compile(r'^job_types/(?!.*job_instances/).+'),
              re.compile(r'^hq/inbox_ravi/r-\d+\.md$'),
              re.compile(r'^hq/inbox_ravi/_alloc/r-\d+\.lock$'),  # alloc lock rides its note rowless (batch-gate pairing, n-2036)
              re.compile(r'^hq/lane_(?:tldr|wakeup)/[A-Za-z0-9_./-]+\.(?:md|session\.log)$'),
              re.compile(r'^hq/FOCUS\.md$'),
              re.compile(r'^hq/HADI_SHARED\.jsonl$'),
              re.compile(r'^hq/asks\.jsonl$'),  # D49 ask ledger (asks.py is the only writer), rowless
              re.compile(r'^hq/HQ\.json$'),  # HQ-CORRUPT-0416: append-only lane log (hq_append.py is the only writer); repair commit refused 'no job file' without this
              re.compile(r'^hq/RAVI_MISTAKES\.md$'),  # 03:13 UUID + film-output entries refused 'no job file' (MAIN-0255c); a mistake log is paperwork, rowless  # Hadi 00:21: every Hadi message shared with Noema, ledger rowless
              re.compile(r'^plan/[A-Za-z0-9_./-]+\.md$'),
              re.compile(r'^plan/glossary\.json$'),  # 1644 SPEC-1640a refused: glossary refresh (json+md+spec) is paperwork, rowless
              re.compile(r'^plan/deviation_queue\.json$'),  # A-13 DEV-1811c refused: deviation re-rank queue (deviation job is the only writer), exact path rowless
              re.compile(r'^plan/calibration/C173/verdict-[A-Z0-9-]+\.json$'),  # W3 C173: cal_verdict.py is the only writer of verdict records; score --write refused rowless 'no job file' 2026-12-17, exact path class rowless
              re.compile(r'^plan/calibration/C173/fills_(?:ravi|noema)/[A-Za-z0-9_.-]+\.json$'),  # W9 C173: CAL mint fills are calibration paperwork beside the verdict records; CAL2 fills refused rowless 'no job file' 2026-12-17, exact path class rowless
              re.compile(r'^job_instances/[^/]+\.md$'),
              re.compile(r'^job_instances/(?!\.\./)[^/]+/(?!instance\.md$)[A-Za-z0-9_./-]+$'),  # 2350 F2: instance deliverable rowless (0100 F3: .txt briefs); A-237: ENGPIN seal_manifest queues instance + every owned output (render .png, .pdf, .files/ sidecars) under ENG-seal-<ts>, so any ext under job_instances/<iid>/ or <iid>.files/ is rowless -- json|md|txt only refused the 0241 LEGIBILITY seal 'no job file ENG-seal-02492159' and restored CLAIMED. Binary still gated by BINARY-ROUTE to this tree.
              re.compile(r'^hq/inbox_ravi/[A-Za-z0-9_.-]+-submit\.md$'),  # 2350 F2: submit note rowless
              re.compile(r'^hq/_workclaims/[a-z0-9][a-z0-9-]*\.lock$'),  # MAIN-1905r: rule 16 demands the work-claim lock in the same commit set, yet the lock itself was refused rowless (lane_wake edit unpushable)
              re.compile(r'^context/assets/registry(-test-(ravi|noema))?\.json$'),  # MAIN-1743a: asset registry + per-side test copies (r-1230/n-2251) are job-system state; seed/entry commits refused rowless without this
              re.compile(r'^hq/DEADLINE\.json$'),  # C450/R-112: deadline-mode record (deadline_gate.py is the only writer), exact path rowless
              re.compile(r'^hq/DEADLINE_MODE\.md$'),  # C450/R-112: deadline-mode hook doc beside the gate, exact path rowless
              re.compile(r'^core/jobs/adopted_kind_exemptions\.json$'),  # C102/A-1159: adopted kind/children exemption list beside jobs.py/batch_gate.py, exact path rowless
              re.compile(r'^context/pusher_supervise\.sh$'),  # A-446: pusher supervisor/watchdog script, same shared-script class as *.py; watchdog fix refused rowless 'no job file' 2026-12-17, exact path rowless
              re.compile(r'^(?!jobs/|job_instances/|context/B\d)[A-Za-z0-9_./-]+\.py$'))


# NOEMA-SUBMIT (TLDR-1751e): Ravi running a Noema-side copy (Hadi 17:15, fix
# don't wait) writes the type's submit record to hq/inbox_noema/<iid>-submit.md,
# the mirror of the inbox_ravi submit route. Path shape alone is not enough
# (her inbox is hers): rowless only when job_instances/<iid>.md is a real
# instance with that instance_id and a non-empty claimed_by. Her n-notes stay
# refused. The instance text comes from the same --files set first, else the tree.
NOEMA_SUBMIT_RX = re.compile(r'^hq/inbox_noema/([A-Za-z0-9_.-]+)-submit\.md$')
_UNCLAIMED = {'', "''", '""', 'null', 'none', '~'}


def noema_submit_ok(rel, read_instance=None):
    m = NOEMA_SUBMIT_RX.match(rel)
    if not m:
        return False
    iid = m.group(1)
    if read_instance is None:
        def read_instance(i):
            try:
                return open(os.path.join(L, 'job_instances', i + '.md'), encoding='utf-8').read()
            except OSError:
                return None
    text = read_instance(iid)
    if not text:
        return False
    idm = re.search(r'^instance_id:\s*(\S+)\s*$', text, re.M)
    cbm = re.search(r'^claimed_by:\s*(.*?)\s*$', text, re.M)
    return bool(idm and idm.group(1).strip('\'"') == iid and cbm
                and cbm.group(1).strip().lower() not in _UNCLAIMED)


def rowless_ok(rels, read_instance=None):
    """True when every path (relative to plans/) is catalog work allowed without a ctx row."""
    if not rels:
        return False
    return all(not r.startswith('..')
               and (any(rx.match(r) for rx in ROWLESS_OK) or noema_submit_ok(r, read_instance))
               for r in rels)


def test_rowless():
    ok = True
    def case(label, cond):
        nonlocal ok
        ok = ok and bool(cond); print(('PASS ' if cond else 'FAIL ') + 'rowless: ' + label)
    case('review + lock allowed', rowless_ok(['job_types/_reviews/X-ravi-r3.md',
                                              'job_types/_claims/locks/X.review.v4.lock']))
    case('type + _later + script + inbox note allowed', rowless_ok(
        ['job_types/json/X.md', 'job_types/_later/X.md', 'core/jobs/note_check.py', 'hq/inbox_ravi/r-900.md']))
    case('empty set refused', not rowless_ok([]))
    case('hadi share ledger allowed, other jsonl refused', rowless_ok(['hq/HADI_SHARED.jsonl', 'hq/share_hadi.py'])
         and not rowless_ok(['hq/OTHER.jsonl']))
    case('D49 ask ledger allowed, look-alike refused', rowless_ok(['hq/asks.jsonl', 'hq/asks.py'])
         and not rowless_ok(['hq/asks.jsonl.bak']) and not rowless_ok(['hq/x/asks.jsonl']))
    case('instance stamp allowed', rowless_ok(['job_instances/X-1.md',
                                               'context/jobcommit.py']))
    case('registry + test copies allowed, other context json refused', rowless_ok(
        ['context/assets/registry.json','context/assets/registry-test-ravi.json',
         'context/assets/registry-test-noema.json','job_instances/X-1.md'])
        and not rowless_ok(['context/assets/other.json']))
    case('deadline record+doc allowed, look-alike refused', rowless_ok(
        ['hq/DEADLINE.json', 'hq/DEADLINE_MODE.md', 'hq/deadline_gate.py'])
        and not rowless_ok(['hq/DEADLINE.json.bak']))
    case('glossary refresh allowed, other plan json refused', rowless_ok(
        ['plan/glossary.json','plan/GLOSSARY.md','plan/WORKFLOW_SPEC.md'])
        and not rowless_ok(['plan/other_queue.json']))
    case('deviation queue exact allowed, look-alikes refused (A-13)', rowless_ok(
        ['plan/deviation_queue.json','plan/DEVIATION_TOP10.md','hq/asks.jsonl'])
        and not rowless_ok(['plan/deviation_queue.json.bak'])
        and not rowless_ok(['plan/x/deviation_queue.json'])
        and not rowless_ok(['plan/deviation_queue2.json'])
        and not rowless_ok(['plan/xdeviation_queue.json'])
        and rowless_ok(['core/jobs/lane_wake.py', 'hq/_workclaims/lane-wake.lock'])   # MAIN-1905r plant: work-claim lock rides rowless
        and not rowless_ok(['hq/_workclaims/x/lane-wake.lock'])
        and not rowless_ok(['hq/_workclaims/Lane_Wake.lock'])
        and not rowless_ok(['hq/_workclaims/lane-wake.lock.bak']))
    case('plan + FOCUS allowed', rowless_ok(['plan/first-run-campaign-draft.md',
                                            'hq/FOCUS.md', 'hq/inbox_ravi/r-884.md']))
    case('C173 verdict allowed, look-alikes refused', rowless_ok(
        ['plan/calibration/C173/verdict-PDF-PANEL-IMAGE.json'])
        and not rowless_ok(['plan/calibration/C173/verdict-PDF-PANEL-IMAGE.json.bak'])
        and not rowless_ok(['plan/calibration/verdict-PDF-PANEL-IMAGE.json'])
        and not rowless_ok(['plan/calibration/C173/other.json']))
    case('lane TLDR + session log + resp allowed', rowless_ok(
        ['hq/lane_tldr/Context/20261215-2310.md',
         'hq/lane_tldr/Context/20261215-2310.session.log',
         'hq/lane_tldr/Context/20261215-2310-resp.md',
         'hq/lane_tldr/Context/20261215-2310-resp.session.log']))
    case('instance deliverable + submit note allowed', rowless_ok(
        ['job_instances/X-1.md', 'job_instances/X-1/segments.json',
         'hq/inbox_ravi/X-1-submit.md', 'hq/lane_tldr/Context/20261215-2350.md']))
    case('instance txt briefs/prompts allowed (0100 F3 shape)', rowless_ok(
        ['job_instances/X-1.md', 'job_instances/X-1/draft.json',
         'job_instances/X-1/briefs/P1.txt', 'job_instances/X-1/briefs/P1.prompt.txt',
         'hq/lane_tldr/Context/20261216-0100.md',
         'hq/lane_tldr/Context/20261216-0100.session.log']))
    case('ENGPIN seal set with renders rowless, png outside instance tree refused (A-237)', rowless_ok(
        ['job_instances/PDF-LEGIBILITY-U11-ravi-R9.md',
         'job_instances/PDF-LEGIBILITY-U11-ravi-R9/checklist.json']
        + [f'job_instances/PDF-LEGIBILITY-U11-ravi-R9/render-{i}.png' for i in range(1, 6)]
        + ['hq/inbox_ravi/PDF-LEGIBILITY-U11-ravi-R9-submit.md',
           'job_instances/X-1.files/P1-plate.png', 'job_instances/X-1/unit.pdf'])
        and not rowless_ok(['job_instances/render-1.png'])
        and not rowless_ok(['hq/render-1.png'])
        and not rowless_ok(['job_instances/X-1/instance.md'])
        and not rowless_ok(['job_instances/../hq/render-1.png']))
    case('RAVI_MISTAKES rowless, other hq md + lookalike refused', rowless_ok(['hq/RAVI_MISTAKES.md'])
         and not rowless_ok(['hq/RAVI_MISTAKES.md.bak']) and not rowless_ok(['hq/OTHER_MISTAKES.md']))
    case('pusher_supervise.sh exact allowed, look-alikes refused (A-446)', rowless_ok(
        ['context/pusher_supervise.sh'])
        and not rowless_ok(['context/pusher_supervise.sh.bak'])
        and not rowless_ok(['context/x/pusher_supervise.sh'])
        and not rowless_ok(['context/other.sh']))
    case('hq other refused', not rowless_ok(['hq/NUMBERS.json']))
    case('HQ.json append log rowless, lookalikes refused (HQ-CORRUPT-0416)',
         rowless_ok(['hq/HQ.json', 'context/hq_append.py', 'context/jobcommit.py'])
         and not rowless_ok(['hq/HQ.json.bak']) and not rowless_ok(['hq/HQ2.json']))
    case('lane TLDR non-report refused', not rowless_ok(['hq/lane_tldr/Context/state.json']))
    case('lane WAKEUP report rowless (Hadi 22:19-22:22 rename)', rowless_ok(['hq/lane_wakeup/Context/20261216-2230.md', 'hq/lane_wakeup/Context/20261216-2230.session.log']))
    case('lane WAKEUP non-report refused', not rowless_ok(['hq/lane_wakeup/Context/state.json']))
    case('job instance refused', not rowless_ok(['job_types/_reviews/X.md', 'job_instances/X-1/instance.md']))
    case('production row refused', not rowless_ok(['jobs/ctx/123.md']))
    case('beat file refused', not rowless_ok(['context/B036.md']))
    case('unit/compartment json refused', not rowless_ok(['context/compartments/unit-04.json']))
    case('python under jobs/ refused', not rowless_ok(['jobs/tool.py']))
    case('noema inbox refused (hers, not ours)', not rowless_ok(['hq/inbox_noema/n-1.md']))
    _inst = {'X-noema-R1': 'instance_id: X-noema-R1\nlifecycle: SUBMITTED\nclaimed_by: Ravi-leg-1737\n',
             'Y-noema-R1': "instance_id: Y-noema-R1\nlifecycle: CLAIMABLE\nclaimed_by: ''\n",
             'Z-noema-R1': 'instance_id: OTHER-R9\nclaimed_by: Forward-1654\n'}
    _rd = _inst.get
    case('noema submit for real claimed instance rowless', rowless_ok(
        ['job_instances/X-noema-R1.md', 'job_instances/X-noema-R1/report.json',
         'hq/inbox_noema/X-noema-R1-submit.md'], _rd))
    case('noema submit for unclaimed instance refused',
         not rowless_ok(['hq/inbox_noema/Y-noema-R1-submit.md'], _rd))
    case('noema submit for missing instance refused',
         not rowless_ok(['hq/inbox_noema/GHOST-R1-submit.md'], _rd))
    case('noema submit with mismatched instance_id refused',
         not rowless_ok(['hq/inbox_noema/Z-noema-R1-submit.md'], _rd))
    case('noema submit lookalikes refused', not rowless_ok(['hq/inbox_noema/X-noema-R1-submit.md.bak'], _rd)
         and not rowless_ok(['hq/inbox_noema/sub/X-noema-R1-submit.md'], _rd)
         and not rowless_ok(['hq/inbox_noema/X-noema-R1-submit.json'], _rd))
    case('path escaping plans/ refused', not rowless_ok(['../x.py']))
    case('inbox note + alloc lock rowless', rowless_ok(
        ['hq/inbox_ravi/r-900.md', 'hq/inbox_ravi/_alloc/r-900.lock']))
    return ok


# BATCH-GATE MIRROR (r-955/n-2035/n-2036): Noema's batch route refuses alloc
# pairing + duplicate inbox id via core/jobs/batch_gate.validate against the
# push-time tree; Ravi's route (this file -> gitq -> pusher) had neither, so
# an r-note could queue without its _alloc lock or with an id already used
# under another slug. Reuse the shared validate() (imported, not copied) at
# enqueue time: existing tree = pusher remote_map (last landed head) plus
# the local inbox listing (a twin created locally but not yet landed still
# collides), minus the manifest itself (a note never twins/exempts itself;
# only the remote map can exempt an already-landed note). Ids compare as
# integers, case-insensitively, intra-manifest twins included -- all inside
# validate(). Scope was pairing/dup/alloc only; lane resp bound shape
# added tldr0241 (OPS-LANE-RESPOND r4, batch_gate queueR160 rule 4):
# a NEW hq/lane_tldr/<lane>/<stamp>-resp.md must carry exactly one each
# of picked:/tldr_commit:/agent_session:/session_log:, content read from
# the local file (unreadable = unproven refusal); landed resp exempt.
# Push-time recheck: pusher.plan_batch already refuses an
# exact-path inbox overwrite against the commit-head map
# (inbox_create_only_offender); a twin-slug/pairing recheck there is NOT in
# this file and remains owed in pusher.py.
_INBOX_GATE_RX = re.compile(r'^hq/inbox_(?:ravi|noema)/(?:_alloc/)?[nr]-\d+(?:-[^/]*)?\.(?:md|lock)$', re.I)
_LANE_RESP_GATE_RX = re.compile(r'^hq/lane_(?:tldr|wakeup)/[^/]+/[^/]+-resp\.md$')

def _batch_gate_module():
    import importlib.util
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
                     'core', 'jobs', 'batch_gate.py')
    spec = importlib.util.spec_from_file_location('batch_gate', p)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def _landed_content(rel):
    """Best-effort landed text of plans/<rel> from the local mirror's
    FETCH_HEAD (only when that fetch was muse/sz-jobs, as remote_has);
    None when unavailable -- callers must not refuse on unproven alone."""
    try:
        fh = open(os.path.join(MIRROR, '.git', 'FETCH_HEAD')).read()
        if f"branch '{BR}'" not in fh:
            return None
        r = subprocess.run(['git', '-C', MIRROR, 'show', 'FETCH_HEAD:' + PRE + rel],
                           capture_output=True, text=True, timeout=5)
        return r.stdout if r.returncode == 0 else None
    except Exception:
        return None

def _receipt_head():
    """Branch head at queue receipt from the local mirror's FETCH_HEAD
    (only when that fetch was muse/sz-jobs); None when unprovable --
    batch_gate rule 35 then refuses an unlabelled ledger quote."""
    try:
        fh = open(os.path.join(MIRROR, '.git', 'FETCH_HEAD')).read()
        if f"branch '{BR}'" not in fh:
            return None
        sha = fh.split()[0]
        return sha if re.fullmatch(r'[0-9a-f]{40}', sha) else None
    except Exception:
        return None

def inbox_batch_gate_errors(rels, existing=None, local_rels=None, contents=None,
                            existing_contents=None, head=None):
    """[refusal] for plans/-relative rels in one commit set, [] when clean.
    existing: PRE-prefixed remote paths (None = pusher remote_map);
    local_rels: plans/-relative inbox paths on disk (None = scan L);
    contents: {plans/-relative path: text} for tests (None = read L);
    existing_contents: {plans/-relative path: landed text} for tests
    (None = best-effort mirror FETCH_HEAD read, rule 16 lock expiry)."""
    def _content(r):
        if contents is not None:
            return contents.get(r)
        try:
            return open(os.path.join(L, r), errors='ignore').read()
        except OSError:
            return None
    def _existing():
        nonlocal existing
        if existing is None:
            if _remote_map_cache[0] is None:
                try: _remote_map_cache[0] = json.load(open(REMOTE_MAP))
                except Exception: _remote_map_cache[0] = {}
            existing = set(_remote_map_cache[0])
        return existing
    bg = _batch_gate_module() if rels else None
    manifest = [PRE + r for r in rels]
    # RULE-15 MIRROR (TLDR-1757m, Noema n-2250): batch_gate.pipeline_errs
    # refuses a PIPELINE.md carrying != 1 '# PIPELINE' header (spliced
    # generations); Ravi's route never ran it. Absent content = unproven
    # refusal inside pipeline_errs.
    pipe_errs = []
    if 'plan/PIPELINE.md' in rels:
        _c = _content('plan/PIPELINE.md')
        _pc = {PRE + 'plan/PIPELINE.md': _c} if _c is not None else {}
        pipe_errs = [e.replace(PRE, 'plans/') for e in
                     bg.pipeline_errs([PRE + 'plan/PIPELINE.md'], _pc)]
    # RULES 16-20 MIRRORS (MAIN-1902j, Noema n-2276/n-2279; rule 19
    # objquest23, rule 20 objquest27): reuse the
    # shared batch_gate checks (imported, not copied) at enqueue time.
    # 16 work-claim pairing: a singleton shared object (OBJECT_DASHBOARD,
    # OBJECT_REGISTER, batch_gate, lane_wake, jobs engine) needs its
    # hq/_workclaims/<slug>.lock in the same commit set, lock JSON valid
    # and slug/stream-bound; an unexpired lock held by another stream
    # refuses when the landed lock text is provable (existing_contents
    # in tests, mirror FETCH_HEAD in the real path; unprovable expiry
    # never refuses alone). 17 note action binding: a NEW inbox_noema
    # note needs exactly one found: and one did: bound to a manifest/tree
    # path, note id or commit hex (exact batch_gate scope; r-notes and
    # share_hadi notes are not bound here). 18 expiry binding: a .py
    # carrying a temporary degradation needs exactly one expiry: line,
    # future ISO or 'when <path> lands' with the event still pending;
    # batch_gate.py and this file are exempt (both carry the plants).
    # 19 append-only registry: a context/assets/registry*.json commit
    # must preserve every landed entry verbatim (queueR312 clobber
    # class); overwrite without provable landed content refuses.
    # 20 checker-without-consumer: a NEW core/jobs/<name>_check(s).py
    # must land with an executable consumer naming it in the same
    # commit set (queueR323; mirror_check REQUIRED named this route
    # hole live until objquest27 wired it).
    # 21 input-landed: a CLAIMABLE instance's source pins must be
    # landed at the pinned blob or ride the same commit set (r-1330
    # guard, mirrored objquest28; this route also auto-adds unlanded
    # text pins in unlanded_pin_errors, the shared check refuses).
    # 29 estimated_minutes (TLDR-1417g, Noema n-2957): an instance's
    # estimate, when present, must be a bare positive integer -- the
    # picker sorts the raw value, so soon/1.5/true/0/-5/'8' crash or
    # distort pickup lane-wide; absent stays allowed (picker default).
    mirror_errs = []
    if bg is not None:
        _singleton_rels = {k[len('plans/'):] for k in bg.SINGLETONS}
        _locks = [r for r in rels if bg.WORKCLAIM_RX.search(PRE + r)]
        _noema_notes = [r for r in rels
                        if re.match(r'hq/inbox_noema/n-\d+(?:-[^/]*)?\.md$', r, re.I)]
        _pys = [r for r in rels if r.endswith('.py')
                and r not in ('context/jobcommit.py', 'core/jobs/batch_gate.py')]
        _registries = [r for r in rels if bg.REGISTRY_RX.search(PRE + r)]
        _checkers = [r for r in rels if bg.CHECKER_RX.search(PRE + r)]
        _instances = [r for r in rels if bg.INSTANCE_RX.search(PRE + r)]
        _consumer_cands = [r for r in rels if r.endswith('.py')
                           or (r.startswith('job_types/') and r.endswith('.md'))]
        _cmap = {}
        # BACKLOG-W13: every manifest rel's content, not just the checked
        # kinds -- pin_landed_errs (rule 21) proves a pin rides this commit
        # by looking up the pinned path's content in the map; omitting a
        # riding REF.md refused an honest CLAIMABLE mint at enqueue.
        for r in dict.fromkeys(_locks + _noema_notes + _pys + _registries
                               + _consumer_cands + _instances + list(rels)):
            _c = _content(r)
            if _c is not None:
                _cmap[PRE + r] = _c
        # Rule 46 (C475/A-1480): unit lock enforcement at enqueue. Supply
        # lock-record text (manifest copy via _cmap, else local, else
        # landed) for every unit touched, so batch_gate can refuse a
        # fake LOCKED record and direct edits to a locked unit without an
        # A/B record; draft units (U1/U2 A/B era) pass untouched.
        _ul_units = set()
        for r in rels:
            _m = re.search(r'(?:context/units/(unit-\d+)/|context/locks/(unit-\d+)\.)', r)
            if _m:
                _ul_units.add(_m.group(1) or _m.group(2))
        if _ul_units:
            _ul_ec = {}
            for _u in sorted(_ul_units):
                _lr = f'context/locks/{_u}.LOCK.json'
                if PRE + _lr not in _cmap:
                    _c = _content(_lr)
                    if _c is not None:
                        _cmap[PRE + _lr] = _c
                if existing_contents is not None and _lr in existing_contents:
                    _ul_ec[PRE + _lr] = existing_contents[_lr]
                elif existing_contents is None:
                    _old = _landed_content(_lr)
                    if _old is not None:
                        _ul_ec[PRE + _lr] = _old
            mirror_errs += [e.replace(PRE, 'plans/') for e in
                            bg.unit_lock_errs(manifest, _existing(), _cmap,
                                              _ul_ec or None)]
        if _locks or _registries or any(r in _singleton_rels for r in rels):
            _ec = {}
            for r in _locks + _registries:
                if existing_contents is not None:
                    if r in existing_contents:
                        _ec[PRE + r] = existing_contents[r]
                elif PRE + r in _existing():
                    _old = _landed_content(r)
                    if _old is not None:
                        _ec[PRE + r] = _old
            mirror_errs += bg.workclaim_errs(manifest, _existing(), _cmap, _ec)
            if _registries:
                mirror_errs += bg.registry_errs(manifest, _existing(), _cmap, _ec)
        if _noema_notes:
            _ex = _existing()
            for r in _noema_notes:
                if PRE + r not in _ex and PRE + r not in _cmap:
                    mirror_errs.append(
                        f'note action-binding check unproven (no content given, rule 17): {PRE + r}')
            mirror_errs += bg.note_action_errs(manifest, _ex, _cmap)
        if _pys and any(bg.TEMP_RX.search(_cmap.get(PRE + r, '')) for r in _pys):
            mirror_errs += bg.expiry_errs(manifest, _existing(), _cmap)
        if _checkers:
            # Empty tree here = remote_map unavailable, not the gh_batch
            # pre-flight shape consumer_errs passes on set(): pass None
            # so an unprovable new-vs-existing checker refuses (rule 20
            # unproven) instead of silently landing unwired (TLDR-2056c).
            mirror_errs += bg.consumer_errs(manifest, _existing() or None, _cmap)
        if _instances:
            _existing()
            mirror_errs += bg.pin_landed_errs(manifest, set(existing), _cmap,
                                              existing if isinstance(existing, dict) else (_remote_map_cache[0] or {}))
            mirror_errs += bg.estimated_errs(manifest, set(existing), _cmap)
            # Rule 34 side-review stamp (sprint0619, n-3107/r-2459):
            # IN_REVIEW / test-entering-DONE / side-review history line
            # must carry the side_review field in the same landing;
            # landed text diffs history gain + already-DONE legacy.
            _iec = {}
            for r in _instances:
                if existing_contents is not None and r in existing_contents:
                    _iec[PRE + r] = existing_contents[r]
                elif existing_contents is None and PRE + r in set(existing):
                    _old = _landed_content(r)
                    if _old is not None:
                        _iec[PRE + r] = _old
            mirror_errs += bg.side_review_errs(manifest, set(existing),
                                               _cmap, _iec)
            # Rule 37 cross-review sample-5 (n-3168, landed remote
            # batch_gate; merged TLDR-1554c): same inputs as rule 34.
            mirror_errs += bg.cross_review_errs(manifest, set(existing),
                                                _cmap, _iec)
            # Rule 38 evidence-panel (n-3191/n-3197, sprint1532): shared
            # batch_gate.evidence_panel_errs at enqueue too -- the local
            # copy sprint1452 carried alone is deleted, one implementation.
            mirror_errs += bg.evidence_panel_errs(
                manifest, set(existing), _cmap, _iec)
            # Rules 27/28/30/32/33/36 (sprint1532 mirror_check parity):
            # validate() carried these while this route never called
            # them and mirror_check refused unclassified -- same shared
            # checks at enqueue, sparse-existing safe by construction.
            mirror_errs += bg.dead_end_errs(manifest, set(existing), _cmap, _iec)
            mirror_errs += bg.new_mint_errs(manifest, set(existing), _cmap)
            mirror_errs += bg.deadline_errs(manifest, set(existing), _cmap)
            mirror_errs += bg.kind_errs(manifest, set(existing), _cmap, _iec)
            mirror_errs += bg.list_mark_errs(manifest, set(existing), _cmap, _iec)
            mirror_errs += bg.context_pack_errs(manifest, set(existing), _cmap, _iec)
            # Rules 40/41 (n-3203 phantom submit REG20-ravi, n-3204
            # REG47 skill pin): shared batch_gate checks at enqueue --
            # entering SUBMITTED/DONE targets must exist in manifest
            # union landed tree; entering CLAIMABLE unpinned while the
            # pair copy carries skill_sha refuses. Pair content from
            # test existing_contents, manifest, local tree, landed.
            mirror_errs += bg.target_existence_errs(
                manifest, set(existing), _cmap, _iec)
            _pec = dict(_iec)
            for r in _instances:
                _m = re.search(r'-(ravi|noema)-', r)
                if not _m:
                    continue
                _pair = (r[:_m.start()] + '-'
                         + ('noema' if _m.group(1) == 'ravi' else 'ravi')
                         + '-' + r[_m.end():])
                if PRE + _pair in _pec or PRE + _pair in _cmap:
                    continue
                _t = None
                if existing_contents is not None and _pair in existing_contents:
                    _t = existing_contents[_pair]
                elif contents is not None and _pair in contents:
                    _t = contents[_pair]
                else:
                    _t = _content(_pair)
                    if _t is None and existing_contents is None:
                        _t = _landed_content(_pair)
                if _t is not None:
                    _pec[PRE + _pair] = _t
            mirror_errs += bg.skill_pin_errs(
                manifest, set(existing), _cmap, _pec)
        # Rule 39 note lifecycle claim (n-3197, sprint1532): a NEW inbox
        # note asserting DONE/CLAIMABLE/SEALED binds to the instance
        # lifecycle; supply note + claimed-instance contents (manifest,
        # local tree, landed mirror, test existing_contents) so the
        # shared gate can prove or refuse at enqueue on Ravi's route.
        _notes39 = [r for r in rels if bg.NOTE_RX.search(PRE + r)]
        if _notes39:
            _ncmap = dict(_cmap); _nec = {}
            if existing_contents:
                for _r, _t in existing_contents.items():
                    _nec[PRE + _r] = _t
            _known_rels = {q[len(PRE):] for q in _existing()
                           if bg.INSTANCE_RX.search(q)}
            try:
                _known_rels |= {"job_instances/" + n for n in
                                os.listdir(os.path.join(L, "job_instances"))
                                if n.endswith(".md")}
            except OSError:
                pass
            if existing_contents:
                _known_rels |= {r for r in existing_contents
                                if bg.INSTANCE_RX.search(PRE + r)}
            for _r in _notes39:
                for _tok, _lc in bg._note_claims(_cmap.get(PRE + _r, "")):
                    _sh = re.fullmatch(r"REG(\d+)-(ravi|noema)", _tok)
                    _suf = (f"-{_sh.group(2)}-REG{_sh.group(1)}.md" if _sh
                            else f"-{_tok}.md")
                    _cands = [f"job_instances/{_tok}.md"] + sorted(
                        q for q in _known_rels if q.endswith(_suf))
                    for _ir in dict.fromkeys(_cands):
                        if PRE + _ir in _ncmap or PRE + _ir in _nec:
                            continue
                        _t = _content(_ir)
                        if _t is None and existing_contents is None:
                            _t = _landed_content(_ir)
                        if _t is not None:
                            _nec[PRE + _ir] = _t
            mirror_errs += bg.note_claim_errs(
                manifest, _existing(), _ncmap, _nec)
        # Rule 35 ledger-quote mirror (n-3141): note/dashboard quoting
        # star-ledger numbers must cite the queue-receipt head (mirror
        # FETCH_HEAD on the real path, injected head in tests) or label
        # the quote stale-as-of the head it read.
        _lec = {}
        for r in rels:
            if existing_contents is not None and r in existing_contents:
                _lec[PRE + r] = existing_contents[r]
            elif existing_contents is None and PRE + r in _existing():
                _old = _landed_content(r)
                if _old is not None:
                    _lec[PRE + r] = _old
        # Test shape (contents=None + explicit local_rels, no head) reads
        # whatever real note sits at the planted path locally; rule 35
        # binds the real path (local_rels=None) and injected-head plants.
        _lq = bg.ledger_quote_errs(
            manifest, _existing(), _cmap, _lec,
            head if head is not None
            else (None if contents is not None else _receipt_head()),
            require_content=False) \
            if (contents is not None or local_rels is None
                or head is not None) else []
        if contents is None:
            # Local-read path: a scoped file absent locally is refused
            # by the missing-file gates, not as ledger-quote unproven.
            _lq = [e for e in _lq if 'ledger-quote check unproven' not in e]
        mirror_errs += _lq
        mirror_errs = [e.replace(PRE, 'plans/') for e in mirror_errs]
    if not any(_INBOX_GATE_RX.match(r) or _LANE_RESP_GATE_RX.match(r)
               or r == 'hq/HQ.json' for r in rels):
        return pipe_errs + mirror_errs
    existing = _existing()
    if local_rels is None:
        local_rels = []
        for lead in ('ravi', 'noema'):
            for sub in ('', '_alloc/'):
                d = os.path.join(L, 'hq', 'inbox_' + lead, sub)
                try: names = os.listdir(d)
                except OSError: continue
                local_rels += [f'hq/inbox_{lead}/{sub}{n}' for n in names]
    # Landed manifest paths stay in the pool (existing-note exemption +
    # alloc-exists); local-only manifest paths leave it (no self-twin).
    pool = set(existing) | ({PRE + r for r in local_rels} - set(manifest))
    resp_contents = {}
    for r in rels:
        if _LANE_RESP_GATE_RX.match(r):
            tldr = r[: -len('-resp.md')] + '.md'
            if contents is not None:
                for k in (r, tldr, r[:-len('.md')] + '.session.log'):
                    if k in contents: resp_contents[PRE + k] = contents[k]
            else:
                # resp session log too (tldr0604): rule 8 needs its content;
                # omitting it refused every honest new resp commit as
                # 'session log unproven' on the local-read path (the
                # batch_gate resp bug lanes reported since ~0458).
                for k in (r, tldr, r[:-len('.md')] + '.session.log'):
                    try: resp_contents[PRE + k] = open(os.path.join(L, k), errors='ignore').read()
                    except OSError: pass  # absent content = unproven refusal in validate
    # Rule 22 asks content (r-1398 residual, queueR331): batch_gate
    # resp_bind_errs verifies a routed A-<n> cite only when asks.jsonl
    # CONTENT is supplied; this route passed resp/WAKEUP/log/HQ contents
    # only, so an invented A-999 was accepted on asks-in-tree alone
    # (gh_batch route already supplies it). Supply it here too: test
    # contents first, then the local ledger, then landed mirror text.
    # Unreadable everywhere stays absent = batch_gate's named unproven
    # bound (token accepted, resp_bind_check --landed re-checks).
    if any(_LANE_RESP_GATE_RX.match(r) for r in rels):
        _asks = None
        if contents is not None:
            _asks = contents.get('hq/asks.jsonl')
        else:
            try: _asks = open(os.path.join(L, 'hq/asks.jsonl'), errors='ignore').read()
            except OSError: _asks = _landed_content('hq/asks.jsonl')
        if _asks is not None:
            resp_contents[PRE + 'hq/asks.jsonl'] = _asks
    # Rule 9 mirror (n-2089 queueR196): HQ.json in manifest must parse,
    # messages a list; content from local file / contents, absent = refusal.
    if 'hq/HQ.json' in rels:
        if contents is not None:
            if 'hq/HQ.json' in contents:
                resp_contents[PRE + 'hq/HQ.json'] = contents['hq/HQ.json']
        else:
            try: resp_contents[PRE + 'hq/HQ.json'] = open(os.path.join(L, 'hq/HQ.json'), errors='ignore').read()
            except OSError: pass
    # Rules 23/24 (n-2422): role-claim needs instance contents + landed
    # existing_contents to diff claimed_by; experience rides 'lane resp'.
    # Landed batch_gate semantics (BACKLOG-W13, authoritative): the
    # experience gate exempts already-landed resps outright (p in
    # existing), binds new resps, and its errors read 'experience gate:'
    # (not 'rule 24'); role-claim exempts a seal whose landed claimed_by
    # carries the same lane prefix. This mirror must pass those errors
    # through, not filter them out (the old filter dropped every
    # 'experience gate:' error, so a new accept resp missing its
    # experience line queued clean here and only refused at the pusher).
    _ec2 = {}
    for r in rels:
        if _LANE_RESP_GATE_RX.match(r) and PRE + r in existing:
            if existing_contents is not None and r in existing_contents:
                _ec2[PRE + r] = existing_contents[r]
            elif existing_contents is None:
                _old = _landed_content(r)
                if _old is not None: _ec2[PRE + r] = _old
        if r.startswith('job_instances/') and r.endswith('.md'):
            if contents is not None and r in contents:
                resp_contents[PRE + r] = contents[r]
            else:
                try: resp_contents[PRE + r] = open(os.path.join(L, r), errors='ignore').read()
                except OSError: pass
            # test param first (role-claim same-lane-prefix exemption is
            # proven against landed claimed_by), else mirror FETCH_HEAD
            if existing_contents is not None and r in existing_contents:
                _ec2[PRE + r] = existing_contents[r]
            elif existing_contents is None:
                _old = _landed_content(r)
                if _old is not None: _ec2[PRE + r] = _old
    # Rule 26 stamp gate (tldr0753): batch_gate needs the picked
    # instance's state to prove an accept resp's stamp; supply it from
    # the manifest contents, the local tree, or landed text (in that
    # order -- a stamp made this wake is local before it is landed).
    for r in rels:
        if not _LANE_RESP_GATE_RX.match(r): continue
        _rt = resp_contents.get(PRE + r) or ''
        _pm = re.search(r'(?m)^picked:\s*(\S+)', _rt)
        if not _pm or _pm.group(1) == 'none': continue
        _ir = 'job_instances/' + _pm.group(1).strip('`*_') + '.md'
        if PRE + _ir in resp_contents: continue
        if contents is not None and _ir in contents:
            resp_contents[PRE + _ir] = contents[_ir]
        else:
            try: resp_contents[PRE + _ir] = open(os.path.join(L, _ir), errors='ignore').read()
            except OSError:
                _old = _landed_content(_ir)
                if _old is not None: resp_contents[PRE + _ir] = _old
    errs = [e for e in bg.validate(manifest, pool, resp_contents, _ec2 or None)
            if 'alloc' in e or 'duplicate inbox id' in e or 'lane resp' in e
            or 'HQ.json' in e or 'role-claim' in e or 'experience gate' in e
            or 'stamp gate' in e]
    # A-276 belt: drop experience errors for landed resps proven
    # byte-identical to their landed text (landed gate already exempts
    # them; kept so an unchanged historical resp never breaks a sweep).
    _unchanged_resp = {PRE + r for r in rels
                       if _LANE_RESP_GATE_RX.match(r)
                       and _ec2.get(PRE + r) is not None
                       and _ec2[PRE + r] == resp_contents.get(PRE + r)}
    if _unchanged_resp:
        errs = [e for e in errs if not ('experience gate' in e
                                        and e.rsplit(': ', 1)[-1] in _unchanged_resp)]
    # Idempotent re-commit of an already-landed note+lock pair: the lock
    # being in the tree is this pair's own reservation, not another
    # stream's; pusher no-ops identical bytes. A landed lock whose note
    # is NOT landed still refuses (re-allocate; never split the pair).
    landed_notes = {p for p in manifest if p in existing and bg.NOTE_RX.search(p)}
    if landed_notes:
        keep = []
        for e in errs:
            m = bg.ALLOC_RX.search(e)
            paired_landed = m and any(
                bg.NOTE_RX.search(q).group(2).lower() == m.group(2).lower()
                and int(bg.NOTE_RX.search(q).group(4)) == int(m.group(4))
                for q in landed_notes)
            if not (paired_landed and 'already exists' in e):
                keep.append(e)
        errs = keep
    return pipe_errs + mirror_errs + [e.replace(PRE, 'plans/') for e in errs]


def test_inbox_batch_gate():
    """Planted batch-gate mirror cases (explicit tree/local, no GitHub)."""
    ok = True
    def case(label, cond):
        nonlocal ok
        ok = ok and bool(cond); print(('PASS ' if cond else 'FAIL ') + 'inbox-batch-gate: ' + label)
    note = 'hq/inbox_ravi/r-900.md'; lock = 'hq/inbox_ravi/_alloc/r-900.lock'
    twin = PRE + 'hq/inbox_ravi/r-900-other.md'
    case('paired new note+lock ok', inbox_batch_gate_errors([note, lock], set(), []) == [])
    case('note without lock refused', inbox_batch_gate_errors([note], set(), []))
    case('lock without note refused', inbox_batch_gate_errors([lock], set(), []))
    case('dup id other slug in tree refused',
         inbox_batch_gate_errors([note, lock], {twin}, []))
    case('intra-manifest twins refused', inbox_batch_gate_errors(
        [note, 'hq/inbox_ravi/r-900-x.md', lock], set(), []))
    case('leading-zero twin refused', inbox_batch_gate_errors(
        ['hq/inbox_ravi/r-0900.md', 'hq/inbox_ravi/_alloc/r-0900.lock'], {twin}, []))
    case('uppercase twin refused', inbox_batch_gate_errors(
        ['hq/inbox_ravi/R-900.md', 'hq/inbox_ravi/_alloc/R-900.lock'], {twin}, []))
    case('other lead same num ok', inbox_batch_gate_errors(
        [note, lock], {PRE + 'hq/inbox_noema/n-900-x.md'}, []) == [])
    case('existing note alone exempt',
         inbox_batch_gate_errors([note], {PRE + note}, []) == [])
    case('landed lock + new note refused (split pair)',
         inbox_batch_gate_errors([note, lock], {PRE + lock}, []))
    case('landed pair re-commit ok',
         inbox_batch_gate_errors([note, lock], {PRE + note, PRE + lock}, []) == [])
    case('local unlanded twin refused',
         inbox_batch_gate_errors([note, lock], set(), ['hq/inbox_ravi/r-900-x.md']))
    case('HQ.json honest ok', inbox_batch_gate_errors(
        ['hq/HQ.json'], set(), [], {'hq/HQ.json': '{"messages": []}'}) == [])
    case('HQ.json missing-comma refused', inbox_batch_gate_errors(
        ['hq/HQ.json'], set(), [], {'hq/HQ.json': '{"messages": [{}{}]}'}))
    case('HQ.json messages-not-list refused', inbox_batch_gate_errors(
        ['hq/HQ.json'], set(), [], {'hq/HQ.json': '{"messages": {}}'}))
    case('HQ.json no content unproven refused',
        inbox_batch_gate_errors(['hq/HQ.json'], set(), [], {}))
    case('non-inbox set untouched',
         inbox_batch_gate_errors(['context/jobcommit.py'], set(), []) == [])
    _p1 = '# PIPELINE\n\nTESTING\n'
    case('rule15: single-header PIPELINE ok', inbox_batch_gate_errors(
        ['plan/PIPELINE.md'], set(), [], {'plan/PIPELINE.md': _p1}) == [])
    case('rule15: spliced 3-header PIPELINE refused', inbox_batch_gate_errors(
        ['plan/PIPELINE.md'], set(), [], {'plan/PIPELINE.md': _p1 * 3}))
    case('rule15: zero-header PIPELINE refused', inbox_batch_gate_errors(
        ['plan/PIPELINE.md'], set(), [], {'plan/PIPELINE.md': 'TESTING\n'}))
    case('rule15: no content unproven refused', inbox_batch_gate_errors(
        ['plan/PIPELINE.md'], set(), [], {}))
    case('rule15: spliced PIPELINE refused beside a clean note pair', inbox_batch_gate_errors(
        [note, lock, 'plan/PIPELINE.md'], set(), [], {'plan/PIPELINE.md': _p1 * 2}))
    case('rule15: real local PIPELINE.md passes', inbox_batch_gate_errors(
        ['plan/PIPELINE.md'], set(), []) == [])
    # Rule 35 ledger-quote mirror plants (n-3141).
    _later = '5867ef11' + '0' * 32
    case('rule35: 58/11 citing fca153c6 at later head refused', any(
        'rule 35' in e for e in inbox_batch_gate_errors(
            [note, lock], set(), [],
            {note: '58 stars, 11/101 graduated (ledger@fca153c6)\n'},
            head=_later)))
    case('rule35: same quote stale-labelled ok', inbox_batch_gate_errors(
        [note, lock], set(), [],
        {note: '58 stars, 11/101 graduated, stale-as-of fca153c6\n'},
        head=_later) == [])
    case('rule35: quote citing receipt head ok', inbox_batch_gate_errors(
        [note, lock], set(), [],
        {note: '58 stars, 11/101 graduated (ledger@5867ef11)\n'},
        head=_later) == [])
    case('rule35: quote without head refused', any(
        'rule 35' in e for e in inbox_batch_gate_errors(
            [note, lock], set(), [], {note: '58 stars\n'}, head=_later)))
    # n-3147 mismatch mirror plants: every named head prefix-compatible.
    case('rule35: cite/stale mismatch refused', any(
        'rule 35' in e and 'fca153c6' in e and '5867ef11' in e
        for e in inbox_batch_gate_errors(
            [note, lock], set(), [],
            {note: '58 stars (ledger@fca153c6), stale-as-of 5867ef11\n'},
            head=_later)))
    case('rule35: two disagreeing stale labels refused', any(
        'rule 35' in e for e in inbox_batch_gate_errors(
            [note, lock], set(), [],
            {note: '58 stars, stale-as-of fca153c6, '
                   'stale-as-of 5867ef11\n'}, head=_later)))
    case('rule35: prefix-compatible cite+label ok', inbox_batch_gate_errors(
        [note, lock], set(), [],
        {note: '58 stars (ledger@fca153c6), stale-as-of fca153c6aabb\n'},
        head=_later) == [])
    # Rules 16-18 mirrors (MAIN-1902j): planted both ways.
    _dash = 'plan/OBJECT_DASHBOARD.md'
    _wlock = 'hq/_workclaims/object-dashboard.lock'
    _now = datetime.datetime.now(datetime.timezone.utc)
    def _wc(stream, minutes_ago):
        return json.dumps({'slug': 'object-dashboard', 'stream': stream,
                           'at': (_now - datetime.timedelta(minutes=minutes_ago)).isoformat(),
                           'ttl_min': 30})
    case('rule16: singleton without work-claim refused', any(
        'work-claim' in e for e in inbox_batch_gate_errors([_dash], set(), [], {_dash: 'x'})))
    case('rule16: singleton with own claim ok', inbox_batch_gate_errors(
        [_dash, _wlock], set(), [], {_dash: 'x', _wlock: _wc('main1902j', 1)}) == [])
    case('rule16: bad lock JSON refused', inbox_batch_gate_errors(
        [_wlock], set(), [], {_wlock: '{bad'}))
    case('rule16: lock slug mismatch refused', inbox_batch_gate_errors(
        [_wlock], set(), [], {_wlock: json.dumps(
            {'slug': 'other', 'stream': 's', 'at': _now.isoformat(), 'ttl_min': 30})}))
    case('rule16: unexpired other-stream lock refused', any(
        'held by other' in e for e in inbox_batch_gate_errors(
            [_dash, _wlock], {PRE + _dash, PRE + _wlock}, [],
            {_dash: 'x', _wlock: _wc('main1902j', 0)},
            existing_contents={_wlock: _wc('other', 5)})))
    case('rule16: expired lock takeover ok', inbox_batch_gate_errors(
        [_dash, _wlock], {PRE + _dash, PRE + _wlock}, [],
        {_dash: 'x', _wlock: _wc('main1902j', 0)},
        existing_contents={_wlock: _wc('other', 45)}) == [])
    _nn = 'hq/inbox_noema/n-9000-x.md'; _nl = 'hq/inbox_noema/_alloc/n-9000.lock'
    case('rule17: bound noema note ok', inbox_batch_gate_errors(
        [_nn, _nl, 'context/jobcommit.py'], set(), [],
        {_nn: 'found: x\ndid: plans/context/jobcommit.py rules 16-18\n'}) == [])
    case('rule17: did none refused', any('rule 17' in e for e in inbox_batch_gate_errors(
        [_nn, _nl], set(), [], {_nn: 'found: x\ndid: none — nothing\n'})))
    case('rule17: missing found refused', any('rule 17' in e for e in inbox_batch_gate_errors(
        [_nn, _nl], set(), [], {_nn: 'did: abc1234 landed\n'})))
    case('rule17: fake path refused', any('rule 17' in e for e in inbox_batch_gate_errors(
        [_nn, _nl], set(), [], {_nn: 'found: x\ndid: fixed plans/core/jobs/nope.py\n'})))
    case('rule17: no content unproven refused', any('rule 17' in e for e in inbox_batch_gate_errors(
        [_nn, _nl], set(), [], {})))
    case('rule17: landed noema note exempt', inbox_batch_gate_errors(
        [_nn], {PRE + _nn}, [], {}) == [])
    _py = 'context/example_tool.py'
    case('rule18: degradation without expiry refused', any(
        'rule 18' in e for e in inbox_batch_gate_errors(
            [_py], set(), [], {_py: '# temporary degradation\n'})))
    case('rule18: future expiry ok', inbox_batch_gate_errors(
        [_py], set(), [],
        {_py: '# temporary degradation\n# expiry: 2999-01-01T00:00:00+00:00\n'}) == [])
    case('rule18: past expiry refused', any('rule 18' in e for e in inbox_batch_gate_errors(
        [_py], set(), [],
        {_py: '# temporary degradation\n# expiry: 2000-01-01T00:00:00+00:00\n'})))
    case('rule18: expiry event already landed refused', any(
        'rule 18' in e for e in inbox_batch_gate_errors(
            [_py], {PRE + 'context/unit-06.pdf'}, [],
            {_py: '# temporary degradation\n# expiry: when plans/context/unit-06.pdf lands\n'})))
    case('rule18: expiry event pending ok', inbox_batch_gate_errors(
        [_py], set(), [],
        {_py: '# temporary degradation\n# expiry: when plans/context/unit-99.pdf lands\n'}) == [])
    case('rule18: unparseable expiry refused', any(
        'rule 18' in e for e in inbox_batch_gate_errors(
            [_py], set(), [], {_py: '# temporary degradation\n# expiry: someday\n'})))
    case('rule18: jobcommit plants exempt', inbox_batch_gate_errors(
        ['context/jobcommit.py'], set(), [],
        {'context/jobcommit.py': '# temporary degradation\n'}) == [])
    # Rule 19 mirror (objquest23): append-only registry plants.
    _reg = 'context/assets/registry-test-noema.json'
    _reg_old = json.dumps({'entries': [{'id': 'U1'}, {'id': 'U2'}]})
    case('rule19: registry append ok', inbox_batch_gate_errors(
        [_reg], {PRE + _reg}, [],
        {_reg: json.dumps({'entries': [{'id': 'U1'}, {'id': 'U2'}, {'id': 'U3'}]})},
        existing_contents={_reg: _reg_old}) == [])
    case('rule19: registry deletion refused', any(
        'deleted (append-only, rule 19)' in e for e in inbox_batch_gate_errors(
            [_reg], {PRE + _reg}, [],
            {_reg: json.dumps({'entries': [{'id': 'U2'}]})},
            existing_contents={_reg: _reg_old})))
    case('rule19: registry mutation refused', any(
        'mutated (append-only, rule 19)' in e for e in inbox_batch_gate_errors(
            [_reg], {PRE + _reg}, [],
            {_reg: json.dumps({'entries': [{'id': 'U1', 'x': 1}, {'id': 'U2'}]})},
            existing_contents={_reg: _reg_old})))
    case('rule19: registry duplicate id refused', any(
        'duplicate entry id (rule 19)' in e for e in inbox_batch_gate_errors(
            [_reg], set(), [],
            {_reg: json.dumps({'entries': [{'id': 'U1'}, {'id': 'U1'}]})})))
    case('rule19: registry overwrite unproven refused', any(
        'overwrite unproven' in e for e in inbox_batch_gate_errors(
            [_reg], {PRE + _reg}, [], {_reg: _reg_old},
            existing_contents={})))
    case('rule19: first registry ok', inbox_batch_gate_errors(
        [_reg], set(), [], {_reg: _reg_old}) == [])
    case('rule19: registry unparseable refused', any(
        'unparseable' in e and 'rule 19' in e for e in inbox_batch_gate_errors(
            [_reg], set(), [], {_reg: 'nope'})))
    # Rule 20 mirror (objquest27): checker-without-consumer plants.
    # existing must be non-empty: empty tree is the gh_batch pre-flight
    # shape consumer_errs deliberately passes; push-time gate binds.
    _chk = 'core/jobs/zzplant_check.py'
    _tree = {PRE + 'core/jobs/batch_gate.py'}
    case('rule20: new checker without consumer refused', any(
        'rule 20' in e for e in inbox_batch_gate_errors(
            [_chk], _tree, [], {_chk: '# checker\n'})))
    # consumer is a non-singleton .py: pipeline.py is a rule-16 singleton
    # now, so riding it without its work-claim lock refuses for rule 16,
    # not rule 20 (BACKLOG-W13 plant against landed semantics).
    case('rule20: new checker with py consumer ok', inbox_batch_gate_errors(
        [_chk, 'core/jobs/zzplant_consumer.py'], _tree, [],
        {_chk: '# checker\n',
         'core/jobs/zzplant_consumer.py': 'import zzplant_check\n'}) == [])
    case('rule20: note prose is not a consumer refused', any(
        'rule 20' in e for e in inbox_batch_gate_errors(
            [_chk, 'hq/inbox_ravi/r-9001.md', 'hq/inbox_ravi/_alloc/r-9001.lock'],
            _tree, [], {_chk: '# checker\n',
                        'hq/inbox_ravi/r-9001.md': 'zzplant_check.py wired\n'})))
    case('rule20: existing checker edit exempt', inbox_batch_gate_errors(
        [_chk], _tree | {PRE + _chk}, [], {_chk: '# checker v2\n'}) == [])
    case('rule20: empty tree unproven refused (TLDR-2056c)', any(
        'rule 20' in e and 'unproven' in e for e in inbox_batch_gate_errors(
            [_chk], set(), [], {_chk: '# checker\n'})))
    # Rule 21 mirror (objquest28): input-landed plants. existing as a
    # dict is the remote-map shape (path -> landed blob sha).
    _ref21 = 'context/units/u7/REF.md'
    _refb21 = blob_sha(b'REF body\n')
    _inst21 = ('---\ninstance_id: X-R8\nlifecycle: CLAIMABLE\nsource:\n'
               '- path: plans/context/units/u7/REF.md\n  sha: ' + _refb21 + '\n---\nbody\n')
    case('rule21: CLAIMABLE pinning unlanded input refused', any(
        'rule 21' in e for e in inbox_batch_gate_errors(
            ['job_instances/X-R8.md'], {}, [], {'job_instances/X-R8.md': _inst21})))
    case('rule21: landed pin ok', inbox_batch_gate_errors(
        ['job_instances/X-R8.md'], {PRE + _ref21: _refb21}, [],
        {'job_instances/X-R8.md': _inst21}) == [])
    case('rule21: pin rides same commit ok', inbox_batch_gate_errors(
        ['job_instances/X-R8.md', _ref21], {}, [],
        {'job_instances/X-R8.md': _inst21, _ref21: 'REF body\n'}) == [])
    # Rule 29 estimated_minutes mirror (TLDR-1417g, Noema n-2957):
    # garbage estimates refused at enqueue on this route too; bare
    # positive integer and absent allowed (batch_gate.estimated_errs).
    def _est29(v):
        return ('---\nlifecycle: PENDING\nrun_kind: test\nattempts: 0\n'
                + ('' if v is None else f'estimated_minutes: {v}\n') + '---\n')
    for _bad29 in ('soon', '1.5', 'true', '0', '-5', "'8'"):
        case(f'rule29: estimated_minutes {_bad29} refused', any(
            'rule 29' in e for e in inbox_batch_gate_errors(
                ['job_instances/ZZPLANT29-R1.md'], set(), [],
                {'job_instances/ZZPLANT29-R1.md': _est29(_bad29)})))
    case('rule29: integer estimate ok', inbox_batch_gate_errors(
        ['job_instances/ZZPLANT29-R1.md'], set(), [],
        {'job_instances/ZZPLANT29-R1.md': _est29('8')}) == [])
    case('rule29: absent estimate ok', inbox_batch_gate_errors(
        ['job_instances/ZZPLANT29-R1.md'], set(), [],
        {'job_instances/ZZPLANT29-R1.md': _est29(None)}) == [])
    case('non-numeric note exempt',
         inbox_batch_gate_errors(['hq/inbox_ravi/r-git-123.md'], set(), []) == [])
    resp = 'hq/lane_tldr/Context/20261216-9999-resp.md'
    tldr = 'hq/lane_tldr/Context/20261216-9999.md'
    good = ('picked: X (T@v1)\ntldr_commit: queued TLDR-9999\nagent_session: s1\n'
            'session_log: plans/hq/lane_tldr/Context/20261216-9999.session.log\n'
            'decision: accept\nflow: none\na1: done TLDR-9999\n')
    good_t = 'picked: X (T@v1)\ncommit: queued TLDR-9999\nactions:\n1. review\n'
    rlog = resp[:-len('.md')] + '.session.log'
    case('lane resp bound shape+values ok (rule8 resp log in manifest)',
         inbox_batch_gate_errors([resp, rlog], set(), [], {resp: good, tldr: good_t, rlog: 'session_id: s1\nRUN y exit 0\n'}) == [])
    case('lane resp extra a-line refused (r7 mirror)',
         inbox_batch_gate_errors([resp, rlog], set(), [], {resp: good + 'a2: done resp commit\n', tldr: good_t, rlog: 'session_id: s1\nRUN y exit 0\n'}))
    case('lane resp decision/flow converse refused (r7 mirror)',
         inbox_batch_gate_errors([resp, rlog], set(), [], {resp: good.replace('flow: none', 'flow: redo X-R'), tldr: good_t, rlog: 'session_id: s1\nRUN y exit 0\n'}))
    case('lane resp without resp session log refused (rule8)',
         inbox_batch_gate_errors([resp], set(), [], {resp: good, tldr: good_t}))
    case('lane resp missing agent_session refused',
         inbox_batch_gate_errors([resp], set(), [], {resp: good.replace('agent_session: s1\n', ''), tldr: good_t}))
    case('lane resp duplicate picked refused',
         inbox_batch_gate_errors([resp], set(), [], {resp: good + 'picked: Y\n', tldr: good_t}))
    case('lane resp resp-log session_log refused',
         inbox_batch_gate_errors([resp], set(), [], {resp: good.replace('.session.log', '-resp.session.log'), tldr: good_t}))
    case('lane resp inexact picked refused',
         inbox_batch_gate_errors([resp], set(), [], {resp: good.replace('picked: X (T@v1)', 'picked: none'), tldr: good_t}))
    case('lane resp no paired TLDR unproven refused',
         inbox_batch_gate_errors([resp], set(), [], {resp: good}))
    case('lane resp no content unproven refused',
         inbox_batch_gate_errors([resp], set(), [], {}))
    case('landed lane resp exempt',
         inbox_batch_gate_errors([resp], {PRE + resp}, [], {}) == [])
    # Rule 24 experience mirror (A-276, n-2425/r-1615): accept on a picked
    # job at/after 20261217-0300 needs one experience line. Landed
    # batch_gate semantics (BACKLOG-W13): errors read 'experience gate:'
    # and already-landed resps are exempt outright (changed or not);
    # only new resps bind.
    _er = 'hq/lane_wakeup/Context/20261217-0409-resp.md'
    _et = 'hq/lane_wakeup/Context/20261217-0409.md'
    _elog = _er[:-len('.md')] + '.session.log'
    _eresp = ('re: 20261217-0409\npicked: PDF-LEGIBILITY-U12-noema-R11 review (PDF-LEGIBILITY@v16)\n'
              'tldr_commit: queued TLDR-0409\nagent_session: s9\n'
              'session_log: plans/hq/lane_wakeup/Context/20261217-0409.session.log\n'
              'decision: accept\nflow: none\na1: done TLDR-0409\nfindings routed: none\n')
    _etldr = ('picked: PDF-LEGIBILITY-U12-noema-R11 review (PDF-LEGIBILITY@v16)\n'
              'commit: queued TLDR-0409\nactions:\n1. review\n')
    _ec = {_et: _etldr, _elog: 'session_id: s9\nRUN y exit 0\n'}
    case('rule24: new accept resp missing experience refused (A-276)', any(
        'experience gate:' in e for e in inbox_batch_gate_errors(
            [_er, _elog], set(), [], {**_ec, _er: _eresp})))
    case('rule24: new accept resp with experience ok', inbox_batch_gate_errors(
        [_er, _elog], set(), [],
        {**_ec, _er: _eresp + 'experience: none | type: PDF-LEGIBILITY\n'}) == [])
    case('rule24: wrong-type experience refused', any(
        'experience gate:' in e for e in inbox_batch_gate_errors(
            [_er, _elog], set(), [],
            {**_ec, _er: _eresp + 'experience: none | type: PDF-X\n'})))
    # Rule 26 stamp gate mirror (tldr0753, A-171): accept on a review
    # pick with a1 routed and instance SUBMITTED refused at enqueue;
    # stamped DONE instance supplied in contents passes.
    _sr26 = 'hq/lane_wakeup/Context/20261218-0804-resp.md'
    _st26 = 'hq/lane_wakeup/Context/20261218-0804.md'
    _sl26 = _sr26[:-len('.md')] + '.session.log'
    _si26 = 'job_instances/PDF-RAISE10-U7-noema-R23.md'
    _sresp26 = ('re: 20261218-0804\npicked: PDF-RAISE10-U7-noema-R23 (PDF-RAISE10@v10) review\n'
                'tldr_commit: queued TLDR-0804\nagent_session: s9\n'
                'session_log: plans/hq/lane_wakeup/Context/20261218-0804.session.log\n'
                'decision: accept\nflow: none\nexperience: none | type: PDF-RAISE10\n'
                'a1: routed A-171\na2: done TLDR-0804\nfindings routed: A-171\n')
    _stldr26 = ('picked: PDF-RAISE10-U7-noema-R23 (PDF-RAISE10@v10) review\ncommit: queued TLDR-0804\n'
                'actions:\n1. Stamp: python3 plans/core/jobs/jobs.py review PDF-RAISE10-U7-noema-R23 --by ravi-context-agent --verdict yes\n2. route\n')
    _sc26 = {_st26: _stldr26, _sl26: 'session_id: s9\nRUN y exit 0\n',
             'hq/asks.jsonl': '{"ev": "add", "id": "A-171", "job": "x"}\n'}
    case('rule26: accept+routed stamp+SUBMITTED refused (A-171)', any(
        'stamp gate' in e for e in inbox_batch_gate_errors(
            [_sr26, _sl26], set(), [],
            {**_sc26, _sr26: _sresp26,
             _si26: '---\nlifecycle: SUBMITTED\nrun_kind: test\n---\n'})))
    case('rule26: accept+stamped DONE instance ok', inbox_batch_gate_errors(
        [_sr26, _sl26], set(), [],
        {**_sc26, _sr26: _sresp26.replace('a1: routed A-171', 'a1: done TLDR-0804'),
         _si26: '---\nlifecycle: DONE\nrun_kind: test\nreview:\n  by: ravi-context-agent\n  verdict: yes\n---\n'}) == [])
    case('rule24: landed unchanged historical resp exempt (A-276)',
         inbox_batch_gate_errors(
             [_er, _elog], {PRE + _er, PRE + _elog}, [],
             {**_ec, _er: _eresp}, existing_contents={_er: _eresp}) == [])
    # landed semantics: already-landed resp exempt even when changed /
    # unchanged-unproven (experience_errs skips p in existing)
    case('rule24: landed changed resp exempt (already-landed)',
         inbox_batch_gate_errors(
             [_er, _elog], {PRE + _er, PRE + _elog}, [],
             {**_ec, _er: _eresp}, existing_contents={_er: _eresp + 'x\n'}) == [])
    case('rule24: landed resp unproven-unchanged exempt (already-landed)',
         inbox_batch_gate_errors(
             [_er, _elog], {PRE + _er, PRE + _elog}, [],
             {**_ec, _er: _eresp}, existing_contents={}) == [])
    # Rule 34 side-review stamp mirror (sprint0619, n-3107/r-2459):
    # instance-only commit entering IN_REVIEW without the field refuses
    # at enqueue; stamped passes.
    _sr34 = 'job_instances/X-SR34-ravi-R1.md'
    _sr34_old = ('---\nlifecycle: SUBMITTED\nrun_kind: test\nattempts: 1\n'
                 'claimed_by: Ravi-agent\nhistory:\n'
                 '- 2026-12-19T05:00:00-05:00 RUNNING->SUBMITTED output x\n---\n')
    _sr34_stamp = ("side_review:\n  by: Context-agent\n  verdict: 'yes'\n"
                   "  evidence: 'checks 2/2'\n  at: '2026-12-19T06:00:00-05:00'\n")
    case('rule34: IN_REVIEW without side_review refused', any(
        'rule 34' in e for e in inbox_batch_gate_errors(
            [_sr34], {PRE + _sr34}, [],
            {_sr34: _sr34_old.replace('SUBMITTED', 'IN_REVIEW')},
            existing_contents={_sr34: _sr34_old})))
    case('rule34: stamped IN_REVIEW ok', inbox_batch_gate_errors(
        [_sr34], {PRE + _sr34}, [],
        {_sr34: _sr34_old.replace('SUBMITTED', 'IN_REVIEW').replace(
            'history:\n', _sr34_stamp + 'history:\n')},
        existing_contents={_sr34: _sr34_old}) == [])
    # Rule 38 evidence-panel mirror (sprint1452, n-3191/n-3192): REG19
    # shape refuses naming the invented panels; true single-panel and
    # legacy unchanged evidence pass; range form refuses; no panel_ids
    # untouched.
    _r38 = 'job_instances/X-R38-ravi-R1.md'
    _r38_old = ('---\nlifecycle: IN_REVIEW\nrun_kind: test\nattempts: 1\n'
                'claimed_by: TestB-1\npanel_ids:\n- P6\n'
                "side_review:\n  by: Context-agent\n  verdict: 'yes'\n"
                "  evidence: 'legacy sampled (1)P6 (2)P7 (3)P8 (4)P9 (5)P10 0/5 cites abc1234'\n"
                "  at: '2026-12-19T18:53:05+00:00'\nhistory:\n"
                '- 2026-12-19T18:53:05+00:00 SUBMITTED->IN_REVIEW side-review yes\n---\n')
    def _r38_ev(ev):
        return _r38_old.replace(
            "evidence: 'legacy sampled (1)P6 (2)P7 (3)P8 (4)P9 (5)P10 0/5 cites abc1234'",
            f"evidence: '{ev}'")
    case('rule38: REG19 shape changed evidence refused naming P7-P10', any(
        'rule 38' in e and 'P7' in e and 'P10' in e
        for e in inbox_batch_gate_errors(
            [_r38], {PRE + _r38}, [],
            {_r38: _r38_ev('sampled (1)P6 (2)P7 (3)P8 (4)P9 (5)P10 0/5 cites abc1234')},
            existing_contents={_r38: _r38_old})))
    case('rule38: true P6-only evidence ok', inbox_batch_gate_errors(
        [_r38], {PRE + _r38}, [],
        {_r38: _r38_ev('sampled only panel (1)P6/B061 (2)balloons verbatim (3)purpose verbatim (4)brief tokens (5)pins 3a7e1415 0/5 wrong')},
        existing_contents={_r38: _r38_old}) == [])
    case('rule38: legacy unchanged evidence ok', inbox_batch_gate_errors(
        [_r38], {PRE + _r38}, [], {_r38: _r38_old},
        existing_contents={_r38: _r38_old}) == [])
    case('rule38: range form refused', any(
        'rule 38' in e for e in inbox_batch_gate_errors(
            [_r38], {PRE + _r38}, [],
            {_r38: _r38_ev('sampled panels P6-P10 0/5 cites abc1234 (1)a (2)b (3)c')},
            existing_contents={_r38: _r38_old})))
    case('rule38: no panel_ids untouched', inbox_batch_gate_errors(
        [_r38], {PRE + _r38}, [],
        {_r38: _r38_ev('sampled (1)P6 (2)P7 (3)P8 (4)P9 (5)P10 0/5 cites abc1234').replace('panel_ids:\n- P6\n', '')},
        existing_contents={_r38: _r38_old}) == [])
    # Qualified anchor ids (R55/TLDR-2124a): anchor-p<n> evidence over
    # anchor-p panel_ids passes at enqueue; invented anchor-p99 refuses.
    _r38_anchor = _r38_ev(
        'sampled (1)anchor-p1 (2)anchor-p3 (3)anchor-p10 (4)anchor-p18 '
        '(5)anchor-p23 (p1,p2,p18-p23) P15/P16 0/5 cites df2a23d2').replace(
        'panel_ids:\n- P6\n',
        'panel_ids:\n' + ''.join(f'- anchor-p{n}\n' for n in range(1, 24)))
    case('rule38: anchor-p evidence ok', inbox_batch_gate_errors(
        [_r38], {PRE + _r38}, [], {_r38: _r38_anchor},
        existing_contents={_r38: _r38_old}) == [])
    case('rule38: invented anchor-p99 refused', any(
        'rule 38' in e and 'ANCHOR-P99' in e
        for e in inbox_batch_gate_errors(
            [_r38], {PRE + _r38}, [],
            {_r38: _r38_anchor.replace('anchor-p1', 'anchor-p99', 1)},
            existing_contents={_r38: _r38_old})))
    case('rule38: changed review evidence refused', any(
        'rule 38' in e and 'review evidence' in e
        for e in inbox_batch_gate_errors(
            [_r38], {PRE + _r38}, [],
            {_r38: _r38_old.replace('history:\n',
                "review:\n  by: noema-agent\n  verdict: 'yes'\n"
                "  evidence: 'cross sampled P6-P10 0/5 cites abc1234'\n"
                "  at: '2026-12-19T19:00:00+00:00'\nhistory:\n")},
            existing_contents={_r38: _r38_old})))
    # Rule 39 note lifecycle claim mirror (n-3197, sprint1532): note
    # asserting DONE over IN_REVIEW refuses at enqueue; true claim and
    # quoted claim pass.
    _r39_note = 'hq/inbox_ravi/r-9003.md'; _r39_lock = 'hq/inbox_ravi/_alloc/r-9003.lock'
    _r39_inst = 'job_instances/PDF-SEG-CONTEXT-U8S3-noema-REG46.md'
    def _r39(text, lc):
        return inbox_batch_gate_errors(
            [_r39_note, _r39_lock], {PRE + _r39_inst}, [],
            {_r39_note: text},
            existing_contents={_r39_inst: f'---\nlifecycle: {lc}\n---\n'})
    case('rule39: note DONE over IN_REVIEW refused', any(
        'rule 39' in e for e in _r39(
            'PDF-SEG-CONTEXT-U8S3-noema-REG46 is DONE\n', 'IN_REVIEW')))
    case('rule39: true DONE claim ok', _r39(
        'PDF-SEG-CONTEXT-U8S3-noema-REG46 is DONE\n', 'DONE') == [])
    case('rule39: shorthand DONE over IN_REVIEW refused', any(
        'rule 39' in e for e in _r39('REG46-noema DONE.\n', 'IN_REVIEW')))
    case('rule39: quoted claim ok', _r39(
        'r-2532 claimed REG46-noema DONE in prose, withdrawn\n',
        'IN_REVIEW') == [])
    # Rules 40/41 mirrors (n-3203/n-3204): phantom SUBMITTED instance-
    # only commit refused; targets in tree ok; CLAIMABLE skill_sha '-'
    # with pinned pair refused; pinned both ok.
    _r40 = 'job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.md'
    _r40_t = ('target_files:\n'
              '- plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20/draft.json\n'
              '- plans/job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.files/submit.md\n')
    _r40_new = '---\nlifecycle: SUBMITTED\n' + _r40_t + '---\n'
    _r40_old = '---\nlifecycle: RUNNING\n' + _r40_t + '---\n'
    case('rule40: phantom SUBMITTED instance-only refused', any(
        'rule 40' in e and 'draft.json' in e
        for e in inbox_batch_gate_errors(
            [_r40], {PRE + _r40}, [], {_r40: _r40_new},
            existing_contents={_r40: _r40_old})))
    case('rule40: targets in tree ok', inbox_batch_gate_errors(
        [_r40], {PRE + _r40,
                 PRE + 'job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20/draft.json',
                 PRE + 'job_instances/PDF-SEG-DRAFT-U6S4-ravi-REG20.files/submit.md'},
        [], {_r40: _r40_new}, existing_contents={_r40: _r40_old}) == [])
    _r41n = 'job_instances/PDF-SEG-CONTEXT-U8S4-noema-REG47.md'
    _r41r = 'job_instances/PDF-SEG-CONTEXT-U8S4-ravi-REG47.md'
    _r41_pin = '80910dfcd2826c70596db078712f972491688512dbac0b13790d2f31828c1bd4'
    case('rule41: CLAIMABLE skill_sha - with pinned pair refused', any(
        'rule 41' in e for e in inbox_batch_gate_errors(
            [_r41n], {PRE + _r41r}, [],
            {_r41n: "---\nlifecycle: CLAIMABLE\nskill_sha: '-'\n---\n"},
            existing_contents={
                _r41r: f'---\nlifecycle: CLAIMABLE\nskill_sha: {_r41_pin}\n---\n'})))
    case('rule41: pinned both ok', inbox_batch_gate_errors(
        [_r41n], {PRE + _r41r}, [],
        {_r41n: f'---\nlifecycle: CLAIMABLE\nskill_sha: {_r41_pin}\n---\n'},
        existing_contents={
            _r41r: f'---\nlifecycle: CLAIMABLE\nskill_sha: {_r41_pin}\n---\n'}) == [])
    # Rule 23 role-claim mirror: reviewer lane claiming a builder instance
    # refuses; seal of a landed claim with the same lane prefix exempts.
    _rc_inst = 'job_instances/ZZPLANT-R1.md'
    _rc_new = '---\ninstance_id: ZZPLANT-R1\nrole: builder\nlifecycle: CLAIMED\nclaimed_by: Reviews-9999\n---\nbody\n'
    _rc_note = 'hq/inbox_ravi/r-9002.md'; _rc_lock = 'hq/inbox_ravi/_alloc/r-9002.lock'
    case('rule23: reviewer lane claiming builder instance refused', any(
        'role-claim' in e for e in inbox_batch_gate_errors(
            [_rc_note, _rc_lock, _rc_inst], set(), [],
            {_rc_inst: _rc_new}, existing_contents={})))
    case('rule23: same-lane-prefix landed claim exempt', inbox_batch_gate_errors(
        [_rc_note, _rc_lock, _rc_inst], {PRE + _rc_inst}, [],
        {_rc_inst: _rc_new},
        existing_contents={_rc_inst: _rc_new.replace('Reviews-9999', 'Reviews-1111')}) == [])
    case('rule23: other-lane landed claim still refused', any(
        'role-claim' in e for e in inbox_batch_gate_errors(
            [_rc_note, _rc_lock, _rc_inst], {PRE + _rc_inst}, [],
            {_rc_inst: _rc_new},
            existing_contents={_rc_inst: _rc_new.replace('Reviews-9999', 'Execute-1111')})))
    # Rule 22 asks content (r-1398 residual, queueR331): routed A-<n>
    # cites verify against asks.jsonl content on this route too.
    _asks_c = json.dumps({'ev': 'add', 'id': 'A-102', 'job': 'x'}) + '\n'
    _routed = good + 'a2: routed Ravi-main A-102\n'
    _good_t2 = good_t + '2. route\n'
    case('rule22: routed real ask ok (asks content supplied)',
         inbox_batch_gate_errors([resp, rlog], set(), [],
             {resp: _routed, tldr: _good_t2, rlog: 'session_id: s1\nRUN y exit 0\n',
              'hq/asks.jsonl': _asks_c}) == [])
    case('rule22: routed invented ask refused (asks content supplied)',
         any('no such ask' in e and 'rule 22' in e for e in
             inbox_batch_gate_errors([resp, rlog], {PRE + 'hq/asks.jsonl'}, [],
                 {resp: _routed.replace('A-102', 'A-999'), tldr: _good_t2,
                  rlog: 'session_id: s1\nRUN y exit 0\n',
                  'hq/asks.jsonl': _asks_c})))
    # tldr0604: local-read path (contents=None) must load the resp session
    # log itself; omitting it refused every honest resp commit as unproven.
    global L
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'hq', 'lane_tldr', 'Context'))
        for rel, text in ((resp, good), (tldr, good_t),
                          (rlog, 'session_id: s1\nRUN y exit 0\n')):
            open(os.path.join(d, rel), 'w').write(text)
        old_L = L; L = d + '/'
        try:
            case('lane resp local-read honest pair ok (tldr0604)',
                 inbox_batch_gate_errors([resp, rlog], set(), []) == [])
            open(os.path.join(d, rlog), 'w').write('session_id: other\n')
            case('lane resp local-read wrong session refused (tldr0604)',
                 inbox_batch_gate_errors([resp, rlog], set(), []))
            # Rule 22 local-read: asks.jsonl loaded from L itself, so an
            # invented routed ask refuses on the real enqueue path.
            open(os.path.join(d, rlog), 'w').write('session_id: s1\nRUN y exit 0\n')
            os.makedirs(os.path.join(d, 'hq'), exist_ok=True)
            open(os.path.join(d, 'hq', 'asks.jsonl'), 'w').write(_asks_c)
            open(os.path.join(d, tldr), 'w').write(_good_t2)
            open(os.path.join(d, resp), 'w').write(_routed)
            case('rule22: local-read routed real ask ok',
                 inbox_batch_gate_errors([resp, rlog], set(), []) == [])
            open(os.path.join(d, resp), 'w').write(_routed.replace('A-102', 'A-999'))
            case('rule22: local-read routed invented ask refused',
                 any('no such ask' in e for e in
                     inbox_batch_gate_errors([resp, rlog], {PRE + 'hq/asks.jsonl'}, [])))
        finally:
            L = old_L
    return ok


REPORT_ID = re.compile(r'^(((?:TLDR|WAKEUP)-[A-Z]?\d{4}[a-z]?)|(LIAISON|MANIFESTO)-\d{4}[a-z]?)$')  # WAKEUP- ids accepted beside legacy TLDR- (Hadi 22:19-22:22)  # lane ids TLDR-B0630/TLDR-P0629 (TestB 0628+0630 F1 repeat)

def test_report_phantom():
    """PHANTOM GATE (Context 0030 + 0100 F3, same mechanism twice): a
    TLDR-<HHMM> call whose --files set was not rowless (0100: .txt briefs)
    self-minted its report row status running, then hit the claimed/running
    held-locally return: exit 0, files held in <row>.files, NOTHING in
    QUEUE.jsonl -- caller read success, work never landed. Report ids are
    checkpoint commits, not claimed jobs: every call must queue. Planted:
    (1) self-mint shape queues on the first call, row done, no held file;
    (2) a legacy running report row with held files queues and flushes them;
    (3) a normal claimed job still holds locally (one commit at its end).
    Temp tree + temp queue; claim_gate/seal validators stubbed (their own
    planted tests cover them), zero GitHub, real QUEUE untouched."""
    import types
    global L, LOG
    results = {'lane_report_ids': all(REPORT_ID.match(x) for x in
               ('TLDR-0632', 'TLDR-B0630', 'TLDR-P0629', 'TLDR-0632a'))
               and not REPORT_ID.match('TLDR-BX630')}
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'jobs', 'ctx')); os.makedirs(os.path.join(d, 'hq'))
        os.makedirs(os.path.join(d, 'context'))
        open(os.path.join(d, 'hq', 'NUMBERS.json'), 'w').write('{}\n')  # non-rowless
        open(os.path.join(d, 'hq', 'held.md'), 'w').write('# held\n')
        old_L, old_LOG = L, LOG
        old_q = (gitq.L, gitq.QD, gitq.QUEUE, gitq.LOCK)
        L, LOG = d + '/', os.path.join(d, 'jobcommit.log')
        gitq.L = d + '/'; gitq.QD = d + '/gitq/'
        gitq.QUEUE = gitq.QD + 'QUEUE.jsonl'; gitq.LOCK = gitq.QD + 'QUEUE.lock'
        stub_cg = types.ModuleType('claim_gate')
        for _n in ('gate_landed_pending', 'gate_verdict_pending', 'gate_dup_review',
                   'gate_expired_handoff', 'gate_dup_terminal', 'gate_consumer'):
            setattr(stub_cg, _n, lambda *a, **k: [])
        stub_sv = types.ModuleType('seal_validate'); stub_sv.validate = lambda line: []
        old_mods = {k: sys.modules.get(k) for k in ('claim_gate', 'seal_validate')}
        sys.modules['claim_gate'] = stub_cg; sys.modules['seal_validate'] = stub_sv
        def queued():
            if not os.path.exists(gitq.QUEUE): return []
            return [json.loads(l) for l in open(gitq.QUEUE) if l.strip()]
        try:
            rc = main(['TLDR-9999', 'planted phantom shape', '--files', 'hq/NUMBERS.json',
                       '--author', 'ravi'])
            q = queued(); row = open(os.path.join(d, 'jobs', 'ctx', 'TLDR-9999.md')).read()
            results['self_mint_queues'] = (rc == 0 and len(q) == 1
                and 'hq/NUMBERS.json' in q[0]['files']
                and 'jobs/ctx/TLDR-9999.md' in q[0]['files']
                and fmval(row, 'status') == 'done'
                and not os.path.exists(os.path.join(d, 'jobs', 'ctx', 'TLDR-9999.md.files')))
            print('planted self-mint TLDR-9999 non-rowless:', 'QUEUED' if results['self_mint_queues'] else 'PHANTOM-BAD',
                  'rc', rc, 'queue', len(q), 'status', fmval(row, 'status'))
            jp = os.path.join(d, 'jobs', 'ctx', 'TLDR-9998.md')
            now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
            open(jp, 'w').write('---\nid: TLDR-9998\nfamily: TLDR\nstage: report\nstatus: running\n'
                                'owner: ravi\nupdated: "%s"\nattempts: 1\n'
                                'target_file: plans/hq/FOCUS.md\n---\nlegacy running report row\n' % now)
            open(jp + '.files', 'w').write('hq/held.md\n')
            rc = main(['TLDR-9998', 'planted legacy running', '--files', 'hq/NUMBERS.json',
                       '--author', 'ravi'])
            q = queued(); row = open(jp).read()
            results['legacy_running_queues'] = (rc == 0 and len(q) == 2
                and 'hq/held.md' in q[1]['files'] and 'hq/NUMBERS.json' in q[1]['files']
                and fmval(row, 'status') == 'done' and not os.path.exists(jp + '.files'))
            print('planted legacy running TLDR-9998:', 'QUEUED' if results['legacy_running_queues'] else 'PHANTOM-BAD',
                  'rc', rc, 'queue', len(q), 'status', fmval(row, 'status'))
            jp = os.path.join(d, 'jobs', 'ctx', 'PLANTED-CLAIMED.md')
            open(jp, 'w').write('---\nid: PLANTED-CLAIMED\nfamily: GATE\nstage: work\nstatus: claimed\n'
                                'owner: ravi\nupdated: "%s"\nattempts: 1\n'
                                'target_file: plans/hq/FOCUS.md\n---\nplanted claimed\n' % now)
            rc = main(['PLANTED-CLAIMED', 'planted progress', '--files', 'hq/NUMBERS.json',
                       '--author', 'ravi'])
            results['claimed_still_held'] = (rc == 0 and len(queued()) == 2
                                             and os.path.exists(jp + '.files'))
            print('planted claimed job progress:', 'HELD' if results['claimed_still_held'] else 'QUEUED-BAD',
                  'rc', rc, 'queue', len(queued()))
        finally:
            L, LOG = old_L, old_LOG
            gitq.L, gitq.QD, gitq.QUEUE, gitq.LOCK = old_q
            for k, v in old_mods.items():
                if v is None: sys.modules.pop(k, None)
                else: sys.modules[k] = v
    ok = all(results.values()) and len(results) == 4  # +lane_report_ids
    print('REPORT-PHANTOM-TEST', 'PASS' if ok else 'FAIL')
    return ok


def main(argv):
    if argv == ['--test']:
        # Self-contained planted tests only; --test-atom-src-cite reads
        # live beat files, so it stays its own flag.
        ok = test_binary_queue_gate()
        ok = test_body_claim_future_stamp() and ok
        ok = test_future_body_stamp() and ok
        ok = test_claim_future_stamp_gate() and ok
        ok = test_esc_claim_gate() and ok
        ok = test_review_claim_flip_gate() and ok
        ok = test_dup_fm_gate() and ok
        ok = test_fm_yaml_gate() and ok
        ok = test_fm_yaml_repair() and ok
        ok = test_seal_files_gate() and ok
        ok = test_review_name_gate() and ok
        ok = test_control_gate() and ok
        ok = test_plans_root() and ok
        ok = test_delete_queue() and ok
        ok = test_delete_live_gate() and ok
        ok = test_rowless() and ok
        ok = test_inbox_batch_gate() and ok
        ok = test_report_phantom() and ok
        ok = test_unlanded_pin() and ok
        print('jobcommit --test', 'PASS' if ok else 'FAIL')
        return 0 if ok else 1
    if argv == ['--test-binary-queue']:
        return 0 if test_binary_queue_gate() else 1
    if argv == ['--test-atom-src-cite']:
        return 0 if test_atom_src_cite() else 1
    if argv == ['--test-body-future-stamp']:
        return 0 if (test_body_claim_future_stamp() and test_future_body_stamp()) else 1
    if argv == ['--test-claim-future-stamp']:
        return 0 if test_claim_future_stamp_gate() else 1
    if argv == ['--test-esc-claim']:
        return 0 if test_esc_claim_gate() else 1
    if argv == ['--test-review-claim-flip']:
        return 0 if test_review_claim_flip_gate() else 1
    if argv == ['--test-rowless']:
        return 0 if test_rowless() else 1
    if argv == ['--test-inbox-batch-gate']:
        return 0 if test_inbox_batch_gate() else 1
    if argv == ['--test-delete-queue']:
        return 0 if test_delete_queue() else 1
    if argv == ['--test-delete-live']:
        return 0 if test_delete_live_gate() else 1
    if argv == ['--test-report-phantom']:
        return 0 if test_report_phantom() else 1
    if argv == ['--test-review-name-gate']:
        return 0 if test_review_name_gate() else 1
    if argv[:1] == ['--repair-yaml']:
        # A-606 explicit repair route: rewrite each named instance file
        # only when fm_yaml_repair verifies; clean files are a no-op,
        # unrepairable files are left byte-identical and named (exit 31).
        if len(argv) < 2:
            print('usage: jobcommit.py --repair-yaml <instance.md> [...]'); return 2
        rc = 0
        for path in argv[1:]:
            text = open(path).read()
            repaired, report = fm_yaml_repair(text)
            if repaired:
                open(path, 'w').write(repaired)
                print(f'REPAIRED {path}: {report}')
            elif 'already parses' in report:
                print(f'OK {path}: {report}')
            else:
                print(f'REPAIR REFUSED {path}: {report}'); rc = 31
        return rc
    if len(argv) < 2 or argv[0].startswith('-'):
        print(__doc__); return 1
    job_id, what = argv[0], argv[1]
    extra, author, job_only, dry_run = [], 'ravi', None, False
    i = 2
    while i < len(argv):
        if argv[i] == '--files':
            i += 1
            while i < len(argv) and not argv[i].startswith('--'):
                f = argv[i]; f = f if f.startswith('/') else (L + f[len('plans/'):] if f.startswith('plans/') else L + f)
                extra.append(os.path.realpath(f)); i += 1
            continue
        if argv[i] == '--author': author = argv[i + 1]; i += 2; continue
        if argv[i] == '--job-only': job_only = True; i += 1; continue
        if argv[i] == '--with-beats': job_only = False; i += 1; continue
        if argv[i] == '--dry-run': dry_run = True; i += 1; continue
        i += 1
    # BINARY-QUEUE GATE (row 46020): refuse binary --files before any
    # claim/normalize/held-locally side effect; --job-only drops --files.
    if extra and job_only is not True and refuse_binary(job_id, extra):
        return 29
    # DELETE-QUEUE (2026-12-15): classify --files before any side effect.
    # Missing locally + on muse/sz-jobs = deletion; missing everywhere =
    # refused by name (exit 33), never silently dropped from the count.
    extra_present, extra_deletes = [], []
    if extra and job_only is not True:
        extra_present, extra_deletes, _missing = classify_extra(extra)
        if _missing:
            for _p in _missing:
                print(f'jobcommit: REFUSED {job_id} - --files path {os.path.relpath(_p, os.path.realpath(L))} '
                      f'exists neither locally nor on {BR}; fix the path (or fetch the mirror if it '
                      'landed remotely since), then commit again')
            return 33
        _live_del = live_delete_offenders(
            [os.path.relpath(p, os.path.realpath(L)) for p in extra_deletes])
        if _live_del:
            for _r, _lc, _by, _src in _live_del:
                print(f'jobcommit: REFUSED {job_id} - deletion of {_r} refused: fresh lifecycle '
                      f'{_lc} claimed_by {_by or "?"} ({_src}); a live instance is never deleted '
                      f'under its worker (W1DEL-1557a) - let it finish, or kill/reclaim it first, '
                      f'then delete and commit again')
            return 37
    # REVIEW-NAME GATE (exit 38): present _reviews/*.md the census grammar
    # cannot parse refuses before any side effect; deletions excluded above.
    if extra_present and job_only is not True:
        _rn = review_name_offenders(
            [os.path.relpath(p, os.path.realpath(L)) for p in extra_present])
        if _rn:
            for _r in _rn:
                print(f'jobcommit: REFUSED {job_id} - {_r} filename is unparseable by '
                      'review_census.py (canonical <TYPE>-<ravi|noema>-r<N>.md, owner '
                      'resp<N>.md, named resp-<word>.md, or attack/probe/crossreview note); '
                      'rename it (e.g. resp-v10 -> resp-vten or resp10) and commit again')
            return 38
    # BATCH-GATE MIRROR (exit 34): alloc pairing + duplicate inbox id,
    # before any row mint/held-locally side effect. See inbox_batch_gate_errors.
    if extra_present and job_only is not True:
        _ibg = inbox_batch_gate_errors(
            [os.path.relpath(p, os.path.realpath(L)) for p in extra_present])
        if _ibg:
            for _e in _ibg: print(f'jobcommit: REFUSED {job_id} - {_e}')
            print('jobcommit: fix the refused item above (alloc pairing: note + _alloc '
                  'lock same --files set; rule 16 work-claim lock; rule 17 found/did '
                  'binding; rule 18 expiry; rule 19 append-only registry; rule 20 new checker + executable consumer same --files set), then commit again')
            return 34
    hits = find_jobs(job_id)
    _rl_rels = [os.path.relpath(p, os.path.realpath(L)) for p in extra_present + extra_deletes]
    if not hits and job_only is not True and rowless_ok(_rl_rels):
        # PAPER-2015: catalog work commits without minting/writing a ctx row.
        _files = list(extra_present)
        _drels = [os.path.relpath(p, os.path.realpath(L)) for p in extra_deletes]
        try:  # historical-wake exception needs landed rels (n-3077/r-2433)
            _landed = {k[len(PRE):] for k in json.load(open(REMOTE_MAP))
                       if k.startswith(PRE)}
        except Exception:
            _landed = None
        _swi = seal_without_instance([(os.path.relpath(_f, os.path.realpath(L)),
                                       open(_f, errors='ignore').read()) for _f in _files],
                                      existing=_landed)
        if _swi:
            for _iid, _tr in _swi:
                print(f'jobcommit: REFUSED {job_id} - {_tr} claims submitted for {_iid} but job_instances/{_iid}.md is not in --files; the seal would not land (Context 0508). Add the instance + deliverables + submit note and commit again')
            return 35
        for _f in _files:
            _sv = stale_version_field(_f, open(_f, errors='ignore').read())
            if _sv:
                print(f'jobcommit: REFUSED {job_id} - {_f} internal version {_sv} != filename version'); return 17
        _pin_add, _pin_errs = unlanded_pin_errors(_files)   # MAIN-2021r: mint-on-claim commits are rowless (MINTONCLAIM-TestB-1957)
        if _pin_errs:
            for _e in _pin_errs: print(f'jobcommit: REFUSED {job_id} - unlanded pin: {_e}')
            return 36
        for _pa in _pin_add:
            print(f'jobcommit: {job_id} auto-adds pinned input {os.path.relpath(_pa, os.path.realpath(L))} (not landed; a CLAIMABLE instance never lands before its pins)')
            _files.append(_pa)
        _rn = review_name_offenders(   # exit 38: pin auto-adds included
            [os.path.relpath(_f, os.path.realpath(L)) for _f in _files])
        if _rn:
            for _r in _rn:
                print(f'jobcommit: REFUSED {job_id} - {_r} filename is unparseable by review_census.py; rename it and commit again')
            return 38
        if dry_run:
            print(f'jobcommit: DRY-RUN {job_id} rowless files={len(_files)} deletions={len(_drels)}')
            for _f in _files: print('  ' + os.path.relpath(_f, L))
            for _r in _drels: print('  DELETE ' + _r)
            return 0
        e = gitq.enqueue(job_id, f'catalog/done: {what}', author, _files, deletes=_drels)
        _del = f', {len(e["deletes"])} deletions' if e.get('deletes') else ''
        line = (f'{datetime.datetime.now(ZoneInfo("America/New_York")):%Y-%m-%d %H:%M:%S} QUEUED {job_id} '
                f'catalog/done (rowless): {what} ({len(e["files"])} files{_del}, depth {gitq.depth()})')
        open(LOG, 'a').write(line + '\n'); print(line)
        return 0
    if not hits and REPORT_ID.match(job_id):
        # Standing report jobs (2026-12-15): a TLDR/liaison/manifesto run has
        # no minted row, so its jobcommit always failed and its files stayed
        # local (runs 06:27, 07:12, 07:27, 07:42, 08:22). Mint the run's own
        # row here so the run's files land under its id like any other job.
        # PHANTOM (Context 0030 + 0100 F3): minted status running, the row
        # then hit the claimed/running held-locally return below -- exit 0,
        # nothing in QUEUE.jsonl, caller read success. A report id is a
        # checkpoint commit, not a claimed job with an end call coming:
        # mint done so THIS call queues (test_report_phantom).
        jp = L + 'jobs/ctx/' + job_id + '.md'
        now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
        with open(jp, 'w') as fh:
            fh.write('---\nid: %s\nfamily: %s\nstage: report\nstatus: done\n'
                     'owner: ravi\nupdated: "%s"\nattempts: 1\n'
                     'target_file: plans/hq/FOCUS.md\n---\n'
                     'Standing report run; row minted by jobcommit itself.\n'
                     % (job_id, job_id.split('-')[0], now))
        hits = [jp]
    if not hits: print(f'jobcommit: no job file with id {job_id}'); return 1
    if len(hits) > 1:
        print(f'jobcommit: REFUSED - {len(hits)} job files share id {job_id}: '
              + ', '.join(os.path.relpath(h, L) for h in hits) + ' - give one a unique id first'); return 4
    jp = hits[0]
    owner = fmval(open(jp).read(), 'owner') or author
    if not claim_ok(jp, owner):
        print(f'jobcommit: LOST {os.path.relpath(jp, L)} - claimed first by {open(jp + ".claim").read().strip()}'); return 3
    _jt0 = open(jp).read()
    if job_only is None:  # create commit defaults job-only (row 2324)
        job_only = (fmval(_jt0, 'status') == 'pending' and fmval(_jt0, 'attempts') in ('0', '')
                    and not extra)
    beats = [] if job_only else beat_files(fmval(_jt0, 'beat'), job_id)
    if job_only: extra = []; extra_present = []; extra_deletes = []
    if extra:
        # L-130 / dispatcher LOG 03:15: explicit --files is the exact changed set.
        # Sweeping the whole beat range (79 files for B046-B109) pushed stale local
        # copies of untouched beat files under this job id, overwriting newer edits.
        beats = [b for b in beats if b in extra]
    normalize(jp, beats)
    jt = open(jp).read()
    if fmval(jt, 'status') in ('done', 'done-unreviewed', 'pending', 'skipped', 'deferred') and os.path.exists(jp + '.claim'):
        os.remove(jp + '.claim')
    stage, status = fmval(jt, 'stage') or '?', fmval(jt, 'status') or '?'
    files = [jp] + beats + extra_present
    delete_rels = [os.path.relpath(p, os.path.realpath(L)) for p in extra_deletes]
    # CLAIM/FLIP FUTURE-STAMP GATE (GATE-FUTURE-STAMP-0913 row 47785): before
    # the held-locally claim return below, which bypassed every future-stamp
    # gate (47437 claim stamped 09:16 in-tree at 09:13 collect). See
    # future_stamp_refusal.
    _fsr = future_stamp_refusal(job_id, jt, files)
    if _fsr:
        print(_fsr[1]); return _fsr[0]
    if dry_run:
        print(f'jobcommit: DRY-RUN {job_id} job_only={job_only} files={len(files)} '
              f'deletions={len(delete_rels)} beat_files={len(beats)}')
        for _f in files: print('  ' + os.path.relpath(_f, L))
        for _r in delete_rels: print('  DELETE ' + _r)
        return 0
    if REPORT_ID.match(job_id) and status in ('claimed', 'running', 'RUNNING', 'paused', 'PAUSED'):
        # PHANTOM legacy rows (0030/0100 F3): a report row minted running by
        # the old self-mint (or flipped back) must not hold this call locally
        # with exit 0 and an empty queue. Report ids queue at every call:
        # flip to done and fall through to enqueue (held .files flush below).
        jt = re.sub(r'^status:.*$', 'status: done', jt, count=1, flags=re.M)
        open(jp, 'w').write(jt); normalize(jp, beats); jt = open(jp).read()
        stage, status = fmval(jt, 'stage') or '?', fmval(jt, 'status') or '?'
        print(f'jobcommit: {job_id} report row was claimed/running - flipped done so this call queues (phantom guard)')
    if status in ('claimed', 'running', 'RUNNING', 'paused', 'PAUSED'):
        # Hadi 18:47: ONE commit per job, at its end. Claim/progress steps stay local (the claim lock
        # above still protects first-claim-wins); the end call enqueues every file the job touched.
        pend = jp + '.files'
        with open(pend, 'a') as f:
            for x in files: f.write(os.path.relpath(x, os.path.realpath(L)) + '\n')
        if delete_rels:
            with open(jp + '.deletes', 'a') as f:
                for x in delete_rels: f.write(x + '\n')
        print(f'jobcommit: {job_id} {stage}/{status} held locally (one commit per job at its end)'
              + (f' ({len(delete_rels)} deletions held)' if delete_rels else ''))
        return 0
    pend = jp + '.files'
    if os.path.exists(pend):
        # A held file deleted before the end call becomes a deletion if it is
        # on the branch; missing everywhere is named, never silently dropped.
        _held = [os.path.realpath(L + x) for x in open(pend).read().split()]
        _hp, _hd, _hm = classify_extra(_held)
        files += _hp
        delete_rels += [os.path.relpath(p, os.path.realpath(L)) for p in _hd]
        for _p in _hm:
            print(f'jobcommit: WARNING {job_id} - held path {os.path.relpath(_p, os.path.realpath(L))} '
                  f'exists neither locally nor on {BR}; not queued')
        os.remove(pend)
    if os.path.exists(jp + '.deletes'):
        delete_rels += [x for x in open(jp + '.deletes').read().split() if x]
        os.remove(jp + '.deletes')
    # A path recreated (or re-listed present) after its deletion was held wins.
    _present_rels = {os.path.relpath(p, os.path.realpath(L)) for p in files}
    delete_rels = sorted({r for r in delete_rels if r not in _present_rels})
    # ID GATE (Teamwork audit 29): malformed front-matter id (row 7014 id: f"GAPCLOSE-...")
    # breaks lookup/report; refuse until the id is a plain token matching the job id.
    # Lowercase allowed after the first char: insert beats carry a suffix (LAYER-B079a-1, B075a) - fix 3349.
    _fid = fmval(jt, 'id') or ''
    if not re.match(r'^[A-Z0-9][A-Za-z0-9-]*$', _fid) or _fid != job_id:
        print(f'jobcommit: REFUSED {job_id} - front-matter id {_fid!r} malformed or != job id; fix plans/jobs/ctx row id first'); return 6
    # DUP-FM GATE (48079; extended 2026-12-16 n-2073 SEG-IMAGE R2 union-merge):
    # scan ctx rows AND job_instances; duplicate fm keys refuse either route.
    for _f in files:
        if re.search(r'(jobs/ctx|job_instances)/[^/]+\.md$', _f):
            _dk = dup_fm_keys(open(_f, errors='ignore').read())
            if _dk:
                print(f'jobcommit: REFUSED {job_id} - duplicate front-matter key(s) {", ".join(_dk)} in {os.path.basename(_f)}; dedupe to one key (freshest updated) and commit again'); return 31
        # FM-YAML GATE (A-405/A-428): an instance whose front matter does not
        # parse is invisible to lane_wake and blocks the review-deadline sweep.
        if re.search(r'job_instances/[^/]+\.md$', _f) and os.path.exists(_f):
            _ye = fm_yaml_error(open(_f, errors='ignore').read())
            if _ye:
                print(f'jobcommit: REFUSED {job_id} - front matter of {os.path.basename(_f)} does not parse as YAML ({_ye}); history-split records route through: python3 plans/context/jobcommit.py --repair-yaml {_f} (A-606, never hand-edit), other values quote ": " and commit again'); return 31
    # ATOM-SRC-CITE GATE (GATE-SRC-CITE-0143): a PLAN-ATOM row enqueue (or any
    # commit carrying a plan atom) refuses when the atom's src file:line cites
    # drifted to a blank or keyword-unrelated line. See atom_src_cite_errors.
    _atoms = [f for f in files if re.search(r'/plan/atoms/[^/]+\.md$', f)]
    _fam = fmval(jt, 'family')
    if status in ('done', 'done-unreviewed') and (_fam.startswith('PLAN-ATOM') or job_id.startswith('ATOM-')):
        _ap = L + f'plan/atoms/{job_id}.md'
        if os.path.exists(_ap) and _ap not in _atoms: _atoms.append(_ap)
    for _f in files:
        if re.search(r'jobs/ctx/\d+\.md$', _f):
            _rt = open(_f, errors='ignore').read(4000)
            if fmval(_rt, 'status') in ('done', 'done-unreviewed') and fmval(_rt, 'family').startswith('PLAN-ATOM'):
                _ap = L + f"plan/atoms/{fmval(_rt, 'id')}.md"
                if os.path.exists(_ap) and _ap not in _atoms: _atoms.append(_ap)
    for _ap in sorted(set(_atoms)):
        _errs = atom_src_cite_errors(_ap)
        if _errs:
            for _e in _errs: print(f'jobcommit: REFUSED {job_id} - atom src cite drift in {os.path.basename(_ap)}: {_e}')
            print('jobcommit: re-point the cite at the line carrying the claim (or fix the claim), then commit again')
            return 26
    # CITE GATE (Hadi 2026-12-12 14:06: improve the checks, not more written rules). New invented
    # src: src/ cites, closures citing missing files, or sibling-only closures refuse the commit.
    cg = subprocess.run([sys.executable, os.path.join(L, 'context/citegate.py')] + [f for f in files if f.endswith('.md')],
                        capture_output=True, text=True)
    if cg.returncode == 5:
        print(cg.stdout.rstrip()); print(f'jobcommit: REFUSED {job_id} - fix the cite lines above (outside, existing source) and commit again'); return 5
    # STAMP GATE (Reviews REV-1543): a STAMP:Bxxx:NNN claim in the job body is not a closure
    # until that line in the beat file itself carries CLOSED (row 7107 restamp lived only in
    # the job file, B052.md:105 unstamped; row 7401 false restore claim same class).
    if status == 'done-unreviewed':
        for _beat, _ln in re.findall(r'STAMP:(B\d{3}(?:\.\d+)?[a-z]?):(\d+):', jt):
            _bp = L + f'context/{_beat}.md'
            _lines = open(_bp, errors='ignore').read().splitlines() if os.path.exists(_bp) else []
            _line = _lines[int(_ln)-1] if 0 < int(_ln) <= len(_lines) else ''
            if 'CLOSED' not in _line:
                print(f'jobcommit: REFUSED {job_id} - STAMP:{_beat}:{_ln} not landed: {_beat}.md:{_ln} has no CLOSED stamp; stamp the counted line itself, then commit again'); return 8
    # REPORT GATE (Reviews REV-1843 RETURN: producer-report-missing 27 done-unreviewed rows,
    # recurring 6+ runs despite brief gate): done-unreviewed without context/reports/<id>.md refuses.
    # REV-1543-1213: gate checked only the committing job_id, so a batch commit flipped
    # 20595 LAYER-BG-U05 done-unreviewed with no report (jobstats missing=2). Check EVERY
    # ctx row file in the commit set, not just the committing job.
    _report_missing = []
    for _f in files:
        if re.search(r'jobs/ctx/\d+\.md$', _f):
            _rt = open(_f, errors='ignore').read(4000)
            if fmval(_rt, 'status') == 'done-unreviewed':
                _rid = fmval(_rt, 'id')
                # REV-2143: fm report: <existing path> [token] is a real producer report
                # (jobstats _has_report counts it); gate refused 19560 whose slice report
                # plans/context/units/unit-13/b103_pause_exec2131.md exists.
                _rep = (fmval(_rt, 'report') or '').strip().strip('"').split()
                _rep_ok = bool(_rep) and os.path.exists(os.path.join(os.path.dirname(L.rstrip('/')), _rep[0].replace('section-zero/jobs/','')))
                if _rid and not _rep_ok and not os.path.exists(L + f'context/reports/{_rid}.md'):
                    _report_missing.append(_rid)
    if status == 'done-unreviewed' and not os.path.exists(L + f'context/reports/{job_id}.md') and job_id not in _report_missing:
        _report_missing.append(job_id)
    if _report_missing:
        print(f'jobcommit: REFUSED {job_id} - no producer report for done-unreviewed row(s) {", ".join(sorted(set(_report_missing)))}; write plans/context/reports/<id>.md (STATS + CLAIMS) and commit again'); return 9
    # LESSON GATE (row 7321): any commit touching plans/hq/LESSONS.md with duplicate
    # L-### heading ids is refused (exit 7) - renumber via lesson_id.py, never by hand.
    for _f in files:
        if os.path.basename(_f) == 'LESSONS.md':
            _d = lesson_dup_ids(open(_f, encoding='utf-8', errors='ignore').read())
            if _d:
                print(f'jobcommit: REFUSED {job_id} - duplicate lesson ids {", ".join(_d)} in plans/hq/LESSONS.md; renumber the later entry via plans/hq/lesson_id.py append/check and commit again'); return 7
    # DUP-REVIEW GATE (row 9159): open REVIEW row for an already-verdicted target refuses.
    _dup = dup_review_target(jt)
    if _dup:
        print(f'jobcommit: REFUSED {job_id} - duplicate review: target row {_dup} already carries a review verdict; close this row done/duplicate naming that verdict, never re-review'); return 10
    # LANDED/VERDICT-PENDING GATE (row 9825, Teamwork audit 43; third repeat):
    # claim_gate --landed-pending existed since row 9485 yet 3208 _landed 21:30
    # sat status pending (3206/3207 same fault) because no commit path called it.
    # Audit49: landed gate scoped to this commit's rows/job (unscoped blocked all
    # lanes on row=null/FAIL-review entries, dash-gate-block-0040). Refuses while
    # an owned _landed row is not done or any
    # verdict-NO row is still open; flipping that row done (with verdict/redo
    # cite) in this same commit passes, since the gate reads the file on disk.
    try:
        import claim_gate as _cg
        _scope_rows={int(os.path.basename(_f)[:-3]) for _f in files if re.match(r'\d+\.md$',os.path.basename(_f))}
        _pend = _cg.gate_landed_pending(scope_rows=_scope_rows, scope_jobs={job_id}) + _cg.gate_verdict_pending(scope_rows=_scope_rows) + _cg.gate_dup_review() + _cg.gate_expired_handoff(scope_rows=_scope_rows) + _cg.gate_dup_terminal(scope_rows=_scope_rows)  # audit70 + GATE-DUP-TERMINAL-2113 61981 scoped: expired dl in commit set refuses (gate existed audit68, no commit path called it; 11772/13811/13864/14443/15108)
    except Exception as _e:
        _pend = [f'landed/verdict-pending gate unreadable: {_e}']
    if _pend:
        for _p in _pend: print(f'jobcommit: REFUSED {job_id} - {_p}')
        print('jobcommit: flip the named row done with its verdict (or verdict-NO + redo cite) in this commit, then commit again'); return 11
    # CONSUMER GATE (M-03 RAVI_MISTAKES, ORCH-AUDIT-2257): FIX/TOOL row done needs consumer: + report
    # 'consumer-check: <consumer cmd>' with output — the path the consumer actually runs.
    try:
        import claim_gate as _cg2
        _rp = os.path.join(L, 'context', 'reports', job_id + '.md')
        _cons = _cg2.gate_consumer(jt, open(_rp).read() if os.path.exists(_rp) else '')
    except Exception as _e:
        _cons = []
        print(f'jobcommit: consumer gate unreadable ({_e}) - not enforced this commit')
    if _cons:
        for _p in _cons: print(f'jobcommit: REFUSED {job_id} - {_p}')
        return 12
    # DUP-GAP GATE (REV-FIX-2243): exact duplicate gap copy, one stamped one not, refuses.
    for _f in files:
        if re.match(r'B\d{3}[a-z]?\.md$', os.path.basename(_f)):
            _dups = dup_gap_copies(open(_f, errors='ignore').read())
            if _dups:
                print(f'jobcommit: REFUSED {job_id} - duplicate gap copies in '
                      f'{os.path.basename(_f)}: ' + '; '.join(f'{k} lines {ls}' for k, ls in _dups)
                      + '; stamp every counted copy on its own line (or drop the copy), then commit again')
                return 12
    # DESC GATE (CTXREV-2313): a desc dropping locked sentences recurred three times
    # (unit-02 B019 19:52, unit-03 desc_v2 B035a + unit-05 desc_v1 B052a/B053a 23:13)
    # because transcript_check existed but no commit path forced running it. Committing
    # any unit desc*.json now runs the gate on that unit; defects refuse the commit.
    for _unit in sorted({os.path.dirname(_f) for _f in files
                         if re.search(r'/units/unit-\d+/desc[^/]*\.json$', _f)}):
        _tc = subprocess.run([sys.executable, os.path.join(L, 'context/transcript_check.py'), _unit],
                             capture_output=True, text=True)
        if _tc.returncode != 0:
            print(_tc.stdout.rstrip())
            print(f'jobcommit: REFUSED {job_id} - desc in {os.path.basename(_unit)} does not cover '
                  'the locked transcript; add the missing panels (exact locked lines) and commit again')
            return 13
    # SHORT-REVIEW GATE (REV-2343): see short_review_block.
    # REV-1013 RETURN: rows 15370/15371 flipped done with 9-key blocks via a
    # parent commit; exit14 saw only the committing job (L-543 class). Scan set.
    _short = short_review_block(jt)
    if _short and status == 'done':
        print(f'jobcommit: REFUSED {job_id} - review block missing keys {", ".join(_short)}; write the full 19-key measured block, then commit again'); return 14
    for _f in files:
        if re.search(r'jobs/ctx/\d+\.md$', _f):
            _st = open(_f, errors='ignore').read()
            _sm = re.search(r'^status:\s*(\S+)', _st, re.M)
            _ss = short_review_block(_st)
            if _ss and _sm and _sm.group(1) == 'done':
                print(f'jobcommit: REFUSED {job_id} - {_f} review block missing keys {", ".join(_ss)}; write the full 19-key measured block, then commit again'); return 14
    # OLD-LETTER GATE (REV-0013): see old_letter_on_pass_lines.
    for _f in files:
        if _f.endswith('.md'):
            _ol = old_letter_on_pass_lines(open(_f, errors='ignore').read(), job_id)
            if _ol:
                print(f'jobcommit: REFUSED {job_id} - old letter ids on own pass lines in {os.path.basename(_f)}: ' + ', '.join(f'{a}->{b}' for a,b in _ol) + '; rewrite to point ids (BEAT_IDS.md), then commit again')
                return 15
    # FUTURE-STAMP GATE (row 10510; row 10618: scan the whole commit set, not
    # only the committing job - a future-stamped row riding another job's
    # commit bypassed this gate; gitq.enqueue + pusher.plan_batch re-check).
    _fut = future_updated_gate(jt)
    if _fut:
        print(f'jobcommit: REFUSED {job_id} - updated "{_fut}" is in the future (America/New_York now {datetime.datetime.now(ZoneInfo("America/New_York")):%Y-%m-%d %H:%M}); stamp from the clock at write, never an estimated end, then commit again'); return 16
    _fut_set = gitq.future_updated_offenders(
        [os.path.relpath(os.path.realpath(_f), os.path.realpath(L)) for _f in files])
    if _fut_set:
        print(f'jobcommit: REFUSED {job_id} - job file(s) in this commit set stamped in the future: '
              + ', '.join(f'{_r} updated "{_s}"' for _r, _s in _fut_set)
              + f' (America/New_York now {datetime.datetime.now(ZoneInfo("America/New_York")):%Y-%m-%d %H:%M}); fix that row\'s stamp from the clock, then commit again'); return 16
    # VERSION-FIELD GATE (REV-0343): see stale_version_field.
    for _f in files:
        _sv = stale_version_field(_f, open(_f, errors='ignore').read())
        if _sv:
            print(f'jobcommit: REFUSED {job_id} - {_f} internal version {_sv} != filename version; '
                  'recompute the file for this version (never copy the previous version), then commit again')
            return 17
    # PRECHECKED GATE (REV-0413, REV-0543: B008 pre-checked x7 bypassed by
    # omitting beat file from --files; scan beat files unfiltered too).
    for _f in list(dict.fromkeys(files + beat_files(fmval(jt, 'beat'), job_id))):
        if _f.endswith('.md'):
            _pc = prechecked_gate(open(_f, errors='ignore').read(), job_id, status)
            if _pc:
                print(f'jobcommit: REFUSED {job_id} - {_pc} own pass lines pre-marked maturity: checked in {os.path.basename(_f)}; producers write maturity: raw only, checked is the reviewer flip, then commit again')
                return 18
    # EMPTY-VERDICT GATE (REV-0613): see empty_verdict_block.
    _ev = empty_verdict_block(jt)
    if _ev:
        print(f'jobcommit: REFUSED {job_id} - review block has empty {", ".join(_ev)}; producers write no review block, reviewers write the full measured verdict, then commit again'); return 19
    for _f in files:
        if re.search(r'jobs/ctx/\d+\.md$', _f):
            _ev = empty_verdict_block(open(_f, errors='ignore').read())
            if _ev:
                print(f'jobcommit: REFUSED {job_id} - {_f} review block has empty {", ".join(_ev)}; producers write no review block, reviewers write the full measured verdict, then commit again'); return 19
    # TARGET-FILE GATE (REV-0643): see missing_target_file.
    if missing_target_file(jt):
        print(f'jobcommit: REFUSED {job_id} - status {status} with no target_file; name the file this row changed (CORE R17), then commit again'); return 20
    # TARGET-FILE SET GATE (REV-0913 RETURN): rows 14537/14631 flipped
    # done-unreviewed with no fm target_file via 'parent commits' route;
    # exit20 saw only the committing job. Scan every ctx row in the set.
    for _f in files:
        if re.search(r'jobs/ctx/\d+\.md$', _f) and missing_target_file(open(_f, errors='ignore').read()):
            print(f'jobcommit: REFUSED {job_id} - {_f} status done/done-unreviewed with no fm target_file; name the file that row changed (CORE R17), then commit again'); return 22
    # BODY-REVIEW GATE (REV-0943 RETURN): see body_review_no_fm_block.
    for _f in files:
        if re.search(r'jobs/ctx/\d+\.md$', _f) and body_review_no_fm_block(open(_f, errors='ignore').read()):
            print(f'jobcommit: REFUSED {job_id} - {_f} carries a body REVIEW verdict with no fm 19-key review block; write the measured block, then commit again'); return 23
    _fb = future_body_stamp(jt)
    if _fb:
        print(f'jobcommit: REFUSED {job_id} - body stamp "{_fb}" is in the future (America/New_York now {datetime.datetime.now(ZoneInfo("America/New_York")):%H:%M}); stamp from the clock at write, then commit again'); return 21
    # GATE-ROW GATE (REV-1613-1213, L-614 repeat): see gate_row_missing.
    for _f in files:
        if re.search(r'jobs/ctx/[^/]+\.md$', _f):
            _gr = gate_row_missing(open(_f, errors='ignore').read())
            if _gr:
                print(f'jobcommit: REFUSED {job_id} - {_f} waits on gate(s) {", ".join(_gr)} with no plans/jobs/ctx/<GATE>.md row; mint the gate row first (L-614), then commit again')
                return 24
    # STAMP-TOKEN GATE (REV-1743-1213 RETURN): see stamp_token_missing.
    for _f in files:
        if re.search(r'jobs/ctx/[^/]+\.md$', _f):
            _st = stamp_token_missing(open(_f, errors='ignore').read())
            if _st:
                print(f'jobcommit: REFUSED {job_id} - {_f} own Check fails: {"; ".join(_st)}; align stamp token/check, then commit again')
                return 25
    # ESC-CLAIM GATE (GATE-ESC-CLAIM-0347 row35797): see esc_claim_gate.
    for _f in files:
        if re.search(r'jobs/ctx/[^/]+\.md$', _f):
            _ec = esc_claim_gate(open(_f, errors='ignore').read())
            if _ec:
                print(f'jobcommit: REFUSED {job_id} - {_ec}; then commit again')
                return 27
    # BODY-CLAIM FUTURE-STAMP GATE (GATE-BODY-FUTURE-STAMP-0543 row41171): see body_claim_future_stamp.
    for _f in files:
        if re.search(r'jobs/ctx/[^/]+\.md$', _f):
            _bc = body_claim_future_stamp(open(_f, errors='ignore').read())
            if _bc:
                print(f'jobcommit: REFUSED {job_id} - {_f} body claim stamp "{_bc}" is a future minute vs America/New_York now; stamp from the NY clock at write (L-745), then commit again')
                return 28
    # REVIEW-CLAIM FLIP GATE (GATE-REVIEW-CLAIM-FLIP-0713 row46194): see
    # review_claim_flip_gate. Scan every ctx row in the commit set (batch
    # flips ride parent commits, L-543 class); flipper = committing job id.
    for _f in files:
        if re.search(r'jobs/ctx/[^/]+\.md$', _f):
            _rc = review_claim_flip_gate(open(_f, errors='ignore').read(), (job_id,))
            if _rc:
                print(f'jobcommit: REFUSED {job_id} - {_rc}; then commit again')
                return 30
    # BINARY-QUEUE GATE at enqueue (row 46020): whole commit set, so a
    # binary held in <row>.files before this gate also refuses here.
    _pin_add, _pin_errs = unlanded_pin_errors(files)
    if _pin_errs:
        for _e in _pin_errs: print(f'jobcommit: REFUSED {job_id} - unlanded pin: {_e}')
        return 36
    for _pa in _pin_add:
        print(f'jobcommit: {job_id} auto-adds pinned input {os.path.relpath(_pa, os.path.realpath(L))} (not landed; a CLAIMABLE instance never lands before its pins)')
        files.append(_pa)
    if refuse_binary(job_id, files):
        return 29
    # CONTROL-ADOPT GATE (row 55103): seal/commit-schema, see control_seal_errors.
    _ctl_texts = [open(_f, errors='ignore').read() for _f in files
                  if re.search(r'jobs/ctx/[^/]+\.md$', _f)]
    _ctl = control_seal_errors(_ctl_texts, job_id, what,
        [os.path.relpath(os.path.realpath(_f), os.path.realpath(L)) for _f in files])
    if _ctl:
        for _e in _ctl: print(f'jobcommit: REFUSED {job_id} - control seal/schema: {_e}')
        print('jobcommit: seal only with receiver proof (valid seal: line / Job-Type trailers per plans/context/control/job_schemas.json), then commit again'); return 32
    # BATCH-GATE MIRROR at enqueue (exit 34): whole commit set, so a note
    # held in <row>.files without its lock also refuses here.
    _ibg = inbox_batch_gate_errors(
        [os.path.relpath(os.path.realpath(_f), os.path.realpath(L)) for _f in files])
    if _ibg:
        for _e in _ibg: print(f'jobcommit: REFUSED {job_id} - {_e}')
        print('jobcommit: fix the refused item above (alloc pairing: note + _alloc '
              'lock same --files set; rule 16 work-claim lock; rule 17 found/did '
              'binding; rule 18 expiry; rule 19 append-only registry; rule 20 new checker + executable consumer same --files set), then commit again')
        return 34
    # REVIEW-NAME GATE at enqueue (exit 38): whole commit set, so a bad
    # _reviews name held in <row>.files before this gate also refuses here.
    _rn = review_name_offenders(
        [os.path.relpath(os.path.realpath(_f), os.path.realpath(L)) for _f in files])
    if _rn:
        for _r in _rn:
            print(f'jobcommit: REFUSED {job_id} - {_r} filename is unparseable by '
                  'review_census.py; rename it (resp-<word> or resp<N>) and commit again')
        return 38
    _live_del = live_delete_offenders(delete_rels)   # held .deletes flush re-checked (exit 37)
    if _live_del:
        for _r, _lc, _by, _src in _live_del:
            print(f'jobcommit: REFUSED {job_id} - deletion of {_r} refused: fresh lifecycle '
                  f'{_lc} claimed_by {_by or "?"} ({_src}); a live instance is never deleted '
                  f'under its worker (W1DEL-1557a) - let it finish, or kill/reclaim it first, '
                  f'then delete and commit again')
        return 37
    e = gitq.enqueue(job_id, f'{stage}/{status}: {what}', author, files, deletes=delete_rels)
    _del = f', {len(e["deletes"])} deletions' if e.get('deletes') else ''
    line = f'{datetime.datetime.now(ZoneInfo("America/New_York")):%Y-%m-%d %H:%M:%S} QUEUED {job_id} {stage}/{status}: {what} ({len(e["files"])} files{_del}, depth {gitq.depth()})'
    open(LOG, 'a').write(line + '\n'); print(line)
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
