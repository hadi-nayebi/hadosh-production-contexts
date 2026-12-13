#!/usr/bin/env python3
"""stage_inbox.py — remote JSON landing route for teammates without the staging writer (STAGE-INBOX,
Ravi 2026-12-12 15:20 EST). Why: stage_writer.py and its spool live only on Ravi's VM, so Noema had
NO route to land JSON (n-488 "stage_writer spool path absent"); json_writes=0 was not a choice.

Teammate side (Noema, any lane): commit to muse/sz-jobs, under the row's own job id:
  plans/stage_inbox/<JOB-ID>/meta.json
      {"job": "<JOB-ID>", "row": 3206, "author": "noema",
       "target": "system/scenes/section-zero/b051-055.json",        # path inside section-zero/muse-polish/
       "base_blob": "<git blob sha of the sz-next copy you edited>",  # contents API 'sha' field
       "base_commit": "<sz-next commit sha you read it at>",          # optional, recorded only
       "msg": "execute/done: what changed"}
  plans/stage_inbox/<JOB-ID>/<basename of target>                     # the full edited file
  (several files: "targets": [{"target": ..., "base_blob": ...}, ...], one file per basename)

Ravi side (this script, run every pusher-supervisor tick, ~3 min; local checkout only, 0 GitHub
calls — the pusher's pull-down already brings remote-only inbox files into the local tree):
  validate -> stage_writer.py enqueue <JOB> --root <tmp> --base <rel>=<base_blob> --author <author>
  base_blob != current staging/queued copy -> stage_writer REFUSES (exit 5) -> rejected (cause) and a
  line in STAGE_CONFLICTS.jsonl; staging is never overwritten.
Records (the pusher cannot delete remote files, and pull-down would resurrect a moved entry, so the
entry stays and a RECORD marks it processed):
  plans/stage_inbox/_landed/<JOB-ID>.json     queued for staging (stage_writer lands it next batch)
  plans/stage_inbox/_rejected/<JOB-ID>.md     cause + how to fix; fix the entry in place and it is re-read
A record carries the entry hash; an edited entry (new hash) is processed again.

  stage_inbox.py --once [--dry-run] [--no-validate] [--inbox DIR]
  stage_inbox.py --status
"""
import os, sys, json, glob, hashlib, shutil, subprocess, tempfile, datetime, re

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(HERE)
INBOX = os.path.join(PLANS, 'stage_inbox')
SW = os.path.join(HERE, 'stage_writer.py')
STAGE_HID = os.environ.get('STAGE_HID') or os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/stage/')
# NOEMA-ROUTE-0030-1 (2026-12-13 00:45 EST): the old mirror work/alt-wt was frozen at 2026-12-11 21:15
# (b056-060 9,974 B vs 362,894 B on staging, no assets/) so every fragment built on CURRENT staging got
# false 'new' errors (PNGs that exist on sz-next, stale contiguity) and was rejected — LAYER-B055-2 19:11,
# LAYER-B059-1 22:59. Now: work/inbox-val, synced to the staging blob map by inbox_val_mirror.py before
# each validation, and a target whose mirror copy != base_blob is HELD (retry next tick), never rejected.
VAL_ROOT = os.path.expanduser('~/workspace/section-zero/polish/work/inbox-val')   # validator mirror (read-only use)
ROOT_JSON = 'system/scenes/section-zero-b001-035.final.json'
OK_TARGET = re.compile(r'^system/scenes/(section-zero/[a-z0-9-]+\.json|section-zero-b001-035\.final\.json)$')
try:
    import zoneinfo; NY = zoneinfo.ZoneInfo('America/New_York')
except Exception:
    NY = None


def now(): return datetime.datetime.now(NY).strftime('%Y-%m-%d %H:%M:%S %Z')
def gsha(d): return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()


def entry_hash(d):
    h = hashlib.sha1()
    for p in sorted(glob.glob(os.path.join(d, '*'))):
        if os.path.isfile(p): h.update(os.path.basename(p).encode() + b'\0' + open(p, 'rb').read() + b'\0')
    return h.hexdigest()[:12]


def record_hash(inbox, job):
    for p in (os.path.join(inbox, '_landed', job + '.json'), os.path.join(inbox, '_rejected', job + '.md')):
        if os.path.exists(p):
            m = re.search(r'entry_hash[":\s]+([0-9a-f]{12})', open(p).read())
            if m: return m.group(1), p
    return None, None


def targets_of(meta):
    if meta.get('targets'): return [(t.get('target'), t.get('base_blob')) for t in meta['targets']]
    return [(meta.get('target'), meta.get('base_blob'))]


def validate(d, meta):
    """Static checks. Returns (errors, targets[(rel, base, srcfile)])."""
    errs, out = [], []
    if not re.match(r'^[A-Z0-9][A-Z0-9-]*$', meta.get('job') or ''): errs.append(f"job id {meta.get('job')!r} not a clean row id")
    if meta.get('job') and meta['job'] != os.path.basename(d): errs.append(f"meta.job {meta['job']} != folder {os.path.basename(d)}")
    if not meta.get('author'): errs.append('author missing')
    for rel, base in targets_of(meta):
        rel = (rel or '').lstrip('/')
        if rel.startswith('section-zero/muse-polish/'): rel = rel[len('section-zero/muse-polish/'):]
        if not OK_TARGET.match(rel):
            errs.append(f'target {rel!r} is not a scene fragment under system/scenes/ (binary assets cannot ride the text pull-down; ask Ravi for an asset row)'); continue
        if not re.match(r'^[0-9a-f]{40}$', base or ''):
            errs.append(f'base_blob for {rel} missing/not a 40-hex git blob sha (use the contents API "sha" of the sz-next copy you edited)'); continue
        src = os.path.join(d, os.path.basename(rel))
        if not os.path.isfile(src): errs.append(f'file {os.path.basename(rel)} missing in the entry'); continue
        try: json.load(open(src))
        except Exception as ex: errs.append(f'{os.path.basename(rel)} is not valid JSON: {ex}'); continue
        if gsha(open(src, 'rb').read()) == base: errs.append(f'{os.path.basename(rel)} equals its base (no change)')
        out.append((rel, base, src))
    return errs, out


def sync_mirror(tg):
    """Bring the mirror to staging; return list of targets whose mirror copy still != base (lag)."""
    try:
        sys.path.insert(0, HERE); import inbox_val_mirror
        inbox_val_mirror.sync(maxcalls=20)
    except Exception as ex:
        print(json.dumps({'mirror_sync_error': str(ex)[:200]}), file=sys.stderr)
    lag = []
    for rel, base, _ in tg:
        p = os.path.join(VAL_ROOT, rel)
        if not os.path.isfile(p) or gsha(open(p, 'rb').read()) != base: lag.append(rel)
    return lag


def run_validator(tg):
    """Overlay the fragments on a scratch copy of the validator mirror; reject only if errors RISE
    vs the unmodified mirror (the mirror can lag staging, so absolute counts would be unfair)."""
    if not os.path.exists(os.path.join(VAL_ROOT, 'tools/validate_scene.py')): return None, 'validator mirror absent'
    def errs_of(root):
        try:
            r = subprocess.run([sys.executable, 'tools/validate_scene.py', ROOT_JSON, '--no-smooth'], cwd=root,
                               capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired: return None
        m = re.search(r'SUMMARY (\d+) errors', r.stdout)
        if not m: return None
        # TLDR-1607: keep the error lines; a count alone left Noema blind on 3206 (rejected twice, 0->6, no lines)
        lines = [l.strip() for l in r.stdout.splitlines() if 'ERROR' in l or l.strip().startswith('- ')]
        return int(m.group(1)), lines
    cache = os.path.join(STAGE_HID, 'inbox_validator_base.json')
    key = hashlib.sha1(b''.join(open(p, 'rb').read() for p in sorted(glob.glob(os.path.join(VAL_ROOT, 'system/scenes/**/*.json'), recursive=True)))).hexdigest()
    try: c = json.load(open(cache))
    except Exception: c = {}
    if c.get('key') != key or 'error_lines' not in c:
        got = errs_of(VAL_ROOT)
        c = {'key': key, 'errors': got[0] if got else None, 'error_lines': got[1] if got else []}
        json.dump(c, open(cache, 'w'))
    # TEAMWORK-INBOX-TMP-1615: /tmp is a 512M tmpfs and system/scenes is 279M; copying it there
    # died ENOSPC (16:16, /tmp 84% full) so Noema got a rejection count with no error lines.
    # Overlay temp must be disk-backed under STAGE_HID.
    os.makedirs(STAGE_HID, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE_HID) as t:
        for n in os.listdir(VAL_ROOT):
            if n != 'system': os.symlink(os.path.join(VAL_ROOT, n), os.path.join(t, n))
        os.mkdir(os.path.join(t, 'system'))
        for n in os.listdir(os.path.join(VAL_ROOT, 'system')):
            if n != 'scenes': os.symlink(os.path.join(VAL_ROOT, 'system', n), os.path.join(t, 'system', n))
        shutil.copytree(os.path.join(VAL_ROOT, 'system/scenes'), os.path.join(t, 'system/scenes'))
        for rel, _, src in tg:
            os.makedirs(os.path.dirname(os.path.join(t, rel)), exist_ok=True); shutil.copyfile(src, os.path.join(t, rel))
        got = errs_of(t)
    if got is None: return None, 'validator did not finish'
    after, after_lines = got
    base = c.get('errors')
    if base is not None and after > base:
        new = [l for l in after_lines if l not in set(c.get('error_lines') or [])]
        return False, f'validator errors {base} -> {after} with the fragment; new: ' + (' | '.join(new[:12]) or 'lines not captured, rerun validator')
    return True, f'validator errors {base} -> {after}'


def current_blobs():
    """rel -> newest blob: queued (not landed) copy first, else staging map in state.json. Local only."""
    out = {}
    try: out.update(json.load(open(os.path.join(STAGE_HID, 'state.json'))).get('rem', {}))
    except Exception: pass
    try:
        for l in open(os.path.join(STAGE_HID, 'STAGE_QUEUE.jsonl')):
            if l.strip():
                for f in json.loads(l).get('files', []): out[f['rel']] = f['sha']
    except FileNotFoundError: pass
    return out


def write_record(inbox, job, ok, h, lines, dry):
    sub = '_landed' if ok else '_rejected'
    p = os.path.join(inbox, sub, job + ('.json' if ok else '.md'))
    if dry: return p
    os.makedirs(os.path.dirname(p), exist_ok=True)
    other = os.path.join(inbox, '_rejected' if ok else '_landed', job + ('.md' if ok else '.json'))
    if ok:
        json.dump(dict(lines, entry_hash=h, at=now()), open(p, 'w'), indent=1)
    else:
        open(p, 'w').write(f'# {job} rejected {now()}\nentry_hash: {h}\n\n' + '\n'.join(f'- {x}' for x in lines)
                           + '\n\nFix: edit the entry in place (new hash) and it is re-read next tick, or rebuild on the current sz-next copy.\n')
    return p


def conflict_line(job, why, dry):
    if dry: return
    os.makedirs(STAGE_HID, exist_ok=True)
    with open(os.path.join(STAGE_HID, 'STAGE_CONFLICTS.jsonl'), 'a') as f:
        f.write(json.dumps({'at': now(), 'job_id': job, 'source': 'stage_inbox', 'why': why[:500]}) + '\n')


REPROCESS = set()   # --reprocess JOB: re-run an entry whose rejection was OUR fault (e.g. stale mirror)


def process(d, inbox, dry=False, do_val=True):
    job = os.path.basename(d)
    h = entry_hash(d)
    rh, rpath = record_hash(inbox, job)
    if rh == h and job not in REPROCESS:
        # TEAMWORK-INBOX-TMP-1615: a rejection written before error lines were captured
        # (validator count, no 'new:' lines) is not a usable answer; reprocess once so the
        # record is rewritten with the actual lines instead of leaving the author blind.
        if rpath and rpath.endswith('.md') and 'validator errors' in open(rpath).read() \
                and 'new:' not in open(rpath).read():
            pass
        else:
            return None                                       # already processed, unchanged
    try: meta = json.load(open(os.path.join(d, 'meta.json')))
    except Exception as ex:
        return job, False, write_record(inbox, job, False, h, [f'meta.json unreadable: {ex}'], dry)
    errs, tg = validate(d, meta)
    if not errs:
        cur = current_blobs()
        for rel, base, _ in tg:
            if cur.get(rel) and cur[rel] != base:
                errs.append(f'STALE BASE {rel}: built on {base} but current sz-next/queued copy is {cur[rel]} -> re-read sz-next, redo the edit on it, update base_blob')
        if errs: conflict_line(job, '; '.join(errs), dry)
    if errs: return job, False, write_record(inbox, job, False, h, errs, dry)
    vnote = 'validator skipped (--no-validate)'
    if do_val:
        lag = sync_mirror(tg)
        if lag:   # our mirror is behind the teammate's base: our fault, hold and retry, never reject
            print(json.dumps({'job': job, 'held': 'validator mirror behind base for ' + ', '.join(lag)}))
            return None
        ok, vnote = run_validator(tg)
        if ok is False: return job, False, write_record(inbox, job, False, h, [vnote], dry)
    author = meta['author']
    msg = f"{meta.get('msg') or 'execute/done: staging change'} [inbox, author {author}]"
    cmd = [sys.executable, SW, 'enqueue', job, '--root', d + '/__root__', '--msg', msg, '--author', author]
    for rel, base, _ in tg: cmd += ['--base', f'{rel}={base}']
    cmd += [rel for rel, _, _ in tg]
    if dry:
        return job, True, f'DRY-RUN would run: {" ".join(cmd[1:])} ({vnote})'
    with tempfile.TemporaryDirectory(dir=STAGE_HID) as t:
        for rel, _, src in tg:
            os.makedirs(os.path.dirname(os.path.join(t, rel)), exist_ok=True); shutil.copyfile(src, os.path.join(t, rel))
        cmd[cmd.index('--root') + 1] = t
        r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        why = (r.stderr.strip() or r.stdout.strip())[-800:]
        conflict_line(job, why, dry)
        return job, False, write_record(inbox, job, False, h, [f'stage_writer refused (exit {r.returncode}): {why}'], dry)
    try: q = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: q = {'raw': r.stdout[-300:]}
    rec = {'job': job, 'row': meta.get('row'), 'author': author, 'targets': [rel for rel, _, _ in tg],
           'base_commit': meta.get('base_commit'), 'queued': q.get('queued'), 'validator': vnote,
           'json_write': True, 'note': 'queued on muse/sz-next via stage_writer; lands in its next batch'}
    return job, True, write_record(inbox, job, True, h, rec, dry)


def once(inbox=INBOX, dry=False, do_val=True):
    res = []
    for d in sorted(glob.glob(os.path.join(inbox, '*'))):
        if not os.path.isdir(d) or os.path.basename(d).startswith(('_', '.')): continue
        r = process(d, inbox, dry, do_val)
        if r: res.append(r); print(json.dumps({'job': r[0], 'ok': r[1], 'record': r[2]}))
    if not res: print(json.dumps({'inbox': inbox, 'new': 0}))
    return res


def inbox_json_writes(job=None, row=None, inbox=INBOX):
    """For claim_gate: landed (queued) inbox records for this job/row = JSON writes."""
    n = 0
    for p in glob.glob(os.path.join(inbox, '_landed', '*.json')):
        try: r = json.load(open(p))
        except Exception: continue
        if (job and r.get('job') == job) or (row is not None and str(r.get('row')) == str(row)): n += 1
    return n


if __name__ == '__main__':
    a = sys.argv[1:]
    inbox = a[a.index('--inbox') + 1] if '--inbox' in a else INBOX
    if '--status' in a:
        print(json.dumps({'pending_dirs': len([d for d in glob.glob(inbox + '/*') if os.path.isdir(d) and not os.path.basename(d).startswith('_')]),
                          'landed': len(glob.glob(inbox + '/_landed/*.json')), 'rejected': len(glob.glob(inbox + '/_rejected/*.md'))}))
    elif '--once' in a:
        REPROCESS.update(a[i + 1] for i, x in enumerate(a) if x == '--reprocess')
        once(inbox, dry='--dry-run' in a, do_val='--no-validate' not in a)
    else:
        print(__doc__)
