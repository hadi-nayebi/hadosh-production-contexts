#!/usr/bin/env python3
"""pdf_shown_gate.py — C464 + C466 (asks A-1087, A-1112).

C464 Every PDF version reaches Hadi as it lands (Hadi 2026-12-18 22:34
"When I can see the PDFs for all the versions that you are working"):
  unshown [--git]   landed unit PDFs with no ledger row, each with its
                    score label (pdf_score_<sha256>.md beside it, else
                    "unscored (critic running)"). Empty = clean, exit 0;
                    any unshown = exit 1. Run every wake; attach each
                    listed version to Hadi with its label, then `record`.
C466 Never reshow an unchanged older version (Hadi 2026-12-18 22:41,
U8 v4 zero change): shown-hash ledger hq/pdf_shown_ledger.jsonl.
  check <pdf> [--label unchanged]
                    REFUSED (exit 1) if this exact sha256 was already
                    shown and the delivery is not labelled unchanged.
  record <pdf> [--score N|unscored] [--label unchanged]
                    append a shown row; refuses a duplicate hash unless
                    --label unchanged (recorded as reshow-unchanged).
  baseline [--git]  one pre-gate row per already-landed PDF not yet in
                    the ledger (kind=baseline, NOT a claim it was shown),
                    so `unshown` is clean for history and catches every
                    new landing from then on.
--git reads landed PDFs from origin/muse/sz-jobs in the local mirror
(~/workspace/section-zero/repo, section-zero/jobs/plans/context/units/);
default scans the local plans/context/units/ tree. --selftest planted.
"""
import sys, os, re, json, hashlib, subprocess, tempfile, datetime

HERE = os.path.dirname(os.path.realpath(__file__))
PLANS = os.path.dirname(HERE)
LEDGER = os.path.join(HERE, 'pdf_shown_ledger.jsonl')
UNITS = os.path.join(PLANS, 'context', 'units')
REPO = os.path.expanduser('~/workspace/section-zero/repo')
GIT_PREFIX = 'section-zero/jobs/plans/context/units/'

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def score_label(pdf_path, digest):
    """Honest score from pdf_score_<sha256>.md beside the PDF, else unscored."""
    sf = os.path.join(os.path.dirname(pdf_path), 'pdf_score_%s.md' % digest)
    if os.path.exists(sf):
        m = re.search(r'^score:\s*(\S+)', open(sf).read(), re.M)
        if m:
            return 'score %s' % m.group(1)
    return 'unscored (critic running)'

def load_ledger(path=LEDGER):
    rows = []
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

def append_row(row, path=LEDGER):
    row = dict(row)
    row.setdefault('ts', datetime.datetime.now(datetime.timezone.utc)
                   .strftime('%Y-%m-%dT%H:%M:%SZ'))
    with open(path, 'a') as f:
        f.write(json.dumps(row) + '\n')
    return row

def local_pdfs(units=UNITS):
    out = []
    for root, _dirs, files in os.walk(units):
        for fn in sorted(files):
            if fn.lower().endswith('.pdf'):
                p = os.path.join(root, fn)
                out.append({'path': os.path.relpath(p, PLANS), 'file': p,
                            'sha256': sha256_file(p), 'git_blob': None})
    return out

def git_pdfs(repo=REPO, rows=None):
    out = subprocess.run(
        ['git', '-C', repo, 'ls-tree', '-r', 'origin/muse/sz-jobs', '--',
         GIT_PREFIX], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit('git ls-tree failed: ' + out.stderr.strip())
    pdfs = []
    for line in out.stdout.splitlines():
        meta, path = line.split('\t', 1)
        if not path.lower().endswith('.pdf'):
            continue
        blob = meta.split()[2]
        rel = path[len('section-zero/jobs/plans/'):]
        local = os.path.join(PLANS, rel)
        # blob-first: a landed blob already in the ledger needs no hash
        # (wired wakeup check stays fast; identity is the blob, C466)
        known = rows is not None and any(r.get('git_blob') == blob for r in rows)
        digest = None if known else (sha256_file(local)
                                     if os.path.exists(local) else None)
        pdfs.append({'path': rel, 'file': local, 'sha256': digest,
                     'git_blob': blob})
    return pdfs

def accounted(pdf, rows):
    # Identity is the hash (sha256 local / git blob landed), never the
    # filename: same bytes under a new name are the same version (C466).
    for r in rows:
        if pdf.get('git_blob') and r.get('git_blob') == pdf['git_blob']:
            return True
        if pdf.get('sha256') and r.get('sha256') == pdf['sha256']:
            return True
        if r.get('path') == pdf['path'] and r.get('kind') == 'baseline' \
                and not pdf.get('git_blob') and not pdf.get('sha256'):
            return True
    return False

def unshown(pdfs, rows):
    out = []
    for pdf in pdfs:
        if not accounted(pdf, rows):
            label = (score_label(pdf['file'], pdf['sha256'])
                     if pdf.get('sha256') else 'unscored (critic running)')
            out.append(dict(pdf, score=label))
    return out

def check(pdf_path, rows, label=None):
    digest = sha256_file(pdf_path)
    shown = [r for r in rows if r.get('sha256') == digest
             and r.get('kind') in ('shown', 'reshow-unchanged')]
    if shown and label != 'unchanged':
        return ('REFUSED: sha256 %s already shown %s (%s); reshow only '
                'labelled unchanged' % (digest[:12], shown[-1].get('ts'),
                                        shown[-1].get('path')))
    if shown:
        return 'PASS: unchanged reshow, labelled unchanged (%s)' % digest[:12]
    return 'PASS: new version, not shown before (%s)' % digest[:12]

def record(pdf_path, rows, ledger=LEDGER, score=None, label=None):
    verdict = check(pdf_path, rows, label)
    if verdict.startswith('REFUSED'):
        return verdict
    digest = sha256_file(pdf_path)
    kind = 'reshow-unchanged' if 'unchanged reshow' in verdict else 'shown'
    append_row({'kind': kind,
                'path': os.path.relpath(os.path.abspath(pdf_path), PLANS),
                'sha256': digest, 'git_blob': None,
                'score': score or score_label(pdf_path, digest),
                'label': label or 'new version'}, ledger)
    return 'RECORDED %s %s %s' % (kind, digest[:12],
                                  score or score_label(pdf_path, digest))

def baseline(pdfs, rows, ledger=LEDGER):
    n = 0
    for pdf in pdfs:
        if not accounted(pdf, rows):
            append_row({'kind': 'baseline', 'path': pdf['path'],
                        'sha256': pdf.get('sha256'),
                        'git_blob': pdf.get('git_blob'),
                        'score': None,
                        'label': 'pre-gate baseline, not claimed shown'},
                       ledger)
            n += 1
    return n

def selftest():
    td = tempfile.mkdtemp(dir=os.path.expanduser('~/workspace/scratch'))
    units = os.path.join(td, 'units', 'unit-08')
    os.makedirs(units)
    ledger = os.path.join(td, 'ledger.jsonl')
    v1 = os.path.join(units, 'unit-08-ravi-v1.pdf')
    open(v1, 'wb').write(b'%PDF-planted-v1')
    d1 = sha256_file(v1)
    open(os.path.join(units, 'pdf_score_%s.md' % d1), 'w').write(
        'sha: %s\nscore: 61\n' % d1)
    # C464 planted: landed but unshown is listed with its score label
    pdfs = [{'path': 'context/units/unit-08/unit-08-ravi-v1.pdf',
             'file': v1, 'sha256': d1, 'git_blob': None}]
    u = unshown(pdfs, load_ledger(ledger))
    assert len(u) == 1 and u[0]['score'] == 'score 61', u
    # unscored planted version is labelled, never silently dropped
    v2 = os.path.join(units, 'unit-08-ravi-v2.pdf')
    open(v2, 'wb').write(b'%PDF-planted-v2')
    pdfs.append({'path': 'context/units/unit-08/unit-08-ravi-v2.pdf',
                 'file': v2, 'sha256': sha256_file(v2), 'git_blob': None})
    u = unshown(pdfs, load_ledger(ledger))
    assert len(u) == 2 and 'unscored' in u[1]['score'], u
    # record both shown -> unshown empty = clean
    assert record(v1, load_ledger(ledger), ledger).startswith('RECORDED')
    assert record(v2, load_ledger(ledger), ledger).startswith('RECORDED')
    assert unshown(pdfs, load_ledger(ledger)) == []
    # C466 planted: reshow of unchanged hash refused, labelled passes
    assert check(v1, load_ledger(ledger)).startswith('REFUSED')
    assert record(v1, load_ledger(ledger), ledger).startswith('REFUSED')
    assert check(v1, load_ledger(ledger), 'unchanged').startswith('PASS')
    assert record(v1, load_ledger(ledger), ledger,
                  label='unchanged').startswith('RECORDED reshow')
    # new bytes under an old name pass (hash, not filename, is identity)
    open(v1, 'wb').write(b'%PDF-planted-v1-changed')
    assert check(v1, load_ledger(ledger)).startswith('PASS: new')
    # baseline accounts history without claiming shown
    v3 = os.path.join(units, 'unit-08-ravi-v3.pdf')
    open(v3, 'wb').write(b'%PDF-planted-v3')
    pdfs.append({'path': 'context/units/unit-08/unit-08-ravi-v3.pdf',
                 'file': v3, 'sha256': sha256_file(v3), 'git_blob': None})
    assert baseline(pdfs, load_ledger(ledger), ledger) == 1
    assert unshown(pdfs, load_ledger(ledger)) == []
    kinds = [r['kind'] for r in load_ledger(ledger)]
    assert kinds == ['shown', 'shown', 'reshow-unchanged', 'baseline'], kinds
    print('selftest OK: C464 unshown+score-label+empty-clean, '
          'C466 reshow refused/labelled-pass/new-hash-pass, baseline')

def main(argv):
    use_git = '--git' in argv
    argv = [a for a in argv if a != '--git']
    if '--selftest' in argv:
        selftest(); return 0
    cmd = argv[0] if argv else ''
    rows = load_ledger()
    if cmd == 'unshown':
        pdfs = git_pdfs(rows=rows) if use_git else local_pdfs()
        u = unshown(pdfs, rows)
        for pdf in u:
            print('UNSHOWN %s · %s' % (pdf['path'], pdf['score']))
        print('unshown %d of %d landed%s' % (len(u), len(pdfs),
              ' (clean)' if not u else ' — attach each to Hadi, then record'))
        return 0 if not u else 1
    if cmd == 'baseline':
        pdfs = git_pdfs(rows=rows) if use_git else local_pdfs()
        print('baseline rows added: %d' % baseline(pdfs, rows))
        return 0
    if cmd in ('check', 'record'):
        label = 'unchanged' if '--label' in argv and \
            argv[argv.index('--label') + 1] == 'unchanged' else None
        if cmd == 'check':
            r = check(argv[1], rows, label); print(r)
            return 0 if r.startswith('PASS') else 1
        score = argv[argv.index('--score') + 1] if '--score' in argv else None
        r = record(argv[1], rows, score=score, label=label); print(r)
        return 0 if r.startswith('RECORDED') else 1
    print(__doc__); return 2

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
