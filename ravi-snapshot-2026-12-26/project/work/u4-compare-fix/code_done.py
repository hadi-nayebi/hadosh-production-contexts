#!/usr/bin/env python3
"""Record U4-COMPARE-FIX code-done in the register (run from OPS)."""
import datetime, sys, zoneinfo
sys.path.insert(0, '.')
import jobsdb

now = datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).isoformat(timespec='seconds')

DERIVED = [
    {"claim": "C1 compare verdict FAIL n_fails 49311",
     "source": "work/u4-compare-fix/compare-c01-680.json verdict/n_fails/frames",
     "basis": "GEN slice dump-gen-c01 frames 1-680 vs v3 dump, all judged objects/channels",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix/summarize.py",
     "log": "work/u4-compare-fix/summary.log"},
    {"claim": "head-geometry-refused 1 Arrowhead drawn 457 frames",
     "source": "compare-c01-680.json fails head-geometry-refused entry",
     "basis": "declared heads drawn in frames 1-680",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix/summarize.py",
     "log": "work/u4-compare-fix/summary.log"},
    {"claim": "shared non-look channels 352 differing 0",
     "source": "gen-c01-680/gen.ch.f32 vs unit4-build/dump/v3.ch.f32 channel census",
     "basis": "shared non-look channels, frames 1-680, compare tolerance",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix/summarize.py",
     "log": "work/u4-compare-fix/summary.log"},
    {"claim": "declared head census source_count 21 judged_count 13 named_unjudged_count 8",
     "source": "unit4-build/spec/intended-differences.json axis-head-size-lift + arrow-world-size objects",
     "basis": "union of declared head objects classified by dispatch shape",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix/summarize.py",
     "log": "work/u4-compare-fix/summary.log"},
    {"claim": "existing compare selftest 29 probes all as expected",
     "source": "work/U4-COMPARE-GATE-AUDIO/known_bads_compare_u4.py SUMMARY line",
     "basis": "honest v3 slices PASS plus declaration/channel/camera plants FAIL by name",
     "cwd": "PROJ", "command": "python3 work/U4-COMPARE-GATE-AUDIO/known_bads_compare_u4.py",
     "log": "work/u4-compare-fix/existing-selftest.log"},
    {"claim": "known-bad plants 11 probes all as expected",
     "source": "known_bads_head_dispatch.py plant results",
     "basis": "genname variants + missing head/rod/shaft/boats-map plants on v3 slice",
     "cwd": "PROJ", "command": "python3 work/u4-compare-fix/known_bads_head_dispatch.py",
     "log": "work/u4-compare-fix/known-bads.log"},
]

HOSTILE = [
    {"shape": "genname without pipe (same-name axis head)",
     "result": "refused by name: head-geometry-refused Arrowhead GEN name 'Arrowhead'"},
    {"shape": "genname unknown suffix",
     "result": "refused by name: head-geometry-refused Arrowhead suffix 'nosuch'"},
    {"shape": "genname empty suffix",
     "result": "refused by name: built-name-shape Arrowhead 'Arrowhead | '"},
    {"shape": "genname padded suffix",
     "result": "refused by name: head-geometry-refused Arrowhead suffix ' galleon'"},
    {"shape": "genname wrong prefix",
     "result": "refused by name: head-geometry-refused Arrowhead GEN name 'History | Arrowhead'"},
    {"shape": "missing head in GEN dump",
     "result": "refused by name: missing-in-gen Arrowhead 'Arrowhead | galleon'"},
    {"shape": "missing rod in GEN dump",
     "result": "refused by name: head-geometry-refused Arrowhead 'Rod | B023 EARLIER' missing"},
    {"shape": "missing boats_map entry",
     "result": "refused by name: head-geometry-refused Arrowhead boat 'galleon' missing finite angle_deg"},
    {"shape": "missing boat shaft",
     "result": "refused by name: head-geometry-refused Arrowhead 'Shaft | galleon' missing"},
    {"shape": "built name not a string",
     "result": "refused by name: built-name-shape Arrowhead 123"},
]


def f(d):
    for j in d['jobs']:
        if j['id'] == 'U4-COMPARE-FIX':
            j['status'] = 'code-done'
            j['code_done_at'] = now
            j['code_done'] = {"derived": DERIVED, "hostile": HOSTILE}
            j['prose_count_evidence'] = {"files": [{
                "path": "work/u4-compare-fix/README.md", "cwd": "PROJ",
                "logs": ["work/u4-compare-fix/summary.log",
                         "work/u4-compare-fix/known-bads.log"],
                "exempt": [{"token": "3", "reason": "unit number in 'Unit 3', not a derived count"},
                           {"token": "4", "reason": "unit number in 'Unit 4', not a derived count"}]}]}
            j['census_evidence'] = {"censuses": [{
                "source": "every declared head object in intended-differences axis-head-size-lift + arrow-world-size, classified by dispatch shape",
                "source_count": 21, "judged_count": 13, "named_unjudged_count": 8,
                "unjudged_reasons": ["refused-shape names printed in summary.log: Major axis, Major axis.001, Arrowhead, Arrowhead.001, Arrowhead.014, History | Arrow, Size | Arrow, Speed | Arrow; owner U4-AXIS-HEAD-JUDGE"],
                "command": "python3 work/u4-compare-fix/summarize.py",
                "cwd": "PROJ", "log": "work/u4-compare-fix/summary.log"}]}
            j['evidence'] = ("work/u4-compare-fix/README.md; compare-c01-680.json/.log verdict FAIL "
                             "49311 fails frames 1-680, head-geometry-refused Arrowhead 457 drawn frames; "
                             "known-bads.log 11 probes; existing-selftest.log; backup.sha256 "
                             "before dc8b5220 after 4094db52; owner U4-AXIS-HEAD-JUDGE scheduled")
            j['overrun_cause'] = ("existing compare selftest (known_bads_compare_u4.py honest slices + plants) "
                                  "ran 21m24s wall under cpulock --job U4-COMPARE-FIX (user 4m22s: queue "
                                  "behind the render/other cpu.lock holders, each plant a full 680-frame "
                                  "compare); C1 compare about 28 s, head-dispatch plants about 50 s")
            return
    raise SystemExit('U4-COMPARE-FIX not found')


jobsdb.update(f)
print('code-done', now)
