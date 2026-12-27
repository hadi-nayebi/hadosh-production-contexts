# U3-REPIN-C01-C02 — re-pin + redraw c01/c02/c03

Cause: intended-differences.json edits (GridRing ring 02:24, leader-rig-ends
fill 02:38 EST) staled all three chunk compare pins; draft_core.py edit
(KIT-DRAFTFRAMES-PROVENANCE 02:35) staled all three chunk manifests
(SCRIPT_INPUT). Before: draft_core check rc 1 on c01/c02/c03,
manifest_problems "input script draft/draft_core.py changed", problems 0
(before-check.log). No rebind-without-redraw path; no hash hand-edited.

Done, in order:
1. Re-pinned c01/c02/c03 via draft/pin_compare.py --chunk cXX --write
   --by U3-REPIN-C01-C02; each honest PASS (c01 frames 1-842, c02 813-1330,
   c03 1273-2218), 5 inputs, intended-differences ac13f071 = live.
   c01 pin is new chunk pin draft/u3/c01/compare.json (wins over unit pin).
2. Prep+redraw all three drafts step3/40%/samples1 through
   draft/render_chunk.sh, queued on blender.lock behind U3-GEN-C4
   (redraw.log; c03 07:45:49-07:54:22, c01 08:01:15-08:09:23,
   c02 08:09:32-08:14:39 UTC). Frames 281/154/296.
3. Re-recorded every-frame-compare (all PASS, 0 fails) and unit-gate
   (all PASS) beside each draft; draft-frames recorded by render_chunk.
   All bound fresh to the new manifests.

Proof: from PROJ `python3 work/u3-repin-c01-c02/verify.py` -> ALL OK
(verify.log): frame counts exact, draft-frames/every-frame-compare/
unit-gate PASS and manifest-fresh, pin intended hash = live, all chunks.

Limits: c02 film-checks still carries the old extra record
"every-frame-compare-c02" PASS bound to the superseded manifest (not a
required check name; required every-frame-compare is fresh). Delivered
copies in your_files/unit3-c2 untouched. Unit pin draft/u3/compare.json
still names the old intended hash; c01 chunk pin wins for c01, but any
future chunk without a chunk pin would refuse until the unit pin is
re-pinned. Assembly/delivery is Ravi's next step.
