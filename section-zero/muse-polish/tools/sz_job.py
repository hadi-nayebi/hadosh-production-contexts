#!/usr/bin/env python3
"""sz_job.py: generic job pipeline helper (branches, API worktrees, commits, integration, job ledger, timing).
Video-agnostic plumbing for parallel work on one film branch. All git work goes through the GitHub Git Data
API with the stored token (no local clone, never a force push, never HQ.json). See plans/DISPATCH.md.

  ledger / timing (every job, real EST clock taken here, never typed by hand):
    sz_job.py job start  --family FIX|REVIEW|PLAN|OBSERVE --cat JSON-M --stretch b021-025 --agent 1a2b3c4d --title "..." [--branch B]
                                                   -> prints JOB id (J0001), appends a JOBS.md row (running)
                                                   add --lock b021-025[,root] to own fragment files (one owner each;
                                                   refused while another job holds one: the row is marked queued)
    sz_job.py job end J0001 --status pass|fail|done|blocked [--commit SHA] [--deliverable URL] [--note "..."]
                                                   -> fills end time + took, appends the TIMINGS.md row
      job end also needs --effective (effective|no effect|faked|pending|n/a: ...) and --lesson ("<playbook>: old → new" | "none: why");
      it logs plans/LESSONS.md and prints CONDENSE DUE after 5 jobs of one category (P090)
    sz_job.py job start --family REVIEW --of J0001 ...   -> refused if the reviewer is the agent that did J0001
    sz_job.py job audit                                  -> duplicate ids, short rows, missing effectiveness, self-reviews, stale running
    sz_job.py job pause J0001 --resume "next step (also in the job's RESUME.md)"   -> waiting >2 min: status paused,
                                                      worker released, locks KEPT for the resumer, TIMINGS row for the session
    sz_job.py job ready J0001 [--note "render done"]     -> the wait cleared: any free worker may resume it
    sz_job.py job resume J0001 --agent 5e6f7a8b [--lock root] [--of J0000]
                                                   -> new row J0002 "resumes J0001", locks move to J0002, prints J0002;
                                                      REVIEW rows keep their --of (read from the title; reviewer check
                                                      still applies); --lock adds locks to the resumed job (P134)
    sz_job.py job lock J0001 --lock b021-025            -> add locks to a running/paused job (refused, nothing changed, if
                                                      another job holds one). `root` is refused outside integrate unless
                                                      --force-reason "<why>" (logged, plans/LOCKS_LOG.md) (P130)
    sz_job.py locks [root] [--json]                     -> every lock: holder, since, age, holder status, last commit;
                                                      flags OVER 2 MIN (root) and STALE (root >10 min, no commit 10 min);
                                                      every other sz_job call warns when root is held >2 min (P130)
    sz_job.py job unlock J0001 --lock root              -> release one lock early (the rest stay until job end)
  shared job branch (P103): plans/ is a synced copy of muse/sz-jobs/section-zero/jobs; every job/lesson command above is
  one commit there ("J0123 start P078-R b082a-082d: <title>"), pulled and pushed fast-forward only: first push wins a
  claim, a refused push re-runs the command on the fresh state. See plans/README.md and tools/sz_jobsync.py.
    sz_job.py jobs status | jobs pull | jobs push -m "J0123 doc P078 b082a-082d: RESUME + checks" [paths...]
    sz_job.py lesson-condensed JSON-1 CND-3              -> CONDENSED job marks its category's lessons as condensed
    sz_job.py job set J0001 --status merged --commit SHA     (integrator)
    sz_job.py job set J0001 --status merged --effective "effective: contrast 2.1→6.3"   (CONDENSE / audit: effective|no effect|faked)
  branches / worktrees:
    sz_job.py branch muse/sz-b021-025              -> create from the integration branch head (no-op if it exists)
    sz_job.py worktree muse/sz-b021-025 DIR        -> local working copy of the film tree at that branch head
                                                      (files equal to the local mirror are hard-linked/copied, the rest downloaded)
    sz_job.py status DIR                           -> files changed in DIR since its base commit
    sz_job.py sync DIR                             -> merge the integration head into DIR's branch, refresh DIR
                                                      (no-op merge when the branch already contains it: J0198 crash
                                                      fixed; on a GitHub conflict a local 3-way merge is tried: clean
                                                      line merges + both-sides-insert hunks kept as live-then-branch,
                                                      .json results must parse; any other conflict = nothing written)
    sz_job.py commit DIR -m "J0001 B023 label contrast" [--job J0001]
                                                   -> ONE commit of every changed file on DIR's branch (refuses if the
                                                      branch moved since DIR's base: run sync first)
  integration (integrator only, after the REVIEW job of that exact commit PASSed):
    sz_job.py integrate muse/sz-b021-025 --review J0007 -m "v17: B021-025 ..." --card card.json
                                                   -> card.json = the change-log card Hadi reads on the live player's
                                                      loading page: {"title": "<=8 plain words", "bullets": ["1-3 short
                                                      lines: what he will see/hear"], "beats": "B021-B025", "timecode":
                                                      "2:04-2:40", "tag": "LIVE CHANGE"|"STORY"|"TOOL"}. It is added to
                                                      CHANGELOG.json IN THE SAME COMMIT (version, date, commit filled in).
                                                      Every merge needs one (DISPATCH section 12); --no-card "<why>" only
                                                      for a merge with nothing to see or hear.
                                                   -> ONE squashed commit on the integration branch (so the live
                                                      player's version goes up by exactly one), then the stretch branch
                                                      is merged forward to it (no force). Refuses if the integration
                                                      branch changed any of the same files since the stretch forked,
                                                      EXCEPT root + slates.json (P130): integrate takes root itself for
                                                      the merge, re-reads live and merges them structurally (include
                                                      added, slate dropped; same value changed on both sides or a time
                                                      insert = refused). --job J: J already holds root (legacy hold).
"""
import argparse, base64, datetime as dt, fcntl, hashlib, json, os, pathlib, re, shutil, sys, importlib.util

REPO = '/repos/hadi-nayebi/hadosh-production-contexts'
INTEGRATION = os.environ.get('SZ_INTEGRATION') or 'muse/section-zero-polish'   # env override: tests only
PREFIX = 'section-zero/muse-polish/'                       # film tree inside the repo
MIRROR = pathlib.Path.home() / 'workspace/section-zero/polish/push/section-zero/muse-polish'  # read-only source of identical files
POLISH = pathlib.Path(os.environ.get('SZ_POLISH', pathlib.Path.home() / 'workspace/section-zero/polish'))   # tests: a scratch copy
JOBS = POLISH / 'plans/JOBS.md'; TIMINGS = POLISH / 'TIMINGS.md'
NEVER = re.compile(r'(^|/)HQ\.json$')
SKIP_LOCAL = re.compile(r'(^|/)(_[^/]*|__pycache__/.*|.*\.pyc)$')   # scratch files never committed
TREE_DIRS = ('system/', 'tools/')                         # what a worktree holds
NY = dt.timezone(dt.timedelta(hours=-5))
try:
    from zoneinfo import ZoneInfo; NY = ZoneInfo('America/New_York')
except Exception: pass

_spec = importlib.util.spec_from_file_location('gh', str(pathlib.Path.home() / 'workspace/custom-connectors/custom.github-pat/bin/gh.py'))
gh = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(gh)

_js = importlib.util.spec_from_file_location('sz_jobsync', str(pathlib.Path(__file__).resolve().parent / 'sz_jobsync.py'))
jobsync = importlib.util.module_from_spec(_js); _js.loader.exec_module(jobsync); jobsync.gh = gh
ASSIGNEE = os.environ.get('SZ_ASSIGNEE', 'ravi')        # which Muse runs the job: ravi | noema (blank = ravi)
JOBSYNC = os.environ.get('SZ_JOBSYNC', '1') != '0'       # SZ_JOBSYNC=0: local only (tests, offline)

def now(): return dt.datetime.now(NY)
def api(method, path, body=None, ok=(200, 201)):
    st, r = gh.call(method, REPO + path, body)
    if st == 403 and 'rate limit' in json.dumps(r).lower() or st == 429:
        sys.exit(f'GitHub rate limit ({st}): hard stop, report it; do not retry')
    if st not in ok: sys.exit(f'GitHub {method} {path} -> {st}: {json.dumps(r)[:400]}')
    return r
def bsha(data): return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
def head(branch): return api('GET', f'/git/ref/heads/{branch}')['object']['sha']
def tree_of(commit):
    t = api('GET', f'/git/trees/{api("GET", f"/git/commits/{commit}")["tree"]["sha"]}?recursive=1')
    if t.get('truncated'): sys.exit('tree listing truncated')
    return {x['path'][len(PREFIX):]: x['sha'] for x in t['tree'] if x['type'] == 'blob' and x['path'].startswith(PREFIX)}

# ------------------------------------------------------------------ ledger + timing
HDR = ('| job | family | category | stretch | agent | title | start (EST) | end (EST) | took | status | effective | commit | deliverable | note | assignee |\n'
       '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n')
def _ledger(fn):
    JOBS.parent.mkdir(parents=True, exist_ok=True)
    with open(str(JOBS) + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if not JOBS.exists(): JOBS.write_text('# Section Zero job ledger (sz_job.py writes it; one row per job)\n\n' + HDR)
        lines = JOBS.read_text().splitlines(keepends=True)
        out = fn(lines); JOBS.write_text(''.join(out))
def _row(c): return '| ' + ' | '.join(str(x).replace('|', '/') for x in c) + ' |\n'
def _cells(l): return [x.strip() for x in l.strip().strip('|').split('|')]
def commit_link(sha): return f'[{sha[:7]}](https://github.com/hadi-nayebi/hadosh-production-contexts/commit/{sha})' if sha else '—'

LOCKS = POLISH / 'plans/locks'
def lock(names, jid):
    LOCKS.mkdir(parents=True, exist_ok=True); got = []
    for n in names:
        try: (LOCKS / n).mkdir(); (LOCKS / n / 'owner').write_text(f'{jid} {now():%Y-%m-%d %H:%M:%S}\n'); got.append(n)
        except FileExistsError:
            for g in got: shutil.rmtree(LOCKS / g, ignore_errors=True)
            sys.exit(f'{n} is held by ' + (LOCKS / n / 'owner').read_text().strip() + ': queue this job')
def unlock(jid):
    for d in LOCKS.glob('*') if LOCKS.exists() else []:
        o = d / 'owner'
        if o.exists() and o.read_text().split()[0] == jid: shutil.rmtree(d, ignore_errors=True)

def unlock_names(jid, names):
    for n in names:
        o = LOCKS / n / 'owner'
        if not o.exists(): continue
        if o.read_text().split()[0] != jid: sys.exit(f'{n} is held by ' + o.read_text().strip() + f', not {jid}')
        shutil.rmtree(LOCKS / n, ignore_errors=True)

LOCKABLE = ('running', 'paused', 'ready')
def job_lock(jid, names, add=True):
    """P134: add/release locks on a job that is already running (job start --lock only works at start)."""
    r = _jobrow(JOBS.read_text().splitlines(), jid) if JOBS.exists() else None
    if r is None: sys.exit(f'{jid} not in ledger')
    if add and r[9] not in LOCKABLE: sys.exit(f'{jid} is {r[9]}: locks are added only to running/paused/ready jobs')
    mine = [n for n in names if (LOCKS / n / 'owner').exists() and (LOCKS / n / 'owner').read_text().split()[0] == jid]
    if add: lock([n for n in names if n not in mine], jid)
    else: unlock_names(jid, names)

# ------------------------------------------------------------------ P130 root-lock rule
# Root is taken ONLY inside `integrate` (merge step, seconds). Builds/reviews commit to their own branch; integrate
# re-reads live at commit time and merges additive root/slates changes (new include, slate drop) structurally, so two
# stretches can integrate back to back. `job start/resume/lock --lock root` is refused unless --force-reason (logged).
# Holds older than 2 min are warned on every sz_job call; `sz_job.py locks` shows holder + age and flags STALE holds
# (>10 min, no commit from the holder for 10 min). Holds taken before P130 (e.g. J0196) are left as they are.
ROOT_LOCKS = ('root',)
AUTO_MERGE = ('system/scenes/section-zero-b001-035.final.json', 'system/scenes/section-zero/slates.json')
ROOT_FILE = AUTO_MERGE[0]
ROOT_WARN_S, STALE_S = 120, 600
LOCKLOG = POLISH / 'plans/LOCKS_LOG.md'

def lock_info(name):
    o = LOCKS / name / 'owner'
    if not o.exists(): return None
    t = o.read_text().split(); at = None
    try: at = dt.datetime.strptime(t[1] + ' ' + t[2], '%Y-%m-%d %H:%M:%S').replace(tzinfo=NY)
    except Exception: pass
    return {'name': name, 'holder': t[0] if t else '?', 'since': at, 'age': (now() - at).total_seconds() if at else None,
            'raw': o.read_text().strip()}

def _mmss(s): s = int(s or 0); return f'{s // 60}:{s % 60:02d}'

def root_warning():
    for n in ROOT_LOCKS:
        li = lock_info(n)
        if li and li['age'] and li['age'] > ROOT_WARN_S:
            print(f'WARNING {n} held by {li["holder"]} for {_mmss(li["age"])} (P130: root only inside integrate, <= 2 min; '
                  '`sz_job.py locks` for STALE check)', file=sys.stderr)

def _iso(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
def last_activity(holder):
    """Newest commit attributable to the holder: its film branch head (branch named in its ledger title) and any job-branch
    commit whose message starts with its job id. None if nothing found."""
    jid = holder.split('INTEGRATE-')[-1]; times = []
    r = _jobrow(JOBS.read_text().splitlines(), jid) if JOBS.exists() else None
    m = re.search(r'\(branch ([^)\s]+)\)', r[5]) if r and len(r) > 5 else None
    if m:
        st, c = gh.call('GET', REPO + f'/commits?sha={m.group(1)}&per_page=1')
        if st == 200 and c: times.append(_iso(c[0]['commit']['committer']['date']))
    st, cs = gh.call('GET', REPO + f'/commits?sha={jobsync.BRANCH}&per_page=60')
    if st == 200: times += [_iso(c['commit']['committer']['date']) for c in cs if c['commit']['message'].startswith(jid + ' ')]
    return (max(times), (r[9] if r and len(r) > 9 else '?')) if times else (None, (r[9] if r and len(r) > 9 else '?'))

def lock_report(name=None, api_ok=True):
    out = []
    for d in sorted(LOCKS.glob('*')) if LOCKS.exists() else []:
        if name and d.name != name: continue
        li = lock_info(d.name)
        if not li: continue
        flags, last, rs = [], None, '?'
        if d.name in ROOT_LOCKS and (li['age'] or 0) > ROOT_WARN_S: flags.append('OVER 2 MIN')
        if api_ok and d.name in ROOT_LOCKS and (li['age'] or 0) > STALE_S:   # fragment locks are held for a whole build
            last, rs = last_activity(li['holder'])
            if last is None or (now() - last).total_seconds() > STALE_S: flags.append('STALE')
        elif JOBS.exists():
            r = _jobrow(JOBS.read_text().splitlines(), li['holder'].split('INTEGRATE-')[-1]); rs = r[9] if r and len(r) > 9 else '?'
        if not li['holder'].startswith('INTEGRATE-') and rs not in ('running', 'paused', 'ready', '?'): flags.append(f'ORPHAN (holder is {rs})')
        out.append({'lock': d.name, 'holder': li['holder'], 'since': f'{li["since"]:%H:%M:%S}' if li['since'] else '?',
                    'age': _mmss(li['age']), 'holder_status': rs,
                    'last_commit': f'{last.astimezone(NY):%H:%M:%S}' if last else ('none' if d.name in ROOT_LOCKS and (li['age'] or 0) > STALE_S else '-'),
                    'flags': flags})
    return out

def print_locks(name=None):
    rows = lock_report(name)
    if not rows: print('no locks held'); return
    for r in rows:
        print(f"{r['lock']:<12} {r['holder']:<16} since {r['since']}  age {r['age']:>6}  holder {r['holder_status']:<10} "
              f"last commit {r['last_commit']:<9} {' '.join(r['flags'])}".rstrip())

def root_guard(names, reason, who):
    """P130 rule 2: refuse root outside integrate unless a reason is given; a forced hold is logged (plans/LOCKS_LOG.md)."""
    hit = [n for n in names if n in ROOT_LOCKS]
    if not hit: return ''
    if not reason:
        sys.exit('root is taken only inside `sz_job.py integrate` (P130: merge step only, <= 2 min). Build and review on your '
                 'branch; integrate takes root itself and auto-merges additive root/slates changes (include line, slate '
                 'drop). If you truly must hold root outside integrate: --force-reason "<why>" (logged in plans/LOCKS_LOG.md)')
    if not LOCKLOG.exists(): LOCKLOG.write_text('# Forced root holds (P130: root is normally taken only inside integrate)\n\n'
                                                '| when (EST) | job | locks | reason |\n|---|---|---|---|\n')
    with open(LOCKLOG, 'a') as fh: fh.write(_row([now().strftime('%Y-%m-%d %H:%M:%S'), who, ','.join(hit), reason]))
    return f' FORCED root ({reason})'[:120]

def _mark_forced(jid, names, reason):
    for n in names:
        o = LOCKS / n / 'owner'
        if n in ROOT_LOCKS and o.exists() and o.read_text().split()[0] == jid: o.write_text(o.read_text().rstrip('\n') + f' (forced: {reason})\n')

def jobsync_run_extra(run, edit, extra):
    return jobsync.txn(edit, extra) if JOBSYNC else edit()

def _txn(edit, extra=()):
    return jobsync.txn(edit, extra) if JOBSYNC else edit()

# ---- structural JSON 3-way merge for AUTO_MERGE files (rule 3)
class MergeConflict(Exception): pass
def _key(x):
    if isinstance(x, dict):
        if isinstance(x.get('id'), str): return ('id', x['id'])
        if '$include' in x: return ('inc', json.dumps(x['$include'], sort_keys=True))
        return None
    if isinstance(x, str): return ('s', x)
    return None
def _keyed(lst):
    ks = [_key(x) for x in lst]
    return ks if None not in ks and len(set(ks)) == len(ks) else None

def j3(b, o, l, path, notes):
    """base / ours (branch) / live. Disjoint changes merge; the same value changed differently on both sides, or an item
    one side deleted while the other changed it, is a MergeConflict. Lists merge item-wise when every item has an id /
    $include / is a string (an item the branch adds goes before its successor in the branch list, else after its
    predecessor: live's own additions stay first, story order kept)."""
    if o == b: return l
    if l == b or l == o: return o
    if isinstance(b, dict) and isinstance(o, dict) and isinstance(l, dict):
        out = {}
        for k in list(l) + [k for k in o if k not in l]:
            inb, ino, inl = k in b, k in o, k in l
            if inb and ino and inl: out[k] = j3(b[k], o[k], l[k], f'{path}/{k}', notes)
            elif inb and not ino and inl:
                if l[k] != b[k]: raise MergeConflict(f'{path}/{k}: branch deleted it, live changed it')
                notes.append(f'-{path}/{k}')
            elif inb and ino and not inl:
                if o[k] != b[k]: raise MergeConflict(f'{path}/{k}: live deleted it, branch changed it')
            elif not inb and ino and inl:
                if o[k] != l[k]: raise MergeConflict(f'{path}/{k}: added differently on both sides')
                out[k] = l[k]
            elif ino: out[k] = o[k]; notes.append(f'+{path}/{k}')
            elif inl: out[k] = l[k]
        return out
    if all(isinstance(x, list) for x in (b, o, l)):
        kb, ko, kl = _keyed(b), _keyed(o), _keyed(l)
        if kb is None or ko is None or kl is None: raise MergeConflict(f'{path}: list changed on both sides (items without ids)')
        B, O, L = dict(zip(kb, b)), dict(zip(ko, o)), dict(zip(kl, l))
        res = []
        for k in kl:
            if k in B and k not in O:
                if L[k] != B[k]: raise MergeConflict(f'{path}[{k[1]}]: branch deleted it, live changed it')
                notes.append(f'-{path}[{k[1]}]'); continue
            res.append((k, j3(B[k], O[k], L[k], f'{path}[{k[1]}]', notes) if k in B and k in O else L[k]))
        for k in ko:
            if k in B and k not in L:
                if O[k] != B[k]: raise MergeConflict(f'{path}[{k[1]}]: live deleted it, branch changed it')
        added = [k for k in ko if k not in B and k not in L]
        for k in ko:
            if k not in B and k in L and O[k] != L[k]: raise MergeConflict(f'{path}[{k[1]}]: added differently on both sides')
        for k in added:
            i = ko.index(k); keys = [x for x, _ in res]
            succ = next((s for s in ko[i + 1:] if s in keys and s not in added), None)
            if succ is not None: pos = keys.index(succ)
            else:
                pred = next((p for p in reversed(ko[:i]) if p in keys), None)
                pos = keys.index(pred) + 1 if pred is not None else len(res)
            res.insert(pos, (k, O[k])); notes.append(f'+{path}[{k[1]}]')
        return [v for _, v in res]
    raise MergeConflict(f'{path}: changed on both sides')

def _fmt_like(obj, live_text):
    for ind, ea in ((1, False), (2, False), (1, True), (2, True)):
        if json.dumps(json.loads(live_text), indent=ind, ensure_ascii=ea) + '\n' == live_text:
            return (json.dumps(obj, indent=ind, ensure_ascii=ea) + '\n').encode('utf-8')
    return (json.dumps(obj, indent=1, ensure_ascii=False) + '\n').encode('utf-8')

def json_merge(base, ours, live, rel, integrating=True):
    """-> (bytes, note) or (None, why). integrating: a branch that changes the root's film duration (a time insert) is
    never auto-merged onto a moved root (its shift would miss live's new keys): sync and re-run the shift instead."""
    try: b, o, l = (json.loads(x.decode('utf-8')) for x in (base, ours, live))
    except Exception as e: return None, f'not JSON ({e})'
    if integrating and rel == ROOT_FILE and isinstance(o, dict) and o.get('duration') != b.get('duration'):
        return None, 'branch changes the film duration (time insert): sync onto live and re-run the shift, then integrate'
    notes = []
    try: m = j3(b, o, l, '', notes)
    except MergeConflict as e: return None, str(e)
    return _fmt_like(m, live.decode('utf-8')), f'structural merge ({len(notes)} changes: ' + ', '.join(notes[:8]) + (' ...' if len(notes) > 8 else '') + ')'

PLAYBOOKS = POLISH / 'plans/playbooks'
LEGACY_CATS = {'PIPELINE', 'RES', 'CHK', 'PUSH', 'AUDIT', 'BUILD', 'ART', 'HQ'}   # no playbook yet (P090); TOOL has plans/playbooks/TOOL.md since CND-5 (P111)
ENFORCE_FROM = dt.datetime(2026, 12, 11, 3, 45, 0, tzinfo=dt.timezone(dt.timedelta(hours=-5)))   # P090 merge (EST)
EFFECTIVE_RE = re.compile(r'^(effective|no effect|faked|pending|n/a)\b', re.I)

def _jobrow(lines, jid):
    for l in lines:
        if l.startswith(f'| {jid} '): return _cells(l)
    return None

def job_start(a):
    res = {}
    cats = ({p.stem for p in PLAYBOOKS.glob('*.md')} - {'COMMON', 'ATOMIC_MEDIANS'}) | LEGACY_CATS
    if a.cat not in cats and not getattr(a, 'new_cat', False):
        sys.exit(f'category {a.cat!r} has no playbook in plans/playbooks/ (known: {", ".join(sorted(cats))}); '
                 'use the playbook name, or --new-cat if this job writes that playbook')
    if a.family == 'REVIEW':      # Hadi/DISPATCH section 4: the reviewer is never the agent that did the work
        if not getattr(a, 'of', None): sys.exit('REVIEW jobs need --of J00NN (the job being reviewed)')
        rv = _jobrow(JOBS.read_text().splitlines(), a.of) if JOBS.exists() else None
        if rv is None: sys.exit(f'{a.of} not in ledger')
        if len(rv) > 4 and rv[4].split() and rv[4].split()[0] == a.agent.split()[0]:
            sys.exit(f'{a.agent} did {a.of} and cannot review it: ask Ravi for a separate reviewer')
        a.title = f'{a.title} (reviews {a.of})'
    def f(lines):
        ids = [int(m.group(1)) for l in lines for m in [re.match(r'\| J(\d+) ', l)] if m]
        jid = 'J%04d' % (max(ids, default=0) + 1); res['id'] = jid
        lines.append(_row([jid, a.family, a.cat, a.stretch, a.agent, a.title + (f' (branch {a.branch})' if a.branch else ''),
                           now().strftime('%Y-%m-%d %H:%M:%S'), '', '', 'running', '—', '—', '—', '', ASSIGNEE]))
        return lines
    _ledger(f)
    if a.lock:
        try: lock(a.lock.split(','), res['id'])
        except SystemExit as e:
            job_update(res['id'], 'queued', note=str(e)); e.commit_msg = _msg(res['id'], 'queued', str(e)); raise
    return res['id']

def job_update(jid, status, commit=None, deliverable=None, note=None, end=False, effective=None, lesson=None):
    done = {}
    grace = False   # rows started before P090 went live keep their old end flow: warn, never refuse (P090-R)
    if end and JOBS.exists():
        r0 = _jobrow(JOBS.read_text().splitlines(), jid)
        try: grace = r0 is not None and dt.datetime.strptime(r0[6], '%Y-%m-%d %H:%M:%S').replace(tzinfo=NY) < ENFORCE_FROM
        except Exception: grace = True
    if end and grace and (not effective or not EFFECTIVE_RE.match(effective) or not lesson):
        print(f'WARNING: {jid} started before P090 rules ({ENFORCE_FROM:%H:%M} EST): closing it, but give --effective and '
              '--lesson next time; `job audit` will list it', file=sys.stderr)
    elif end and status not in ('blocked', 'queued', 'superseded', 'paused', 'ready'):
        if not effective or not EFFECTIVE_RE.match(effective):
            sys.exit('job end needs --effective "effective: <metric before→after>" | "no effect: ..." | "faked: ..." | '
                     '"pending: <metric> BEFORE <n>, VERIFY measures AFTER" | "n/a: <why>" (P090: every row)')
        if not lesson:
            sys.exit('job end needs --lesson "<playbook>: <old → new, edited in place>" or "none: <why>" (P090 lesson step)')
    def f(lines):
        for i, l in enumerate(lines):
            if l.startswith(f'| {jid} '):
                c = _cells(l)
                if end:
                    st = dt.datetime.strptime(c[6], '%Y-%m-%d %H:%M:%S').replace(tzinfo=NY); en = now()
                    s = int((en - st).total_seconds()); c[7] = en.strftime('%Y-%m-%d %H:%M:%S'); c[8] = f'{s // 60}:{s % 60:02d}'
                    done.update(start=st, end=en, took=c[8], cells=c)
                if len(c) == 13: c.insert(10, '—')        # rows written before the effective column
                while len(c) < 14: c.append('')            # hand-written short rows (P090 audit)
                c[9] = status
                if effective: c[10] = effective
                if commit: c[11] = commit_link(commit)
                if deliverable: c[12] = deliverable
                if note: c[13] = note
                lines[i] = _row(c); done.setdefault('cells', c); return lines
        sys.exit(f'{jid} not in ledger')
    _ledger(f)
    if end and lesson: log_lesson(jid, done['cells'], lesson)
    if end:   # the TIMINGS row comes from the same clock readings
        if status != 'paused': unlock(jid)      # a paused job keeps its fragments for whoever resumes it
        c = done['cells']
        with open(TIMINGS, 'a') as fh:
            fh.write(f"| {done['start']:%m-%d %H:%M:%S}–{done['end']:%H:%M:%S} | {c[2]} | {jid} {c[1]} {c[3]}: {c[5]} ({status}) | "
                     f"{done['took']} | {c[4]} | {c[11]} {c[12]} |\n")

def job_resume(old, agent, title=None, of=None, add_lock=None):
    r = _jobrow(JOBS.read_text().splitlines(), old)
    if r is None: sys.exit(f'{old} not in ledger')
    if r[9] not in ('paused', 'ready', 'stopped', 'queued'): sys.exit(f'{old} is {r[9]}: only paused/ready jobs are resumed')
    class A: pass
    a = A(); a.family, a.cat, a.stretch, a.agent = r[1], r[2], r[3], agent
    base = re.sub(r'^resumes J\d+: ', '', r[5])
    a.of = None
    if a.family == 'REVIEW':      # P134: a REVIEW resume keeps the job it reviews (J0181 could not be resumed: "need --of")
        m = re.findall(r'\(reviews (J\d+)\)', base)
        a.of = of or (m[-1] if m else None)
        if not a.of: sys.exit(f'{old} is a REVIEW row without "(reviews J....)" in its title: pass --of J00NN')
        base = re.sub(r'\s*\(reviews J\d+\)', '', base)   # job_start appends it again
    a.title = title or f'resumes {old}: ' + base; a.branch = None; a.lock = None; a.new_cat = True
    new = job_start(a)
    for d in LOCKS.glob('*') if LOCKS.exists() else []:
        o = d / 'owner'
        if o.exists() and o.read_text().split()[0] == old: o.write_text(f'{new} {now():%Y-%m-%d %H:%M:%S} (from {old})\n')
    job_update(old, f'resumed→{new}')
    if add_lock: lock([n for n in add_lock.split(',') if not ((LOCKS / n / 'owner').exists()
                       and (LOCKS / n / 'owner').read_text().split()[0] == new)], new)
    return new

def _msg(jid, verb, extra=''):
    r = _jobrow(JOBS.read_text().splitlines(), jid) if JOBS.exists() else None
    r = r or []
    title = r[5] if len(r) > 5 else ''
    m = re.search(r'\bP\d{3}[\w-]*', title)
    return f"{jid} {verb} {m.group(0) if m else '—'} {r[3] if len(r) > 3 else '—'}: {extra or title}"[:240]

LESSONS = POLISH / 'plans/LESSONS.md'
def log_lesson(jid, c, lesson):
    """One line per finished job; counts jobs per category since that category's last CONDENSE line."""
    cat = c[2]
    if not LESSONS.exists():
        LESSONS.write_text('# Lesson ledger (sz_job.py job end --lesson; CONDENSE every 5 jobs per category, P090)\n\n'
                           '| when (EST) | job | category | lesson (playbook edit in place, or none: why) |\n|---|---|---|---|\n')
    with open(LESSONS, 'a') as fh: fh.write(_row([now().strftime('%Y-%m-%d %H:%M:%S'), jid, cat, lesson]))
    rows = [_cells(l) for l in LESSONS.read_text().splitlines() if l.startswith('| 20')]
    n = 0
    for r in reversed(rows):
        if r[2] != cat: continue
        if r[3].startswith('CONDENSED'): break
        n += 1
    if n >= 5 and cat != 'CONDENSED':
        print(f'CONDENSE DUE: {cat} has {n} jobs since its last condense: queue a CONDENSED job for {cat} '
              f'(then: sz_job.py lesson-condensed {cat} CND-<n>)', file=sys.stderr)

def lesson_condensed(cat, cnd):
    with open(LESSONS, 'a') as fh: fh.write(_row([now().strftime('%Y-%m-%d %H:%M:%S'), cnd, cat, f'CONDENSED by {cnd}']))

def job_audit():
    """Ledger health: duplicate ids, short rows, finished rows without effectiveness, self-reviews, stale running."""
    lines = JOBS.read_text().splitlines(); rows = [_cells(l) for l in lines if re.match(r'\| J\d+ ', l)]
    ids = [r[0] for r in rows]; agent = {r[0]: r[4].split()[0] if len(r) > 4 and r[4] else '' for r in rows}
    dup = sorted({i for i in ids if ids.count(i) > 1}); short = [r[0] for r in rows if len(r) < 14]
    noeff = [r[0] for r in rows if len(r) >= 14 and r[9].split()[:1] and r[9].split()[0] in ('done', 'pass', 'fail', 'merged')
             and not EFFECTIVE_RE.match(r[10] or '')]
    selfrev = []
    for r in rows:
        m = re.search(r'reviews (J\d+)', r[5]) if len(r) > 5 else None
        if m and agent.get(m.group(1)) and agent[m.group(1)] == agent[r[0]]: selfrev.append(f'{r[0]}→{m.group(1)}')
    stale = []
    for r in rows:
        if len(r) > 9 and r[9] == 'running':
            try:
                st = dt.datetime.strptime(r[6], '%Y-%m-%d %H:%M:%S').replace(tzinfo=NY)
                if (now() - st).total_seconds() > 7200: stale.append(r[0])
            except Exception: stale.append(r[0] + '(no start)')
    print(f'rows {len(rows)} | duplicate ids {len(dup)} {dup} | short rows {len(short)} {short}\n'
          f'finished without effectiveness {len(noeff)} {noeff}\nself-reviews {len(selfrev)} {selfrev}\n'
          f'running > 2 h (close or re-queue) {len(stale)} {stale}')

# ------------------------------------------------------------------ worktrees
def state_path(d): return pathlib.Path(d) / '.sz_worktree.json'
def load_state(d): return json.loads(state_path(d).read_text())
def local_files(d):
    d = pathlib.Path(d); out = {}
    for top in TREE_DIRS:
        for p in (d / top).rglob('*'):
            if p.is_file():
                rel = p.relative_to(d).as_posix()
                if not SKIP_LOCAL.search(rel): out[rel] = p
    return out

def materialize(d, files, old=None):
    d = pathlib.Path(d); got = 0
    for rel, sha in files.items():
        if not rel.startswith(TREE_DIRS) or (old and old.get(rel) == sha and (d / rel).exists()): continue
        dst = d / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        src = MIRROR / rel
        if src.is_file() and src.stat().st_size < 64 << 20 and bsha(src.read_bytes()) == sha:
            if dst.exists(): dst.unlink()
            try: os.link(src, dst) if rel.startswith('system/scenes/assets/') else shutil.copyfile(src, dst)
            except OSError: shutil.copyfile(src, dst)
        else:
            b = api('GET', f'/git/blobs/{sha}'); dst.write_bytes(base64.b64decode(b['content'])); got += 1
    if old:   # files deleted on the branch
        for rel in set(old) - set(files):
            if (d / rel).exists(): (d / rel).unlink()
    return got

def worktree(branch, d):
    d = pathlib.Path(d); d.mkdir(parents=True, exist_ok=True)
    c = head(branch); files = tree_of(c); n = materialize(d, files)
    state_path(d).write_text(json.dumps({'branch': branch, 'base': c, 'files': files}))
    print(json.dumps({'worktree': str(d), 'branch': branch, 'base': c[:7], 'downloaded': n, 'files': len(files)}))

def changes(d):
    s = load_state(d); loc = local_files(d); ch = {}
    for rel, p in loc.items():
        if NEVER.search(rel): continue
        data = p.read_bytes()
        if s['files'].get(rel) != bsha(data): ch[rel] = p
    gone = [r for r in s['files'] if r.startswith(TREE_DIRS) and r not in loc and not SKIP_LOCAL.search(r)]
    return ch, gone

def status(d):
    ch, gone = changes(d); s = load_state(d)
    print(json.dumps({'branch': s['branch'], 'base': s['base'][:7], 'changed': sorted(ch), 'deleted': sorted(gone)}, indent=1))

def make_commit(branch, parent, items, deletes, msg):
    base_tree = api('GET', f'/git/commits/{parent}')['tree']['sha']; tree = []
    for rel, data in items:
        assert not NEVER.search(rel), 'HQ.json is never committed'
        b = api('POST', '/git/blobs', {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
        tree.append({'path': PREFIX + rel, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
    for rel in deletes: tree.append({'path': PREFIX + rel, 'mode': '100644', 'type': 'blob', 'sha': None})
    t = api('POST', '/git/trees', {'base_tree': base_tree, 'tree': tree})
    nc = api('POST', '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [parent]})
    api('PATCH', f'/git/refs/heads/{branch}', {'sha': nc['sha'], 'force': False})
    return nc['sha']

def commit(d, msg, job=None):
    s = load_state(d); ch, gone = changes(d)
    if not ch and not gone: sys.exit('nothing changed')
    h = head(s['branch'])
    if h != s['base']: sys.exit(f"branch {s['branch']} moved ({s['base'][:7]} -> {h[:7]}): run sync first")
    sha = make_commit(s['branch'], h, [(r, p.read_bytes()) for r, p in sorted(ch.items())], gone, (f'{job} ' if job else '') + msg)
    files = dict(s['files']); files.update({r: bsha(p.read_bytes()) for r, p in ch.items()})
    for r in gone: files.pop(r, None)
    state_path(d).write_text(json.dumps({'branch': s['branch'], 'base': sha, 'files': files}))
    print(json.dumps({'commit': sha, 'branch': s['branch'], 'files': sorted(ch), 'deleted': gone}))
    return sha

def contains(branch, other):
    """True when `branch` already has every commit of `other` (a merge would be a no-op)."""
    return api('GET', f'/compare/{branch}...{other}?per_page=1').get('ahead_by', 1) == 0

def gh_merge(base, head_, msg):
    """POST /merges -> 201 merged | 204 nothing to merge | 409 conflict. The provider raises 'response was not valid JSON'
    on the empty 204 body (J0198: sync crashed once a branch already contained live), so a no-op is detected first by
    compare, and an exception is re-checked by compare before it counts as a failure."""
    if contains(base, head_): return 204
    try: st, r = gh.call('POST', REPO + '/merges', {'base': base, 'head': head_, 'commit_message': msg})
    except Exception as e:
        if contains(base, head_): return 204
        sys.exit(f'merge {head_} into {base}: provider error {e!r}')
    if st == 403 and 'rate limit' in json.dumps(r).lower() or st == 429: sys.exit(f'GitHub rate limit ({st}): hard stop, report it; do not retry')
    if st not in (201, 204, 409): sys.exit(f'merge failed {st}: {json.dumps(r)[:300]}')
    return st

CONFLICT = re.compile(r'^<<<<<<< [^\n]*\n(.*?)^\|\|\|\|\|\|\| [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n', re.S | re.M)
def merge3(ours, base, theirs, rel):
    """Line 3-way merge (git merge-file --diff3). Clean -> text. A conflict hunk where BOTH sides only inserted lines
    (base part empty) keeps theirs (live) then ours (branch): e.g. two stretches each adding an include line at the same
    place. Anything else -> None. A .json result must parse."""
    import subprocess, tempfile
    try: o, b, t = (x.decode('utf-8') for x in (ours, base, theirs))
    except UnicodeDecodeError: return None, 'binary'
    with tempfile.TemporaryDirectory() as td:
        fs = []
        for n, x in (('ours', o), ('base', b), ('theirs', t)):
            f = pathlib.Path(td) / n; f.write_text(x); fs.append(str(f))
        r = subprocess.run(['git', 'merge-file', '-p', '--diff3', '-L', 'branch', '-L', 'base', '-L', 'live'] + fs,
                           capture_output=True, text=True)
    out, notes = r.stdout, []
    if r.returncode < 0 or r.returncode > 127: return None, 'merge-file error'
    if r.returncode:
        def fix(m):
            if m.group(2).strip(): raise ValueError('both sides changed the same lines')
            notes.append(f'insert-insert hunk kept live then branch ({len(m.group(3).splitlines())}+{len(m.group(1).splitlines())} lines)')
            return m.group(3) + m.group(1)
        try: out = CONFLICT.sub(fix, out)
        except ValueError as e: return None, str(e)
        if '<<<<<<< ' in out or '>>>>>>> ' in out: return None, 'unparsed conflict markers'
    if rel.endswith('.json'):
        try: json.loads(out)
        except Exception as e: return None, f'merged JSON does not parse ({e})'
    return out.encode('utf-8'), '; '.join(notes)

def local_merge(branch):
    """GitHub refused the merge (409). Build the merge commit here: tree = integration tree + every file only the branch
    changed + a 3-way merge of files both changed (merge3). Parents: branch head, integration head; fast-forward ref
    update, never force. Any unresolvable file -> exit listing them, nothing written. (Generalises J0131/J0198
    syncmerge/mergestretch; stretch-specific steps such as dropping slates stay in that stretch's own job.)"""
    live, bh = head(INTEGRATION), head(branch)
    mb = api('GET', f'/compare/{live}...{bh}')['merge_base_commit']['sha']
    lt, bt, mt = tree_of(live), tree_of(bh), tree_of(mb)
    ent, bad, notes = [], [], {}
    def blob(sha): return base64.b64decode(api('GET', f'/git/blobs/{sha}')['content'])
    for rel in sorted(set(bt) | set(mt) | set(lt)):
        b, l, m = bt.get(rel), lt.get(rel), mt.get(rel)
        if b == m or l == b: continue                       # branch didn't touch it, or both made the same change
        if l == m: ent.append((rel, b)); continue           # only the branch changed it (b None = deleted)
        if NEVER.search(rel): continue
        if b is None or l is None or m is None: bad.append(f'{rel} (added/deleted on one side, changed on the other)'); continue
        data, why = merge3(blob(b), blob(m), blob(l), rel)
        if data is None and rel in AUTO_MERGE:   # P130: root/slates line merge failed -> structural JSON merge
            data, why2 = json_merge(blob(m), blob(b), blob(l), rel, integrating=False)
            why = why2 if data is not None else f'{why}; {why2}'
        if data is None: bad.append(f'{rel} ({why})'); continue
        nb = api('POST', '/git/blobs', {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})['sha']
        ent.append((rel, nb)); notes[rel] = why or 'clean line merge'
    if bad: sys.exit('merge conflict the tool cannot settle (nothing written): ' + '; '.join(bad)
                     + ' -- resolve by hand in the worktree (pattern: plans/jobs/J0198-v080/mergestretch.py), or ask Ravi')
    base_tree = api('GET', f'/git/commits/{live}')['tree']['sha']
    tree = [{'path': PREFIX + r, 'mode': '100644', 'type': 'blob', 'sha': x} for r, x in ent]
    t = api('POST', '/git/trees', {'base_tree': base_tree, 'tree': tree}) if tree else {'sha': base_tree}
    nc = api('POST', '/git/commits', {'message': f'sync {INTEGRATION} {live[:7]} into {branch} (local 3-way merge: '
                                      + ', '.join(f'{r}: {w}' for r, w in notes.items())[:900] + ')', 'tree': t['sha'], 'parents': [bh, live]})
    api('PATCH', f'/git/refs/heads/{branch}', {'sha': nc['sha'], 'force': False})
    print(json.dumps({'local_merge': nc['sha'][:7], 'merged_files': notes}), file=sys.stderr)
    return nc['sha']

def sync(d):
    s = load_state(d); ch, gone = changes(d)
    if ch or gone: sys.exit('commit or discard local changes first: ' + ', '.join(sorted(ch) + gone))
    st = gh_merge(s['branch'], INTEGRATION, f'sync {INTEGRATION} into {s["branch"]}')
    if st == 409: local_merge(s['branch'])
    c = head(s['branch']); files = tree_of(c); n = materialize(d, files, s['files'])
    state_path(d).write_text(json.dumps({'branch': s['branch'], 'base': c, 'files': files}))
    print(json.dumps({'synced': c[:7], 'merge': {201: 'merged', 204: 'already contained', 409: 'local 3-way'}[st], 'downloaded': n}))

def branch(name, frm=INTEGRATION):
    st, r = gh.call('GET', REPO + f'/git/ref/heads/{name}')
    if st == 200: print(json.dumps({'exists': name, 'sha': r['object']['sha'][:7]})); return
    if not name.startswith('muse/sz-'): sys.exit('job branches are named muse/sz-<stretch|plans|...>')
    api('POST', '/git/refs', {'ref': f'refs/heads/{name}', 'sha': head(frm)})
    print(json.dumps({'created': name, 'from': frm}))

CARD_TAGS = ('LIVE CHANGE', 'STORY', 'TOOL')
def load_card(path):
    c = json.loads(pathlib.Path(path).read_text())
    if not isinstance(c.get('title'), str) or not 1 <= len(c['title'].split()) <= 8: sys.exit('card: title must be 1-8 plain words')
    if not isinstance(c.get('bullets'), list) or not 1 <= len(c['bullets']) <= 3 or not all(isinstance(b, str) and b for b in c['bullets']):
        sys.exit('card: 1-3 bullet lines (what Hadi will see or hear)')
    if c.get('tag') not in CARD_TAGS: sys.exit('card: tag must be one of ' + ', '.join(CARD_TAGS))
    if not c.get('beats'): sys.exit('card: beats missing (e.g. "B021-B025")')
    return {'title': c['title'], 'bullets': c['bullets'], 'beats': c['beats'], 'timecode': c.get('timecode') or '\u2014', 'tag': c['tag']}

def changelog_with(card, ih, br, hb):
    """CHANGELOG.json at the integration head with the new card on top (version = the commit about to be made)."""
    ahead = api('GET', f'/compare/fe7269d...{ih}?per_page=1')['ahead_by']        # v1 = fe7269d (2026-12-10)
    st, cur = gh.call('GET', REPO + f'/contents/{PREFIX}CHANGELOG.json?ref={ih}')
    log = json.loads(base64.b64decode(cur['content'])) if st == 200 else {'schema': 'muse-changelog/1', 'show': 5, 'entries': []}
    e = {'version': f'v{ahead + 2}', 'date': now().isoformat(timespec='seconds')}; e.update(card)
    e['commit'] = hb[:7]; e['branch'] = br                                   # the reviewed job-branch commit
    log['entries'] = [e] + list(log.get('entries', []))
    return (json.dumps(log, ensure_ascii=False, indent=2) + '\n').encode()

def forward_merge(br, live_sha):
    """After a squash integrate, the integration commit already holds everything the branch had: a 409 on the forward
    merge (e.g. root merged structurally) is settled by a merge commit whose tree is live's tree (parents: branch, live)."""
    st = gh_merge(br, INTEGRATION, f'forward {br} to {INTEGRATION} {live_sha[:7]}')
    if st != 409: return st
    bh = head(br); tree = api('GET', f'/git/commits/{live_sha}')['tree']['sha']
    nc = api('POST', '/git/commits', {'message': f'forward {br} to {INTEGRATION} {live_sha[:7]} (integrated: tree = live)',
                                      'tree': tree, 'parents': [bh, live_sha]})
    api('PATCH', f'/git/refs/heads/{br}', {'sha': nc['sha'], 'force': False})
    return 'tree=live'

def integrate(br, review, msg, card=None, no_card=None, job=None):
    if not card and not no_card: sys.exit('every merge adds a change-log card: --card card.json (or --no-card "<why>")')
    card = load_card(card) if card else None
    rows = [_cells(l) for l in JOBS.read_text().splitlines() if l.startswith(f'| {review} ')]
    hb = head(br)
    if not rows or rows[0][1] != 'REVIEW' or rows[0][9] != 'pass' or hb[:7] not in rows[0][11] + ' ' + rows[0][13]:
        sys.exit(f'{review} must be a REVIEW job with status pass naming commit {hb[:7]} (commit or note column)')
    cmp0 = api('GET', f'/compare/{INTEGRATION}...{br}')
    if len(cmp0.get('files', [])) >= 300: sys.exit('more than 300 files changed: integrate in parts')
    if card and any(f['filename'] == PREFIX + 'CHANGELOG.json' for f in cmp0.get('files', [])):
        sys.exit('the stretch branch must not edit CHANGELOG.json; pass --card')
    touched = {f['filename'][len(PREFIX):] for f in cmp0.get('files', []) if f['filename'].startswith(PREFIX)}
    need_root = bool(touched & set(AUTO_MERGE))
    owner, took = None, False
    if need_root:   # P130: root is held only for this merge step
        li = lock_info('root')
        if li and li['holder'] not in (job, f'INTEGRATE-{review}'):
            rep = (lock_report('root') or [{}])[0]
            sys.exit(f'root is held by {li["holder"]} for {_mmss(li["age"])} {" ".join(rep.get("flags", []))}'.rstrip()
                     + ': integrate after it releases (pause your job if the wait is over 2 min; a STALE hold goes to Ravi)')
        if not li:
            owner = f'INTEGRATE-{review}'
            _txn(lambda: (lock(['root'], owner), f'{owner} lock root: integrate {br} (P130)')[1]); took = True
    try:
        for attempt in range(3):
            ih = head(INTEGRATION)
            cmp = api('GET', f'/compare/{ih}...{br}')
            mb = cmp['merge_base_commit']['sha']; files = [f for f in cmp.get('files', []) if f['filename'].startswith(PREFIX)]
            moved = {f['filename'] for f in api('GET', f'/compare/{mb}...{ih}').get('files', [])}
            clash = sorted(f['filename'] for f in files if f['filename'] in moved or f.get('previous_filename') in moved)
            merged, notes, bad = {}, [], []
            if clash:
                tb, tm, tl = tree_of(hb), tree_of(mb), tree_of(ih)
                def blob(sha): return base64.b64decode(api('GET', f'/git/blobs/{sha}')['content'])
                for fn in clash:
                    rel = fn[len(PREFIX):]
                    if rel not in AUTO_MERGE or not (tb.get(rel) and tm.get(rel) and tl.get(rel)): bad.append(fn); continue
                    data, why = json_merge(blob(tm[rel]), blob(tb[rel]), blob(tl[rel]), rel)
                    if data is None: bad.append(f'{fn} ({why})'); continue
                    merged[rel] = data; notes.append(f'{rel}: {why}')
            if bad: sys.exit('integration branch changed the same files since the fork (sync the stretch first): ' + ', '.join(bad))
            tbr = tree_of(hb); items, deletes = [], []
            for f in files:
                rel = f['filename'][len(PREFIX):]
                if NEVER.search(rel): continue
                if f['status'] == 'removed': deletes.append(rel)
                else:
                    # a rename must also delete the old path (J0090: 6 renamed fragments stayed behind as orphans)
                    if f['status'] == 'renamed' and f.get('previous_filename', '').startswith(PREFIX): deletes.append(f['previous_filename'][len(PREFIX):])
                    items.append((rel, merged.get(rel) or base64.b64decode(api('GET', f'/git/blobs/{tbr[rel]}')['content'])))
            if card: items.append(('CHANGELOG.json', changelog_with(card, ih, br, hb)))
            body = (msg + f'\n\nIntegrates {br} @ {hb[:7]} (review {review} PASS).' + (f'\nNo change-log card: {no_card}' if no_card else '')
                    + ('\nAuto-merged with live (P130): ' + '; '.join(notes) if notes else ''))
            base_tree = api('GET', f'/git/commits/{ih}')['tree']['sha']; tree = []
            for rel, data in items:
                bl = api('POST', '/git/blobs', {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
                tree.append({'path': PREFIX + rel, 'mode': '100644', 'type': 'blob', 'sha': bl['sha']})
            for rel in deletes: tree.append({'path': PREFIX + rel, 'mode': '100644', 'type': 'blob', 'sha': None})
            t = api('POST', '/git/trees', {'base_tree': base_tree, 'tree': tree})
            nc = api('POST', '/git/commits', {'message': body, 'tree': t['sha'], 'parents': [ih]})
            st, r = gh.call('PATCH', REPO + f'/git/refs/heads/{INTEGRATION}', {'sha': nc['sha'], 'force': False})
            if st == 200: sha = nc['sha']; break
            if st != 422: sys.exit(f'GitHub PATCH integration ref -> {st}: {json.dumps(r)[:300]}')
            print(f'live moved during integrate (attempt {attempt + 1}): re-reading live and merging again', file=sys.stderr)
        else: sys.exit('live kept moving during 3 integrate attempts: try again in a minute')
    finally:
        if took: _txn(lambda: (unlock_names(owner, ['root']), f'{owner} unlock root: integrate {br} done (P130)')[1])
    fm = forward_merge(br, sha)
    print(json.dumps({'integrated': sha, 'files': len(items), 'deleted': len(deletes), 'forward_merge': fm,
                      'auto_merged': list(merged), 'root_lock': 'taken+released' if took else ('held by ' + job if job and need_root else 'not needed')}))

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    j = sp.add_parser('job'); js = j.add_subparsers(dest='jc', required=True)
    s1 = js.add_parser('start'); s1.add_argument('--family', required=True, choices=['FIX', 'EXECUTE', 'REVIEW', 'PLAN', 'OBSERVE'])
    s1.add_argument('--cat', required=True); s1.add_argument('--stretch', default='—'); s1.add_argument('--agent', required=True)
    s1.add_argument('--title', required=True); s1.add_argument('--branch')
    s1.add_argument('--lock', help='comma list of files this job owns, e.g. b021-025,root (one owner at a time)')
    s1.add_argument('--of', help='REVIEW only: the job id being reviewed (reviewer must be a different agent)')
    s1.add_argument('--new-cat', action='store_true', help='category whose playbook this job creates')
    s1.add_argument('--force-reason', help='P130: why this job must hold root outside integrate (logged)')
    js.add_parser('audit')
    pz = js.add_parser('pause'); pz.add_argument('id'); pz.add_argument('--resume', required=True, help='the exact next step')
    rd = js.add_parser('ready'); rd.add_argument('id'); rd.add_argument('--note')
    rs = js.add_parser('resume'); rs.add_argument('id'); rs.add_argument('--agent', required=True); rs.add_argument('--title')
    rs.add_argument('--of', help='REVIEW resume: the job being reviewed (default: read from the old title)')
    rs.add_argument('--lock', help='comma list of locks to add to the resumed job')
    rs.add_argument('--force-reason', help='P130: why root is needed outside integrate (logged)')
    for nm in ('lock', 'unlock'):
        lk = js.add_parser(nm); lk.add_argument('id'); lk.add_argument('--lock', required=True, help='comma list, e.g. b021-025')
        lk.add_argument('--force-reason', help='P130: why root is needed outside integrate (logged)')
    lo = sp.add_parser('locks', help='P130: every lock with holder, age, holder status, last commit, OVER 2 MIN / STALE flags')
    lo.add_argument('name', nargs='?'); lo.add_argument('--json', action='store_true')
    jb = sp.add_parser('jobs'); jbs = jb.add_subparsers(dest='jbc', required=True)
    jbs.add_parser('status'); jbs.add_parser('pull')
    jp = jbs.add_parser('push'); jp.add_argument('-m', required=True); jp.add_argument('paths', nargs='*')
    ja = jbs.add_parser('adopt'); ja.add_argument('head')
    lc = sp.add_parser('lesson-condensed'); lc.add_argument('cat'); lc.add_argument('cnd')
    for nm in ('end', 'set'):
        s2 = js.add_parser(nm); s2.add_argument('id'); s2.add_argument('--status', required=True)
        s2.add_argument('--commit'); s2.add_argument('--deliverable'); s2.add_argument('--note')
        s2.add_argument('--effective', help='effective | no effect | faked (+ before→after number), set by CONDENSE / the audit')
        s2.add_argument('--lesson', help='job end: "<playbook>: old → new (edited in place)" or "none: <why>"')
    b = sp.add_parser('branch'); b.add_argument('name'); b.add_argument('--from', dest='frm', default=INTEGRATION)
    w = sp.add_parser('worktree'); w.add_argument('branch'); w.add_argument('dir')
    for nm in ('status', 'sync'): x = sp.add_parser(nm); x.add_argument('dir')
    c = sp.add_parser('commit'); c.add_argument('dir'); c.add_argument('-m', required=True); c.add_argument('--job')
    i = sp.add_parser('integrate'); i.add_argument('branch'); i.add_argument('--review', required=True); i.add_argument('-m', required=True)
    i.add_argument('--card', help='change-log card JSON for the live player loading page (required unless --no-card)')
    i.add_argument('--no-card', help='reason this merge has nothing to see or hear')
    i.add_argument('--job', help='P130: your job id if it already holds root (legacy hold); otherwise integrate takes root itself')
    a = ap.parse_args()
    if a.cmd != 'locks': root_warning()
    LX = ('LOCKS_LOG.md',)
    run = (lambda edit: jobsync.txn(edit)) if JOBSYNC else (lambda edit: edit())
    if a.cmd == 'job':
        out = {}
        if a.jc == 'start':
            def edit():
                forced = root_guard(a.lock.split(',') if a.lock else [], a.force_reason, f'(new {a.agent})')
                out['id'] = jid = job_start(a)
                if forced: _mark_forced(jid, a.lock.split(','), a.force_reason)   # lock held: job_start writes the row as queued and tags the exit with
                                                 # commit_msg so that row is committed; any other refusal commits nothing (P111)
                return _msg(jid, 'review' if a.family == 'REVIEW' else 'start')
            run(edit) if not a.force_reason else jobsync_run_extra(run, edit, LX); print(out['id'])
        elif a.jc == 'audit': job_audit()
        elif a.jc == 'pause':
            run(lambda: (job_update(a.id, 'paused', note=f'resume: {a.resume}', end=True), _msg(a.id, 'pause', a.resume))[1])
        elif a.jc == 'ready':
            run(lambda: (job_update(a.id, 'ready', note=a.note), _msg(a.id, 'ready', a.note or ''))[1])
        elif a.jc == 'resume':
            def edit():
                forced = root_guard(a.lock.split(',') if a.lock else [], a.force_reason, f'(resume of {a.id})')
                out['id'] = n = job_resume(a.id, a.agent, a.title, a.of, a.lock)
                if forced: _mark_forced(n, a.lock.split(','), a.force_reason)
                return _msg(n, 'resume', f'resumes {a.id}' + (f' +lock {a.lock}' if a.lock else '') + forced)
            run(edit) if not a.force_reason else jobsync_run_extra(run, edit, LX); print(out['id'])
        elif a.jc in ('lock', 'unlock'):
            def edit():
                forced = root_guard(a.lock.split(','), a.force_reason, a.id) if a.jc == 'lock' else ''
                job_lock(a.id, a.lock.split(','), add=(a.jc == 'lock'))
                if forced: _mark_forced(a.id, a.lock.split(','), a.force_reason)
                return _msg(a.id, a.jc, a.lock + forced)
            run(edit) if not a.force_reason else jobsync_run_extra(run, edit, LX)
        else:
            def edit():
                job_update(a.id, a.status, a.commit, a.deliverable, a.note, end=(a.jc == 'end'), effective=a.effective, lesson=a.lesson)
                eff = (a.effective or '').split(':')[0].strip()
                return _msg(a.id, f'end {a.status}' + (f' eff={eff}' if eff else '') if a.jc == 'end' else f'set {a.status}',
                            (a.lesson or a.note or '') if a.jc == 'end' else (a.note or a.effective or ''))
            run(edit)
    elif a.cmd == 'locks':
        print(json.dumps(lock_report(a.name), indent=1)) if a.json else print_locks(a.name)
    elif a.cmd == 'jobs':
        if a.jbc == 'status': jobsync.status()
        elif a.jbc == 'pull':
            with jobsync._local_lock(): h, rf = jobsync.pull()
            print(json.dumps({'pulled': h[:7], 'files': len(rf)}))
        elif a.jbc == 'push': print(jobsync.push_docs(a.m, a.paths or None))
        elif a.jbc == 'adopt': jobsync.adopt(a.head)
    elif a.cmd == 'lesson-condensed': run(lambda: (lesson_condensed(a.cat, a.cnd), f'{a.cnd} condense {a.cat}: lessons condensed')[1])
    elif a.cmd == 'branch': branch(a.name, a.frm)
    elif a.cmd == 'worktree': worktree(a.branch, a.dir)
    elif a.cmd == 'status': status(a.dir)
    elif a.cmd == 'sync': sync(a.dir)
    elif a.cmd == 'commit':      # the film commit happens once; only the ledger update is a job-branch transaction
        sha = commit(a.dir, a.m, a.job)
        if a.job: run(lambda: (job_update(a.job, 'running', commit=sha), _msg(a.job, 'commit', f'{sha[:7]} {a.m}'))[1])
    elif a.cmd == 'integrate': integrate(a.branch, a.review, a.m, a.card, a.no_card, a.job)

if __name__ == '__main__':
    main()
