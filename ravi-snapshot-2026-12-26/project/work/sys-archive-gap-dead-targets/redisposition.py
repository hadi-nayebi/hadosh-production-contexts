"""Re-disposition dead archive targets (SYS-ARCHIVE-GAP-DEAD-TARGETS).
Line-based: untouched rows keep their exact bytes. Append-safe: if the file
changes during transform, re-read and redo (max 5). Rows identified by
(review, target, finding/item prefix), never line number alone."""
import json, os, sys, tempfile

OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
ARCH = os.path.join(OPS, 'review-archive.jsonl')
T = '2026-12-26T03:56:00-05:00'
BY = 'SYS-ARCHIVE-GAP-DEAD-TARGETS'

# (review, target, text prefix) -> resolution evidence; target must be done + right way
RESOLVED = {
 ('REV-SYS-DASH-PANELS-AGREE', 'SYS-DASH-LEDGER-LEGEND-DEBT', 'ledger status bar'):
  'owner task names this finding verbatim; done, method_verdict right way',
 ('REV-SYS-DASH-PANELS-AGREE', 'SYS-DASH-LEDGER-LEGEND-DEBT', 'ledger DEBT dedupe'):
  'owner task names this finding verbatim; done, method_verdict right way',
 ('REV-U3-COMPARE-NAN-FIX-2', 'KIT-FILMGATE-DEST-DIR', 'film_gate deliver given a directory'):
  'owner task: refuse directory destination by name; done, method_verdict right way',
 ('REV-KIT-SDNA-GEN-BLEND-2', 'KIT-TMP-HYGIENE', 'test-only/helper temp dirs'):
  'done, method_verdict right way; proof 17/17 private TMPDIR empty success+error',
 ('REV-SYS-ARCHIVE-REPORT-TARGETS', 'SYS-ARCHIVE-REPORT-HOSTILE', 'archive_report.py crashes'):
  'done, method_verdict right way; hostile probe 15/15 no traceback',
 ('REV-U3-C3-MAP-ARROWS-PREP', 'U3-C6-SPEEDBOAT-EXTEND', 'speedboat shaft transient'):
  'done, method_verdict right way; episode f3706-3846 declared, compare-axis owner registered',
 ('REV-U3-LOOK-HONEY-EXPOSE', 'KIT-LOOK-NODE-CENSUS', 'kit/dryrun_build.py _prepared_look_setup'):
  'done, method_verdict right way; look census PASS unit1/2/3, 0 problems',
 ('REV-DAILY-U3-C2', 'DRAFT-CHUNKS-JSON-STALE', 'draft/CHUNKS.json still says'):
  'done, method_verdict right way; live chunks.json preferred, plan copy synced',
 ('REV-DAILY-U3-C2', 'KIT-TMP-HYGIENE', 'pin_compare.py leaves'):
  'done, method_verdict right way; pin_compare in proof 17/17, TMPDIR empty on die() path',
 ('REV-KIT-FILMGATE-CHUNK-PIN', 'KIT-SELFTEST-CHUNK-PIN', 'draft/selftest_draft.py 550/550'):
  'done, method_verdict right way; chunk-pin cases in selftest',
 ('REV-U3-GEN-C3', 'U3-REPIN-C01-C02', 'intended-differences ring declaration stales'):
  'done, method_verdict right way; c01-c03 redrawn/re-pinned, joined C1+C2+C3 gate rc0',
 ('REV-U3-GEN-C3', 'U3-REPIN-C01-C02', 'draft_core.py edited 02:35'):
  'done, method_verdict right way; c03 redrawn, checks re-recorded PASS bound fresh',
 ('REV-KIT-DRAFTFRAMES-PROVENANCE', 'U3-REPIN-C01-C02', 'draft_core.py is a bound SCRIPT_INPUT'):
  'done, method_verdict right way; 731 frames redrawn, manifests re-bound',
 ('REV-SYS-WRANGLER-DRAFT-TARGET', 'SYS-WRANGLER-CHECKS-SET', 'partial film-checks dict'):
  'done, method_verdict right way; REQUIRED_DRAFT_CHECKS set judged whole',
 ('REV-U3-GEN-C4', 'U3-CARD-CLEARANCE-C4', 'unit-gate G11 FAIL (6 moving overlaps'):
  'done, method_verdict right way; classified 19 class B + 5 class C, no class A',
 ('REV-U3-GEN-C4', 'U3-REPIN-C01-C02', 'leader-rig-ends fill stales'):
  'done, method_verdict right way; c01-c03 redrawn/re-pinned after leader fill',
 ('REV-U3-CARD-CLEARANCE-C4', 'U3-GATE-CLASSB-DELIVERY', 'recorded unit-gate G11 FAIL blocks'):
  'done, method_verdict right way; classified delivery mechanism, plants 16/16 refuse',
}
# (review, target, text prefix) -> (new target, redisposition note)
RETARGET = {
 ('REV-SYS-DASH-PANELS-AGREE-2', 'SYS-DASH-LEDGER-LEGEND-DEBT', 'Requests panel count text'):
  ('SYS-DASH-CNT-TXT-STATUSES',
   'owner done without handling this (cnt_txt live 2026-12-26 still omits held/'
   'waiting_blender_admission); live owner registered by ' + BY),
 ('REV-U3-GEN-BUILD', 'U3-C4-C6-PREP', 'emphasis-on-word / exit-shrink-14f'):
  ('U3-COMPARE-HARDEN',
   'owner done but proposal not applied: objects=[] still live in intended-differences.json '
   '2026-12-26; requirement appended to U3-COMPARE-HARDEN task by ' + BY),
 ('REV-U4-DUMP-PREP', 'U4-DUMP', 'no Unit 4 extras/geometry agreement gate'):
  ('U4-DUMP-EXTRAS',
   'U4-DUMP done without extras (by design); live owner U4-DUMP-EXTRAS scheduled, '
   'needed before U4 spec fill; re-targeted by ' + BY),
}


def key_of(r):
    text = r.get('finding') or r.get('item') or ''
    return (r.get('review') or r.get('job'), r.get('target') or r.get('job_id'), text)


def transform(lines, jobs):
    out, done_res, done_ret = [], set(), set()
    for line in lines:
        if not line.strip():
            out.append(line); continue
        r = json.loads(line)
        rev, tgt, text = key_of(r)
        hit = None
        for (rv, tg, prefix), ev in RESOLVED.items():
            if rev == rv and tgt == tg and text.startswith(prefix):
                hit = ('resolved', (rv, tg, prefix), ev)
        for (rv, tg, prefix), val in RETARGET.items():
            if rev == rv and tgt == tg and text.startswith(prefix):
                hit = ('retarget', (rv, tg, prefix), val)
        if hit is None:
            out.append(line); continue
        kind, k, val = hit
        if kind == 'resolved':
            j = jobs.get(tgt, {})
            assert j.get('status') == 'done' and j.get('method_verdict') == 'right way', \
                f'{tgt} not done/right-way: {j.get("status")} {j.get("method_verdict")}'
            r['resolved'] = {'by': tgt, 't': T, 'evidence': val + f'; verified by {BY}'}
            done_res.add(k)
        else:
            new_tgt, note = val
            assert jobs.get(new_tgt, {}).get('status') in (
                'scheduled', 'held', 'running', 'waiting_blender_admission', 'code-done'), \
                f'{new_tgt} not live: {jobs.get(new_tgt, {}).get("status")}'
            r['target'] = new_tgt
            r.pop('job_id', None)
            prev = r.get('redisposition')
            r['redisposition'] = (prev + ' | ' if prev else '') + f'{BY} {T}: {note}'
            done_ret.add(k)
        out.append(json.dumps(r, ensure_ascii=False))
    assert done_res == set(RESOLVED), f'resolved missing {set(RESOLVED) - done_res}'
    assert done_ret == set(RETARGET), f'retarget missing {set(RETARGET) - done_ret}'
    return out


def main():
    jobs = {j['id']: j for j in json.load(open(os.path.join(OPS, 'jobs.json')))['jobs']}
    for attempt in range(5):
        st1 = os.stat(ARCH)
        lines = open(ARCH).read().splitlines()
        out = transform(lines, jobs)
        st2 = os.stat(ARCH)
        if (st1.st_size, st1.st_mtime_ns) != (st2.st_size, st2.st_mtime_ns):
            continue  # concurrent append; redo on fresh content
        fd, tmp = tempfile.mkstemp(dir=OPS, prefix='.review-archive.', suffix='.tmp')
        with os.fdopen(fd, 'w') as f:
            f.write('\n'.join(out) + '\n')
        st3 = os.stat(ARCH)
        if (st1.st_size, st1.st_mtime_ns) != (st3.st_size, st3.st_mtime_ns):
            os.unlink(tmp); continue
        os.replace(tmp, ARCH)
        print(f're-dispositioned: {len(RESOLVED)} resolved, {len(RETARGET)} retargeted, '
              f'{len(out)} rows, attempt {attempt + 1}')
        return 0
    print('FAIL: archive kept changing under transform', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
