#!/usr/bin/env python3
"""REV-OPS-CI-FILM-RUN probe: re-derive from ci-last.json + live register.
Read-only. No CI re-run."""
import json, re, sys
PROJ = '/home/hatch/workspace/projects/section-zero-blender'
OPS = '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops'
fails = []
def check(name, ok, detail=''):
    print(('PASS' if ok else 'FAIL'), name, detail)
    if not ok: fails.append(name)

d = json.load(open(f'{PROJ}/kit/ci-last.json'))
res = d['results']
check('verdict FAIL 32/35', (d['verdict'], d['passed'], d['total']) == ('FAIL', 32, 35),
      f"{d['verdict']} {d['passed']}/{d['total']}")
check('wall/queue/serial', (d['wall_s'], d['queue_s'], d['serial']) == (726.6, 0.0, False),
      f"wall {d['wall_s']} queue {d['queue_s']} serial {d['serial']}")
check('kit unchanged during run', d['kit_changed_during_run'] == [])
check('snapshot counts', (d['snapshot']['copied'], d['snapshot']['linked']) == (8894, 24557))
film_fails = sorted(r['name'] for r in res if r['verdict'] != 'PASS')
check('exactly 3 film fails', film_fails == ['arrow-logic', 'builder-preflight', 'u2-cam-rig'], str(film_fails))
check('no NOT RUN / rc125', all(r['verdict'] in ('PASS', 'FAIL') and r['rc'] != 125 for r in res),
      str(sorted({(r['verdict'], r['rc']) for r in res})))
times = {r['name']: r['seconds'] for r in res}
check('fail times', (times['builder-preflight'], times['arrow-logic'], times['u2-cam-rig']) == (588.9, 583.8, 6.0),
      str({k: times[k] for k in film_fails}))
# failures.log extraction matches ci-last line for line (first block)
fl = open(f'{PROJ}/work/ops-ci-film-run/failures.log').read().splitlines()
check('failures.log header', fl[0].startswith('verdict FAIL passed 32 / 35 wall 726.6 serial False queue_s 0.0'), fl[0])
rows = [l for l in fl[1:36] if l.strip()]
mine = [f"{r['verdict']} {r['name']} {r['seconds']} queue {r['queue_s']}" for r in res]
check('failures.log rows == ci-last extraction', rows == mine,
      '' if rows == mine else str([x for x in zip(rows, mine) if x[0] != x[1]][:3]))
# failure tails carry the claimed causes
tails = {r['name']: ' '.join(r.get('tail') or []) for r in res}
check('arrow-logic cause', 'shaft_d differs from the spec entry (0.014 vs spec 0.018' in tails['arrow-logic'])
check('preflight cause', 'PREFLIGHT SELFTEST FAIL (4 failures)' in tails['builder-preflight'])
check('u2-cam-rig cause', 'spec proof != recomputed' in tails['u2-cam-rig'] and '0.007627042597732725' in tails['u2-cam-rig'])

# list.log: 83 checks; film 35 + report 48 = 83, disjoint
listed = [l.split()[1] for l in open(f'{PROJ}/work/ops-ci-film-run/list.log') if l.strip()]
check('list.log 83 checks', len(listed) == 83, str(len(listed)))
film_log = open(f'{PROJ}/work/ops-ci-film-run/ci-film.log').read()
m = re.search(r'CI REPORT \(does not block\): (\d+) report-tier check\(s\) not PASS: (.+) - file a job', film_log)
report_names = [s.strip() for s in m.group(2).split(',')] if m else []
check('report line 48 names', m and int(m.group(1)) == 48 and len(report_names) == 48, str(len(report_names)))
check('film+report = listed, disjoint',
      sorted([r['name'] for r in res] + report_names) == sorted(listed))
check('gate refused names 3', 'GATE REFUSED (film tier): film check not PASS: builder-preflight FAIL, u2-cam-rig FAIL, arrow-logic FAIL' in film_log)
req = open(f'{PROJ}/work/ops-ci-film-run/ci-require.log').read()
check('require RC 1 refused by name', 'CI GATE REFUSED: film check not PASS: builder-preflight FAIL, u2-cam-rig FAIL, arrow-logic FAIL' in req and '\nRC 1\n' in req)

# register: owners exactly one open each, deps as claimed, no 48 duplicates
reg = json.load(open(f'{OPS}/jobs.json'))
S = {j['id']: j for j in reg['jobs']}
def status(i): return S.get(i, {}).get('status', 'MISSING')
check('arrow owner scheduled, dep done', status('KIT-ARROW-SEAT-RECORD-SYNC') == 'scheduled'
      and status('SKILL-COMMANDS-RUNNER') == 'done',
      f"{status('KIT-ARROW-SEAT-RECORD-SYNC')} dep {status('SKILL-COMMANDS-RUNNER')}")
check('preflight owner scheduled est60, dep done', status('KIT-PREFLIGHT-ARROW-GRAPH') == 'scheduled'
      and S['KIT-PREFLIGHT-ARROW-GRAPH'].get('est_min') == 60 and status('KIT-WIRE-ARROW-LAYER') == 'done')
check('cam-rig owner filed depends LOCK-U3', status('U2-CAM-RIG-PROOF-REFRESH') == 'scheduled'
      and S['U2-CAM-RIG-PROOF-REFRESH'].get('depends_on') == ['LOCK-U3'])
check('report-run filed depends LOCK-U3', status('OPS-CI-REPORT-RUN') == 'scheduled'
      and S['OPS-CI-REPORT-RUN'].get('depends_on') == ['LOCK-U3'])
open_jobs = [j for j in reg['jobs'] if j.get('status') in ('scheduled', 'held', 'running', 'code-done')]
for label, needle in [('arrow_seat shaft_d', 'arrow_seat'), ('cam-rig proof', 'CAM-RIG-PROOF'),
                      ('report run', 'CI-REPORT-RUN')]:
    hits = [j['id'] for j in open_jobs if needle in j['id'] or needle in (j.get('task') or '')]
    print('INFO open jobs mentioning', label, hits)
# jobs created during/just after the run window: exactly the filed ones + reviews/redos of siblings
created = sorted(j['id'] for j in reg['jobs']
                 if '2026-12-26T08:10' <= str(j.get('registered_at') or j.get('created') or '') <= '2026-12-26T08:29:59')
print('INFO created 08:10-08:29:', created)
check('no per-report-check duplicate filings',
      not [i for i in created if any(i.startswith(n.upper().replace('-', '-')) for n in report_names)
           and i not in ('OPS-CI-REPORT-RUN',)], '')
# boundary: reviewed job code-done, review entry covers it
check('OPS-CI-FILM-RUN code-done', status('OPS-CI-FILM-RUN') == 'code-done')
check('review covers it', S['REV-OPS-CI-FILM-RUN'].get('reviews') == ['OPS-CI-FILM-RUN'])

print('PROBE', 'FAIL' if fails else 'PASS', fails)
sys.exit(1 if fails else 0)
