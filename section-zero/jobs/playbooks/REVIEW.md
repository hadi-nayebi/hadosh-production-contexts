# REVIEW / VERIFY: objective defect review of one commit → PASS / FAIL with evidence
Family: REVIEW. Output: verdict doc `VER-<J>` (Drive working/verify/). Commit on the job branch: the verdict + evidence
index (`plans/verify/VER-<J>.md`) on `muse/sz-plans`. RENDER-HEAVY (frames).

## Expected duration
Measured (CND-3, n=14 REVIEW jobs 04:14–05:27): single-change review median **2:52** (p25 1:34, p75 8:26). Stretch
review + sync + integrate: **19:34 / 31:08** (n=2) against an 8–15 min target; the overrun was render-queue load and
root merge conflicts, not checking. Check JSON first (P099 rule), render only flagged spots. Log each check row.

## Scope (PIPELINE_LESSONS §3.6)
- **Per change** (one EXECUTE commit): owner's-eye check = the changed beats rendered and played at 412×915 (proxy or live
  player), as Hadi will see them, **plus** only the checks the change touches (e.g. a JSON-P job: sync + pulse rule; a label
  job: legibility over time; a motion job: motion f-by-f + rim) + validator + identity outside the range.
- **Full panel** (steps 3–10 all) once per finished unit (a whole stretch before it is called done).
- Grade against the professional reference / standard, never against our own previous version.
- A FAIL never blocks other work: write the failing items as the next fix instruction (same run). A verdict is a signal; if it
  is wrong, fix this playbook. Integration into the live branch still needs PASS (Hadi: only verified changes go live).

## You run the plan's verification list
Run exactly the PLAN's verification list for this change (+ validator + identity outside the range) and measure the plan's
effectiveness metric AFTER with the same command; record BEFORE and AFTER. A check you think is missing goes to PLAN as a
finding; do not improvise it into the verdict. Steps below are the methods those list rows refer to.

## Inputs
The commit sha on `muse/sz-<stretch>`, its instruction doc and execution log. The reviewer is never the executor.
Work from a copy of `pipeline/wt` (= live) plus the branch's changed files; never a fresh full download.

## Four checks every review runs first (CND-3: each one caught a defect the author's own checks missed)
A. **The label's promise, per item.** For any user-facing switch, mode, button or card, prove what the user gets in EACH
   state, item by item (e.g. per voice line: which file plays in mixed and in ravi mode, and whose voice it is). Three
   reviews passed P063 "Ravi only" while it still played Hadi on all 20 converted lines; Hadi caught it (05:05).
   Mechanism working ≠ feature working.
B. **Combined state.** Load live root + EVERY pending stretch fragment together before PASS (asset/cue id collisions
   only show when stretches meet: J0124 found `label-speed` in b036+b041). Rebase/sync onto the latest live head first.
C. **Clocks and onsets, re-measured.** Convert word/film times to the node clock (node = film − 2.1333 s after 33.466 s)
   before judging any key; re-measure every pulse against the waveform onset (energy rise / fricative ZCR), never
   whisper word starts (up to 150 ms off, J0124).
   Render a frame at the FIRST frame of each new slate/edit boundary, not only mid-beat (J0167).
D. **Moving outlines vs labels** at both extremes of every motion, measured in the label's own rows (J0133: hull swung
   12 px into "Size"; J0145).

## Steps
1. Job start (`--family REVIEW --cat REVIEW`). `sz_job.py worktree muse/sz-<stretch> /tmp/$J/wt` (at the commit).
2. Validator: `0 errors, 0 warnings`, smoothness 0. Copy the SUMMARY line.
3. Motion, frame by frame: 30 fps frames of every changed range (`RENDER_LANE=fast RENDER_FRAMES=<n> tools/render_slot.sh $PY ~/workspace/section-zero/polish/tools/warm_png.py <root> - --only f0,...,f1 --png-dir` — warm, md5-identical to capture2; >40 frames: split calls, DISPATCH §3),
   **as JPEG or half-size frames** (CND-1: 1,400 full-size PNGs took 38 min and ~2 GB on this VM); full-size PNG only for the
   few frames that need an exact md5 identity match (step 9). Delete full-size frames after the verdict; keep sheets/crops.
   Contact sheets (≤ 24 frames/sheet). For every moving object: centroid track vs its surface (locked), arcs smooth,
   no one-frame pops (opacity/brightness step > 0.25 in one frame), no back-steps.
4. Rim crossings: objects exiting the tray never slide over the rim (check masks at the rim line).
5. Label legibility over time: for every text/label on screen in the range, sample each 0.5 s; contrast vs its local
   background ≥ 4.5:1 (WCAG) and no fade below that while the narration refers to it; grade keys included.
6. Sync: pulses peak within 45 ms of the stressed onset (JSON-P table); voice clips aligned to the beat text; shutter only
   at photo moments.
7. Pulse rule: one per spoken mention, ≥ 0.5 s apart, never two objects at once, none decorative.
8. Material progression: 1D = die-cut stickers, 2D = 3D objects, lift = refined 3D, inside the computer = alternating forms.
9. Identity outside the change (known player nondeterminism, measured 22:40 by 718cb489: the same monolith rendered twice
   gives 5 of 105 frames ≥ 223.4 s that differ by ≤ 8/255 in a 168×95 px box around the word-map halos, depending on render
   history; audio renders differ by ≤ 1.8e-7 (−135 dBFS) inside the score crossfades. So: compare against TWO baseline
   renders, and treat a frame as changed only if it differs from both; treat audio as identical below −120 dBFS.
   An OBSERVE job should find the cause; the player should be deterministic.)
   Identity outside the change: frames at every beat boundary outside the changed range md5-equal to the integration head.
10. Audio: `--audio-only` of the changed range; listen; no ghost words, no clicks.
11. Upload evidence (sheets, crops, clip) to Drive working/verify/<J>/; verdict doc with the checks table and links.
12. **PASS** only if every check passes. FAIL → list each failing item as an instruction for a fix job (it goes back to
    the same stretch owner). Story-leading observations go in a separate "for Hadi" list and never block PASS.
13. `sz_job.py job end $J --status pass|fail --commit <reviewed sha> --deliverable <verdict link>` (status lowercase;
    the integrator requires the reviewed sha in the commit column). `--effective` is the change's BEFORE→AFTER metric
    you measured (e.g. "galleon edge 1086→1061 px"); bare "n/a" is not allowed for a PASS (5 of 14 reviews logged
    "n/a", so nobody could tell whether the change helped).

## Worked example (real)
v16 check (5339e98b): renders 38–134 + identity 0–37/123.5–145 + 30 fps motion of 5 clips + sheets; live player 412×915
(149 s load, 1629 assets, 0 failed) + 14 screenshots. Gap it missed: faded axis labels at B030 (caught by Hadi) → step 5
is now mandatory.

## Lessons (edited in place, newest wins; condensed CND-3)
- Root sync 409 → 2-parent merge commit = live tree + stretch files + live root with only that stretch's `$include`
  lines added (`plans/jobs/J0131-v036/syncmerge.py`); the diff must show only the includes.
- Prove "local = pushed" with `git hash-object` vs the GitHub contents sha; `gh.py GET` truncates at 20k chars and
  `get-file` fails over 1 MB (use the blobs API) (J0112, J0136).
- A voice line whose only take is `previous`: adding `voices.ravi` changes the MIXED pick too, so move the clip asset
  with it or flag it (J0134).

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "REVIEW: ..." --deliverable <Drive link>` (COMMON §5).
