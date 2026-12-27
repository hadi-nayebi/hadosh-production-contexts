# REV-U4-PHOTO-C2-REDO — verdict: shortcut

Rerun (cpulock --job REV-U4-PHOTO-C2-REDO): proof.py rc0 (identical to
proof.log except temp-dir path in 2 retime path lines), pixel_check
--selftest rc0 identical. No Blender; live spec sha
d3fdb55f046403a1aff3e3e3f6120910283d403e227da6b640db88e36f9812db
unchanged. Census rev-redo-census.log: 1 live photo-apply record,
0 keys outside RECORD_KEYS; unseen plant kind 'Draft' refused by name
in hash_check.

## Covered, right (must-fixes 1-3 of REV-U4-PHOTO-C2)
1. Order chain verified against kit/photo_apply.py: manifest binds
   blend_before; draft apply on whole blend, final apply on fresh copy
   of named pristine preapply blend (sha = manifest sha) accepts,
   applied/retimed sha refuses stale (proof plants). Retimed chain is
   mandatory exact hash_check (src = record after, dst sha, frame map
   750->741 derived from real retime pauses) + mandatory retimed
   pixel repeat; photo_apply check on retimed explicitly not run.
2. ZNCC calibrated on real U3 applied still: corr 0.865 vs exposure,
   -0.072 vs wrong picture, flips <=0.603, floor 0.70/margin 0.10.
   Reviewer synthetic 0.993 vs 0.771 PASS, reverse FAIL, degenerate
   FAIL. My plants: gamma-shaded correct PASS (0.985 vs 0.768);
   old-showing FAIL at shifts 2/4/8/12px; NaN quad, bool frame,
   list record, bool bbox all refused by name. Quad derived from
   dump + extraction record, UV orientation asserted at extraction.
3. extract_old_packed.py + hash_check.py exact runnable; absent
   manifest/image/old-packed refused by name (proof plants).

## Off-frame quad claim: TRUE, whole span
Independent derivation on GEN C2 dump: print quad outside 512x288 at
f708 (tiny, y~447), f730/750/770 (TL 99.5,419.5 BR 228.9,480.2),
f791 (tiny, y~447). Draft stills f0700/f0742/f0781 (retimed) show no
print. Prep correctly refuses; whole-unit build must place the print
in frame. No live job names this — Ravi to register an owner job
(not a redo defect: outside prep boundary, builder flagged it).

## MUST-FIX (c: hash_check is the mandatory hole-closure; wrong PASS
feeds the whole-unit build)
hash_check.py silently skips whole check groups on wrong-type JSON:
`if isinstance(manifest, dict)` / `old_rec` / `report` guards with no
else FAIL. Reviewer plants (temp root, cpulock): manifest = [] with
record sha matching -> rc0 PASS (capture/blend/resolution unjudged);
old-packed.json = [] -> rc0 PASS (single-file corruption, its sha is
bound nowhere; old-image binding gone); old_image name missing on
both sides -> rc0 PASS. Same shape: retime report = [] skips
src/dst/curve/frame-map checks. Fix: non-dict manifest/old-record/
retime-report and missing old_image name FAIL by name; add these
plants to proof.py. Redo scope is exactly this.

## Archive
- Pixel margin false-fails a correct print when old packed is very
  similar (shift <=4px equivalent: margin +0.020/+0.069 < 0.10);
  fails closed, never false-passes. Quad +3px shift drops real U3
  corr 0.865->0.617 FAIL: derivation accuracy is load-bearing.
  Disposition: lesson folded into worker_build photo line.
- hash_check --pristine-blend optional (omitting it skips pristine
  check); README steps always pass it. Disposition: dropped, exact
  steps are the consumer contract.
