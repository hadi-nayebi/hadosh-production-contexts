# REV-U4-COMPARE-FIX-REDO — right way

Reviewed U4-COMPARE-FIX-REDO (nested declaration validation in
unit4-build/compare_gen_u4.py; backup hash verified before 4094db52 /
after 48c55e8d, diff confined to _finite_num, placement validation in
head_geometry_fail, clearance/overlap validation in boat_plan_refusal).

Critical list (check/gate): passes honest, fails known-bads incl. unseen
shapes, fails closed by name with proof, live census, no live verdict
change, heavy run under cpulock --job REV-U4-COMPARE-FIX-REDO.

Own probes (probes.log, SUMMARY 24/24): unseen malformed shapes all
refused by name as head-geometry-refused, proof written, no traceback —
placement container None/string/False, start dict/None-element/len-1,
end nested/inf, empty entry; overlap True/string, timing list/None,
factor None/list, clearance None/bool/huge-int/NaN. Honest judged
(head_geometry=13, no refusal): other-rod placement only, extra placement
key, live static overlap shape, episode overlap. Builder plants 31/31
and C1 counts re-derived from compare-c01-680.json: verdict FAIL,
n_fails 55222, frames 1-680, head-geometry 5185, boat-shaft-geometry
8275, refused Arrowhead drawn 457 — unchanged. Live census: placement
rods 2, static overlaps 5, timings all static, 0 outside static|episode.

Archive (dropped, in review-archive.jsonl): finite zero/negative static
factor is not refused by name but geometry FAILs by name on every frame
(head+shaft 13/13), so no silent pass and outside the finite-factor
claim; episode overlap factor garbage is ignored because boat_plan never
dereferences it for episode timing, geometry still judged.

Must-fix: none. Verdict: right way.
Reproduce from PROJ `python3 work/rev-u4-compare-fix-redo/probes.py`
(heavy: run under render-slot/cpulock --job REV-U4-COMPARE-FIX-REDO).
