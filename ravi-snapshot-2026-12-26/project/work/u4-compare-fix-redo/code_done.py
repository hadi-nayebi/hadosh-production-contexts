#!/usr/bin/env python3
"""Record U4-COMPARE-FIX-REDO code-done in the register (run from OPS)."""
import datetime, sys, zoneinfo
sys.path.insert(0, '.')
import jobsdb

now = datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).isoformat(timespec='seconds')

DERIVED = [
    {"claim": "nested declaration plants 31 of 31 as expected",
     "source": "work/u4-compare-fix-redo/plants_nested.py SUMMARY line",
     "basis": "malformed placement/overlap plants refused by name plus honest shapes judged, v3 slice frames 58-70",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix-redo/plants_nested.py",
     "log": "work/u4-compare-fix-redo/plants.log"},
    {"claim": "C1 slice head-geometry 5185 boat-shaft-geometry 8275 refused Arrowhead drawn 457",
     "source": "work/u4-compare-fix-redo/compare-c01-680.json fails_by_kind + refused entry",
     "basis": "GEN slice dump-gen-c01 frames 1-680 vs v3 dump, live spec, unchanged from REV-U4-COMPARE-FIX rerun",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix-redo/c1_counts.py",
     "log": "work/u4-compare-fix-redo/c1-counts.log"},
    {"claim": "live census placement rods 2 clean 2 static overlaps 5 finite factor 5",
     "source": "unit4-build/spec/arrows.json history_axis_placement + map_arrows overlap",
     "basis": "every live nested declaration the two head judges dereference",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix-redo/c1_counts.py",
     "log": "work/u4-compare-fix-redo/c1-counts.log"},
    {"claim": "C1 compare verdict FAIL n_fails 55222",
     "source": "work/u4-compare-fix-redo/compare-c01-680.json verdict/n_fails",
     "basis": "GEN slice frames 1-680 vs v3, live spec; identical total to REV-U4-COMPARE-FIX rerun",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix-redo/c1_counts.py",
     "log": "work/u4-compare-fix-redo/c1-counts.log"},
]

HOSTILE = [
    {"shape": "rod placement missing end",
     "result": "refused by name: head-geometry-refused Arrowhead history_axis_placement rod 'B023 EARLIER' lacks start/end finite pairs, proof written"},
    {"shape": "rod placement missing start / entry list / entry None / falsy list / container list",
     "result": "refused by name: head-geometry-refused Arrowhead history_axis_placement, proof written"},
    {"shape": "rod placement start string / len3 / NaN / end bool / end huge int / start equals end",
     "result": "refused by name: head-geometry-refused Arrowhead history_axis_placement lacks start/end finite pairs with distinct ends, proof written"},
    {"shape": "boat static overlap missing factor",
     "result": "refused by name: head-geometry-refused Arrowhead boat 'galleon' static overlap lacks finite factor, proof written"},
    {"shape": "boat overlap list / falsy list / zero",
     "result": "refused by name: head-geometry-refused Arrowhead boat 'galleon' overlap is not an object, proof written"},
    {"shape": "boat static overlap factor NaN / inf / bool / string / huge int",
     "result": "refused by name: head-geometry-refused Arrowhead boat 'galleon' static overlap lacks finite factor, proof written"},
    {"shape": "boat overlap timing missing / wrong type / unknown spelling",
     "result": "refused by name: head-geometry-refused Arrowhead boat 'galleon' overlap timing is not static|episode, proof written"},
    {"shape": "boat clearance string",
     "result": "refused by name: head-geometry-refused Arrowhead boat 'galleon' map_arrows entry lacks finite clearance, proof written"},
]


def f(d):
    for j in d['jobs']:
        if j['id'] == 'U4-COMPARE-FIX-REDO':
            j['status'] = 'code-done'
            j['code_done_at'] = now
            j['code_done'] = {"derived": DERIVED, "hostile": HOSTILE}
            j['prose_count_evidence'] = {"files": [{
                "path": "work/u4-compare-fix-redo/README.md", "cwd": "PROJ",
                "logs": ["work/u4-compare-fix-redo/plants.log",
                         "work/u4-compare-fix-redo/c1-counts.log"],
                "exempt": []}]}
            j['census_evidence'] = {"censuses": [
                {"source": "every live history_axis rod placement in unit4-build/spec/arrows.json history_axis_placement",
                 "source_count": 2, "judged_count": 2, "named_unjudged_count": 0,
                 "unjudged_reasons": [],
                 "command": "python3 work/u4-compare-fix-redo/c1_counts.py",
                 "cwd": "PROJ", "log": "work/u4-compare-fix-redo/c1-counts.log"},
                {"source": "every live static overlap in unit4-build/spec/arrows.json map_arrows items",
                 "source_count": 5, "judged_count": 5, "named_unjudged_count": 0,
                 "unjudged_reasons": [],
                 "command": "python3 work/u4-compare-fix-redo/c1_counts.py",
                 "cwd": "PROJ", "log": "work/u4-compare-fix-redo/c1-counts.log"}]}
            j['evidence'] = ("work/u4-compare-fix-redo/README.md; plants.log 31/31 (placement missing "
                             "end/start, wrong-type/falsy/NaN/bool/huge shapes, overlap missing factor, "
                             "wrong-type overlap/timing/factor, clearance string all head-geometry-refused "
                             "by name proof written no traceback; honest placement/static/episode/None/absent "
                             "judged); c1-counts.log live census rods 2/2 clean static overlaps 5/5 finite, "
                             "C1 1-680 verdict FAIL 55222 head-geometry 5185 boat-shaft-geometry 8275 "
                             "refused Arrowhead 457 unchanged; backup.sha256 before 4094db52 after 48c55e8d")
            j['overrun_cause'] = ("cpulock queue under render contention: plants run waited 157.0s in "
                                  "cpulock (348s wall for 31 slice compares), C1 rerun 89s wall; "
                                  "est 12m, code-done about 14m after start")
            return
    raise SystemExit('U4-COMPARE-FIX-REDO not found')


jobsdb.update(f)
print('code-done', now)
