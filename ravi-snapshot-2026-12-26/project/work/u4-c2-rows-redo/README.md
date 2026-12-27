# U4-C2-ROWS-REDO — NE-4 splice carries v3's events and the C2/C3 hold (REV-U4-C2-ROWS must-fix 1+2)

Scope: the NE-4 splice entries of `unit4-build/spec-c2-fill.json` only. Every other C2 row is byte-identical to the
reviewed U4-C2-ROWS fill (asserted by `redo_fill.py`, and by the rebuild diff below). spec/ untouched; no Blender.
Pre-redo fill, builder and check are backed up in `work/u4-c2-rows-redo/backup/` (SHA256SUMS beside them).

## What changed
- **Must-fix 1 (glow pulse on "it comes close")**: v3's baked pulse on the glow C6 Bounce colour of both boat lines
  (keys f1059–f1073, peak at f1064–f1066) is carried inside the splice, re-based on the word-timed plan
  (`work/u4-c2-rows-redo/ne4_carry.py`, rule in its docstring): value = plan + t·(v3 peak − plan), with t read from v3.
  Cutter (in focus there, same as v3): pulse keys equal v3's. Houseboat (in context colour there by the NE-4 plan):
  same timing and the same absolute peak, starting from the context colour. Event census (dense key runs inside
  f681–f1298 in the pinned baseline): only those glow C6 Bounce channels carry one.
- **Must-fix 2 (cutter colour leaking into C3)**: every cutter splice channel gets a CONSTANT key at f1298 (plan
  value, context) and a key at f1299 (the v3 value, focus), window widened to f681–f1299 so the merge stays
  rerunnable (applying twice = once, judged by part F). Houseboat channels needed no hold (plan ends in focus = v3).
- Source fix, not a patch: `work/u4-c2-rows/build_c2.py` NE-4 section calls the same `ne4_carry.carry`; a full rebuild
  to `work/u4-c2-rows-redo/rebuild-fill.json` gives entries identical to the stored fill (`rebuild_diff.log`, from `rebuild_diff.py`).

## Commands (cwd PROJ, heavy ones under `render-slot/cpulock --job U4-C2-ROWS-REDO -- nice -n 15`)
| step | command | log |
|---|---|---|
| rewrite NE-4 entries from the backup | `python3 work/u4-c2-rows-redo/redo_fill.py` | `work/u4-c2-rows-redo/redo_fill.log` |
| builder reproduces the fill | `bash -c "U4_C2_FILL_OUT=work/u4-c2-rows-redo/rebuild-fill.json python3 work/u4-c2-rows/build_c2.py"` | `work/u4-c2-rows-redo/rebuild.log` |
| diff the reproduction vs stored fill and backup | `python3 work/u4-c2-rows-redo/rebuild_diff.py` | `work/u4-c2-rows-redo/rebuild_diff.log` |
| per-frame check f1–f1962, every splice channel | `python3 work/u4-c2-rows-redo/check_splice_frames.py` | `work/u4-c2-rows-redo/check_splice.log` |
| known-bad plants + hostile shapes | `python3 work/u4-c2-rows-redo/probe_splice.py` | `work/u4-c2-rows-redo/probe_splice.log` |
| row proof incl. new NE-4-FRAMES row | `python3 work/u4-c2-rows/check_c2.py` | `work/u4-c2-rows/check.log` |
| check_c2 on pre-redo fill and reviewer plant | `python3 work/u4-c2-rows-redo/check_c2_knownbad.py` | `work/u4-c2-rows-redo/check_c2_knownbad.log` |
| original row probes after the check_c2 change | `python3 work/u4-c2-rows/probe_c2.py` | `work/u4-c2-rows/probes.log` |
| numbers in this README | `python3 work/u4-c2-rows-redo/facts_redo.py` | `work/u4-c2-rows-redo/facts.log` |

## The check (`check_splice_frames.py`, also run inside `check_c2.py` as row NE-4-FRAMES)
Kit evaluator (`kit/sparse_keys.eval_fcurve`) per frame, numpy diffs, about one minute. Baseline pinned:
`work/u4-spec-merge/spec-before/look.json` + v3 dump `look|mat|…` channels, never live spec/ as the baseline.
Parts: (A) C3 side equals the baseline for fill-on-baseline and fill-on-live; (B) fill-on-live equals live on every
frame outside C2 (C1 and C3 of the merge target unmoved); (C) C3 side equals the v3 dump; (D) every baseline event in
C2 carried (lerp factor equal to v3's, peak equal); (E) inside C2 off-event frames sit on the word-timed plan, incl.
from the last plan key to f1298 (catches stray keys like the reviewer's f1290 plant); (F) rerunnable merge.
Known-bads caught by name: the pre-redo fill (D on both glow channels, A/C on the cutter), the reviewer's
`P3-c3-hold.json` (E at the plant f1290 on cutter edge Body[0]; A on the other cutter channels), and on the redone
fill: the f1290 plant shape, a dropped f1299 hold key, a pulse peak scaled, pulse keys removed, the window left at
f1298 while keying f1299, a moved ramp key. Hostile shapes refuse by name (empty entries, no splice entries, null
window, select not in look.json, missing plan).

## Named limits
1. **C1 dependency (not a failure, reported as "C1 dep")**: applied to spec-before, which lacks rows-A's f680 key,
   the tablet splices reshape the segment from the last C1 key (houseboat tablet f523+, cutter tablet f568+).
   On the live spec (rows-A merged, the real merge target) part B shows no C1 frame moves. Consumer census: the
   only applier of this fill is `work/u4-c2-merge-prep/prep_c2.py` on live spec/ (with rows-A), so no real input
   applies it without the f680 key. Must-fix a/b/c absent: nothing the viewer sees changes on the merged spec.
   Disposition: dropped with this reason; the ordering is stated in the U4-C2-ROWS README Limit 1.
2. **Window f681–f1299 on the cutter entries**: the f1299 key sits one frame past C2 with the v3 value, so no C3
   frame changes (parts A and C). `rev-u4-c2-rows/rev_c2.py` flags any key past f1298 by design and also judges the
   C1 side against spec-before (it fails on rows-A's C1 changes, not on this fill); it was not re-run (17 min pure
   Python). REV-U4-C2-ROWS-REDO judges with its own check.
3. **Open question, owner U4-GEN-C2** (no U4-GEN-C3 job exists in the register yet; U4-GEN-C2 builds the f1298/f1299 join
   and its task names this row; it passes to U4-GEN-C3 once registered, and to Hadi with the watchable join): v3 keeps the cutter in focus through C3 (f1299–f1962). C3 is about
   the houseboat, so dimming the cutter there may be right. This redo does not decide it: the cutter steps back to
   v3's focus at f1299. That step lands exactly on the C2/C3 join; the C3 row decides whether it stays.
4. Houseboat pulse starts from the context colour (it is out of focus at f1059 by the NE-4 plan), so its early/late
   pulse frames differ from v3 by the declared colour change only; the peak is v3's.
5. Builder dry run (`kit/dryrun_build.py`) not re-run: the previous run on this spec stops at a pre-existing refusal
   before the look layer (U4-C2-ROWS Limit 4, owner U4-SPEC-MERGE); new keys use the kit's own enums (validated by
   `sparse_keys.validate_keys` inside `ne4_carry`).
