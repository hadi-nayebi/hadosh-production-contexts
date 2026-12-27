#!/usr/bin/env python3
"""Census of scheduled jobs depending on LOCK-U3 (SYS-LOCK-DEP-READY-CENSUS).

Classifies each direct dependent real-input vs freeze-only from its register
task text, generates hidden_files/ops/lock-dep-census-20261226.md, and
checks: census covers every snapshot dependent (missing one fails by name),
no real-input or gating job is in the removal set, removed jobs no longer
depend on LOCK-U3 live and carry a recorded reason, kept jobs still depend.

--known-bad runs plants on copies and expects named failures.
"""
import json, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
CENSUS_MD = os.path.join(OPS, 'lock-dep-census-20261226.md')

# id -> (class, action, evidence)
CLASSES = {
 'U4-GEN-INPUTS': ('real-input', 'keep',
   'Unit 4 GEN inputs at Unit 4 turn; Hadi Unit 3 verdict (fleet threads, overlapping arrows, C4 fly-overs) can change standards carried into Unit 4'),
 'U3-GATE-MSG-TRUNCATION-REST': ('freeze-only', 'keep-gates',
   'gate_u3_gen.py message text; film gate in front of delivery, pipeline freeze'),
 'KIT-HIDE-PARTITION-ARROW-ROWS': ('freeze-only', 'keep-gates',
   'kit hide check partition; check in front of builds, task says between units (pipeline freeze)'),
 'KIT-REMAP-EVAL-DOMAIN': ('freeze-only', 'keep-gates',
   'spec_eval aim-remap domain vs Blender; build-path evaluation, between units'),
 'KIT-PREFLIGHT-MAIN-CALLS-HARDEN': ('freeze-only', 'keep-gates',
   'preflight_build.py hardening; preflight gate in front of Blender, pipeline freeze'),
 'U3-SKELETON-LEADER-END-SHAPE': ('freeze-only', 'keep-gates',
   'check_skeleton leader shape; film check consumed by kit, verdict does not change the crash fix'),
 'KIT-ARROW-LAYER-FALSY-CONTAINERS': ('freeze-only', 'keep-gates',
   'kit/arrow_layer.py container shapes; kit consumer of builds, between units'),
 'KIT-ARROW-CHILD-TYPE-NAMES': ('freeze-only', 'keep-gates',
   'arrow_layer declared children shapes; report-tier but edits kit consumer, between units'),
 'SYS-HOLD-REASON-SPELLING': ('freeze-only', 'keep-gates',
   'focus.hold_reason_problems register rule; new register rule inside a unit is frozen'),
 'SYS-CLAIM-DIMS-POINTER-STEM': ('freeze-only', 'keep-gates',
   'claim_dims gate derivation; gate in front of code-done, between units'),
 'SYS-REVIEW-CLOSES-WITH-VERDICT': ('freeze-only', 'keep-gates',
   'review-close verdict gate; new register gate, pipeline freeze'),
 'U3-SKELETON-LIVE-CONSUMER-SHAPE': ('freeze-only', 'keep-gates',
   'check_skeleton LIVE consumer shape; film check, between units'),
 'U3-CATALOGUE-U3-OOM': ('freeze-only', 'keep-gates',
   'catalogue_u3.py OOM; check catalogue in front of verdicts, between units'),
 'U2-CAM-RIG-PROOF-REFRESH': ('freeze-only', 'keep-gates',
   'film-tier u2-cam-rig proof refresh; film check evidence, verdict does not change recompute'),
 'SYS-CODEDONE-ADD-RECORD-BIND': ('freeze-only', 'keep-gates',
   'jobsdb code-done record binding; register gate rule, between units'),
 'KIT-PREFLIGHT-GRID-ASSET-ENUM': ('freeze-only', 'keep-gates',
   'preflight enum classification; preflight gate in front of Blender'),
 'SYS-DAILY-PICTURES-FROM-REGISTER': ('freeze-only', 'keep-hadi-timing',
   'daily/performance pictures; Hadi Dec 25 22:14 fix the pictures between units, verdict does not change the redraw'),
 'SYS-DASH-CNT-TXT-STATUSES': ('freeze-only', 'remove',
   'dashboard Requests panel count text; report-tier polish, gates nothing in front of Blender/delivery, verdict changes no count'),
 'SYS-HOLD-FIXTURE-TESTS': ('freeze-only', 'remove',
   'two test fixtures under hold-reason floor; test-only fix, gates nothing, verdict changes no fixture'),
 'SYS-ARCHIVE-BASELINE-FUTURE-T': ('freeze-only', 'remove',
   'archive_report.py future baseline refusal; report-tier check, gates nothing in front of Blender/delivery'),
 'OPS-CI-REPORT-RUN': ('freeze-only', 'remove',
   'one report-tier CI run; report tier travels beside the film, gates nothing, verdict changes no check list'),
}
TRANSITIVE = ['KIT-PREFLIGHT-ARROW-GRAPH', 'KIT-PREFLIGHT-ORIGIN-GRID-ENUM',
 'KIT-PREFLIGHT-ARROWS-LABELS-ENUM', 'KIT-PREFLIGHT-LEADER-WORLD-ENUM',
 'KIT-PREFLIGHT-GRAPH-TAIL-ENUM', 'KIT-PREFLIGHT-PROBES-ROWS']

def snapshot_dependents(snap):
    return [j['id'] for j in snap['scheduled'] if 'LOCK-U3' in j['depends_on']]

def problems(snap, classes, live=None):
    out = []
    deps = snapshot_dependents(snap)
    for jid in deps:
        if jid not in classes:
            out.append(f'MISSING-CLASS {jid}: live LOCK-U3 dependent not in census')
    for jid, (cls, action, _ev) in classes.items():
        if jid not in deps:
            out.append(f'NOT-A-DEPENDENT {jid}: in census, not a snapshot dependent')
        if action == 'remove' and cls != 'freeze-only':
            out.append(f'REAL-INPUT-REMOVAL {jid}: {cls} job in removal set')
    if live is not None:
        b = {j['id']: j for j in live['jobs']}
        for jid, (cls, action, _ev) in classes.items():
            j = b.get(jid)
            if j is None:
                out.append(f'GONE {jid}: not in live register'); continue
            has = 'LOCK-U3' in (j.get('depends_on') or [])
            if action == 'remove':
                if has: out.append(f'STILL-DEPENDS {jid}: removal not applied live')
                r = j.get('lock_dep_removed') or {}
                if not (isinstance(r, dict) and len(str(r.get('reason', '')).strip()) >= 12):
                    out.append(f'NO-REASON {jid}: lock_dep_removed reason missing/short')
            elif not has:
                out.append(f'DEP-LOST {jid}: kept job no longer depends on LOCK-U3')
    return out

def known_bad(snap):
    cases = []
    c = dict(CLASSES); del c['U4-GEN-INPUTS']
    cases.append(('missing dependent', problems(snap, c)))
    c = dict(CLASSES); c['U4-GEN-INPUTS'] = ('real-input', 'remove', 'plant')
    cases.append(('real-input removal', problems(snap, c)))
    c = dict(CLASSES); c['GHOST-JOB'] = ('freeze-only', 'remove', 'plant')
    cases.append(('ghost dependent', problems(snap, c)))
    ok = True
    for name, probs in cases:
        named = bool(probs)
        print(f'KNOWN-BAD {name}: {"FAIL named: " + "; ".join(probs) if named else "PASSED SILENTLY"}')
        ok = ok and named
    print('KNOWN-BAD PASS' if ok else 'KNOWN-BAD FAIL')
    return 0 if ok else 1

def write_md(snap):
    deps = snapshot_dependents(snap)
    counts = {}
    for cls, action, _ in CLASSES.values():
        counts[(cls, action)] = counts.get((cls, action), 0) + 1
    lines = ['# LOCK-U3 dependency census — Dec 26, 2026',
     '',
     f"Snapshot {snap['t']}: scheduled {len(snap['scheduled'])}, direct LOCK-U3 dependents {len(deps)}, "
     f"transitive-only {len(TRANSITIVE)} (preflight chain, freeze-only gating, kept).",
     'LOCK-U3 held waiting on Hadi since 2026-12-26T07:33-05:00 (joined Units 1-3 film delivered).',
     '',
     'Classes: real-input = a Unit 3 verdict changes the work; freeze-only = pipeline freeze / between-units timing only.',
     'Dependency removed only from freeze-only jobs whose work gates nothing in front of Blender/delivery, reason recorded on each job.',
     'Video lane stays declared short (OPS-LANE-NO-BUSYWORK-1330) until LOCK-U3; no audit inventory registered to fill a lane.',
     '']
    for jid in deps:
        cls, action, ev = CLASSES[jid]
        lines.append(f'- {jid}: {cls} / {action} — {ev}')
    lines += ['', 'Transitive-only (depend through the preflight chain, all freeze-only gating, kept): '
              + ', '.join(TRANSITIVE), '']
    for (cls, action), n in sorted(counts.items()):
        lines.append(f'count {cls} {action}: {n}')
    open(CENSUS_MD, 'w').write('\n'.join(lines) + '\n')
    return counts

def main():
    snap = json.load(open(os.path.join(HERE, 'snapshot.json')))
    if '--known-bad' in sys.argv:
        return known_bad(snap)
    counts = write_md(snap)
    sys.path.insert(0, OPS)
    import jobsdb
    live = jobsdb.read()
    probs = problems(snap, CLASSES, live)
    deps = snapshot_dependents(snap)
    ready = [j['id'] for j in live['jobs'] if j.get('status') == 'scheduled'
             and all({x['id']: x for x in live['jobs']}.get(d, {}).get('status') in ('done', 'superseded')
                     for d in (j.get('depends_on') or []))]
    print(f"scheduled {len(snap['scheduled'])} direct-dependents {len(deps)} transitive {len(TRANSITIVE)}")
    for (cls, action), n in sorted(counts.items()):
        print(f'count {cls} {action}: {n}')
    print('removed:', ', '.join(sorted(k for k, v in CLASSES.items() if v[1] == 'remove')))
    print('ready scheduled live:', ', '.join(sorted(ready)))
    print('census md:', CENSUS_MD)
    if probs:
        print('CENSUS FAIL'); [print(' ', p) for p in probs]; return 1
    print('CENSUS PASS source', len(deps), 'judged', len(CLASSES), 'named_unjudged 0 difference 0')
    return 0

if __name__ == '__main__':
    sys.exit(main())
