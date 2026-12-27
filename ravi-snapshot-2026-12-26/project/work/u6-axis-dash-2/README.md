# U6-AXIS-DASH-2 — REV-U6-AXIS-DASH 2 must-fixes (dashes untouched)

1. Intended differences now in compare's vocabulary
   (`unit6-build/spec/intended-differences.json`, prose MF13 row replaced):
   60 per-piece `Axis j i` entries kind `removed_v6/must_not_draw_gen` +
   3 `Axis dash | axis-j` entries kind `gen_only` (new compare vocabulary in
   `unit6-build/compare_u6.py`: GEN may draw in span, FAIL outside span or if
   ref draws it in span; judged counter `gen_only_declared`).
   Span correction vs review wording, from the consumer: gen_only lines keep
   per-axis visible spans (340-699 / 349-699 / 359-699), but removed pieces
   span the full GEN film [1,2323] — ref pres=1 all 2346 v5g frames with
   alpha 0 outside the visible run, compare drawn = pres+scale (alpha
   ignored), and GEN drops the pieces entirely; per-axis visible spans FAIL
   the pieces at GEN 1-339/700+ (probe first run). Fill mirror
   (`spec-pending/u6-axis-dash-fill.json` intended_difference.entries) and
   `work/u6-axis-dash/extract_axis_dash.py` emit the same entries.
   Conflict handling: compare_u6.py mtime/hash checked before editing
   (21:25:55 UTC, sha256 99b5c24b…, unchanged since read; U6-COMPARE-CAM
   camera judging untouched), 5 exact-string edits with hash assert in the
   edit script; file unchanged after (21:29:20 UTC = this job's edit).
2. `unit3-build/check_screen_floors.py` LINE_PATTERNS += `^Axis dash \| `
   (line, not EXCLUDED); classify assert added to test_screen_floors.py.
3. TODO-FILL merge row now says drop the 60 layout.json Axis pieces
   (fill replaces list), owner U6-GEN-C1 unchanged.

Probe `probe.py` (probe.log, all PASS): live entries PASS synthetic compare
GEN 1-8 and 340-380 (removed_declared 60, gen_only_declared 3); plant remove
'Axis 1 -3' entry -> FAIL drawn-in-ref-not-in-gen by name only; plant remove
'Axis dash | axis-2' entry -> FAIL drawn-in-gen-not-in-ref by name only;
plant dash drawn 340-358 before its span -> FAIL by name; classify/scope
line x3; table builder line row; width judged: 1.553px passes, 1.244px
FAILs 1.5px floor by name.
Reruns PASS: compare_u6 --selftest, test_screen_floors ALL PASS,
dryrun unit6-build/spec --range 1-702 PASS, kit/test_arrow_layer 176/176.
No Blender. GN proof still owed U6-GEN-C1 (unchanged).
