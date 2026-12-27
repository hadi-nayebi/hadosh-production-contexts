# REV-U3-COMPARE-HARDEN review

Verdict: **shortcut** — 3 must-fix, all silent-PASS / refusal-by-name holes in the
hardening itself, found by reviewer plants (`plants.py` / `plants.log`, live compare
code, synthetic dumps). Lesson written into worker_build Lessons same hour.

## Must-fix (redo scope is exactly this)

1. **Sign absent in GEN PASSes.** `sign-absent-gen`: workshop-sign-linked entry
   (presence_difference, span 1-10), sign drawn in neither side (v6 scale-hidden,
   GEN dropped) → rc 0 PASS, sign judged 0 frames. Presence is equal (both
   not-drawn) so sign-place never runs. Breaks Hadi's rule that the LANGUAGE
   MODELS sign never disappears (b) and feeds a false PASS to delivery (c).
   The entry proof says "drawn in GEN every frame at the back of the workshop";
   judge exactly that: every sign object drawn in GEN on every frame of the
   entry span, y > 3.5. Live film is fine (sign judged 7578/4662/8514/7380/
   5157/5877 in c01–c06 proofs) — the check, not the picture, is wrong.
2. **judge + presence_difference exempts judge presence.**
   `judge-plus-presence-diff`: time-shift judge entry also declaring
   presence_difference, object dropped a frame inside the span → PASS.
   presence_judged + presence_difference contradiction is refused by name;
   judge + presence_difference is not, and the covered-presence test does not
   exclude judge frames. Silent exemption (c), the class this job closes.
   Refuse the combination by name in validate_decl (or never cover presence
   on a judge frame).
3. **removed_v6 / must_not_draw_gen shapes unvalidated.**
   `must-not-draw-string`: must_not_draw_gen='Box' with Box drawn → PASS
   (string iterated as characters B/o/x, none drawn). `removed-v6-int`:
   removed_v6=123 → TypeError traceback, no FAIL proof, against the claim
   "malformed declaration input writes a FAIL proof, never a traceback".
   Story-order removal declarations are declaration fields the judge reads;
   validate both as lists of names in validate_decl, refused by name (c).

## Critical list covered (rest right way)

- Known-bad first stands: probes-before 13 silent PASS/judged-nothing of 22;
  derived re-run `python3 work/u3-compare-harden/probes.py` from PROJ diff-empty
  vs probes-after.log (`probes-rerun.log`); every silent PASS now FAILs by name,
  honest/presence-difference/judge-ok/look-honest/sign-place-ok PASS,
  empty-objects entry named in declared_unjudged.
- Declaration shape (fields validated): empty/string replaced_by, objects
  string, garbage/reversed span, duplicate id, presence flag string,
  judge unknown kind / no objects / shift bool / float / zero, differences
  dict — all refused by name (builder probes + reviewer plants).
- Presence: plain entry no longer exempts, presence_judged drop FAILs,
  leader-rig-ends gains presence_judged (diff vs pre/ confined to that +
  sign presence_difference/proof/known_bad text; no objects/spans changed),
  GEN-only undeclared FAILs, sign y<=3.5 FAILs sign-place, sign span partial
  FAILs presence outside span.
- Judge time-shift: correct shift PASS, wrong shift FAIL matrix, unknown
  kinds refused by name (face-camera/scale-warp named limit, owner = job
  that builds each change).
- Camera lens/sensor/shift from dump channels judged equal, own-lens
  projection; lens 35→50 FAILs camera-lens.
- Channels/look: shared change/NaN FAIL, one-sided undeclared FAIL,
  look change FAIL; census re-run under cpulock diff-empty vs census.log
  (847 look params mapped, shared 352/chunk diffs 0, all-NaN
  193/193/181/0/0/0, partial 0, finite diffs 0).
- Empty-objects entries named not filled: live c01–c06 compare-proofs
  declared_unjudged.entries = emphasis-on-word, exit-shrink-14f,
  text-face-constraint; all PASS, sign/leader/channel/look/lens judged
  counts as in rerecord.log.
- Pins bound to live inputs: unit + c01–c06 compare.json, 6 inputs each
  (look.json now pinned), pinned_by U3-COMPARE-HARDEN, every input SHA
  re-hashed live, stale [] (`pins.log`). Not re-pinned by reviewer.
- Delivered files frozen: joined film SHA-256 e34c02b5… unchanged, mtime
  before this job; no Blender/draft/delivery touched.
- Named limits accepted on rule-12 evidence, not re-archived: sz_fade and
  unmapped look counted in declared_unjudged (live proofs show the counts),
  judge kinds refused until built, channel tol 1e-4 with live bit-identical
  (boundary plant 0.5001 FAILs — float32 diff exceeds tol; strictens only).

## Archive

1 row, dropped: one-sided channel of a declared owner PASSes uncounted
(`channel-one-sided-declared-owner` plant). Builder claim scoped the FAIL to
undeclared owners; declared construction channels are the entry's declared
difference and shared channels are judged regardless. No live must-fix
a/b/c shown; counting it in declared_unjudged is a between-units nicety,
not this redo.
