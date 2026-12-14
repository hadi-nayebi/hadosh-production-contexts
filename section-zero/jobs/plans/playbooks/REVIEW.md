# REVIEW / VERIFY: objective defect review of one commit → PASS / FAIL with evidence
Family: REVIEW. Output: verdict doc `VER-<J>` (Drive working/verify/). Commit on the job branch: the verdict + evidence
index (`plans/verify/VER-<J>.md`) on `muse/sz-jobs` (via jobcommit.py). RENDER-HEAVY (frames).

## Expected duration
Measured (CND-9, n=11 08:00–08:26): median **7:47** (3:39–16:38); on target. Outlier J0211 63:05 = verify + joint
re-gen + placer + 2 re-reviews of a stretch whose live base moved; delta/sync re-reviews 0:12–5:50.
CND-8, n=4 stretch reviews 06:23–07:26): median **35:46** (9:34–62:36) — lagging; J0187 62:36 and J0198 40:56
were one agent verifying + hand-merging two stretches in one root hold (overlapping rows), J0200 30:36 rendered a build's
never-checked frames and fixed 3 labels. CND-7: median 9:40 (n=7), pure delta/sync reviews 0:21–2:03.
Target 8–15 min per stretch: one stretch per review job; generators re-run on a fresh live branch instead of hand-merges.
Overruns are CPU load (4 validators in parallel: one run took 7:45) and lock waits, not checking.
Check JSON first (P099 rule), render only flagged spots. Log each check row.

## Scope (PIPELINE_LESSONS §3.6)
- **Per change** (one EXECUTE commit): owner's-eye check = the changed beats seen at 412×915 (warm PNG frames or the live
  player; never a review clip, Hadi 2026-12-13), as Hadi will see them, **plus** only the checks the change touches (e.g. a JSON-P job: sync + pulse rule; a label
  job: legibility over time; a motion job: motion f-by-f + rim) + validator + identity outside the range.
- **Full panel** (steps 3–10 all) once per finished unit (a whole stretch before it is called done).
- Grade against the professional reference / standard, never against our own previous version.
- Load `plans/knowledge/DENSITY.md` for any change that adds, moves or pulses visual elements: run the event census on the changed beats (0 beats with ≥5 new elements, 0 beats over 2 events/s, no pulse gap <0.5 s) and flag any whole-map reveal.
- Load `plans/knowledge/CLUTTER.md` for any change that adds labels or props to a frame: run the frame-elements census on the changed beats (0 beats with ≥9 elements, 0 beats with ≥7 text items) and check adjacent labels have ≥1 cap-height of clear space on the 412×915 screenshot.
- Load `plans/knowledge/SYNC.md` for any change that moves, adds or removes a pulse, cue or SFX: run the sync census on the changed beats (0 measured pulses outside −40..0 ms vs the waveform onset, 0 signals off the 0.10/0.15/0.20 shape, shutter click within ±33 ms of its flash) and flag any peak pair <0.5 s apart.
- Load `plans/knowledge/MOTION.md` for any change that moves a prop, label or the camera: run the motion census on the changed beats (0 position/angle tracks with interior smooth stops, 0 designed `linear` moves over 0.3 s, peak screen speed ≤6 px/frame, camera moves are the cut's only) and flag any move that stops dead at an interior key or any camera move the cut does not have.
- Load `plans/knowledge/LEGIBILITY.md` for any change that adds, moves or rewords text: run the legibility census on the changed beats (0 captions over 20 CPS, 0 labels over 3 words / 20 chars, 0 labels under 0.83 s on screen) and flag any rendered label cap under 27 px at 720p on the 412×915 screenshot.
- Load `plans/knowledge/MUSIC.md` for any change that moves the score, re-times audio or re-masters: run the music census (0 score edits off a bar line, duck attack ~40 ms / release 500–750 ms / hold ≥1 s, master −14 LUFS ±1, TP ≤ −1 dBTP). This film's 29.3 dB ducked gap is Hadi-approved (MUSIC.md) — do not flag it.
- Load `plans/knowledge/ATTENTION.md` for any change that adds, rewords or re-times attention narration, an attention visual, or the outro: run the attention census on the changed beats (0 beats with ≥4 narration sentences, 0 beats with ≥3 sentences + ≥2 new labels, 0 attention views with more than 1 head/layer or >8 tokens, 0 end-screen elements outside the last 5–20 s) and flag any card fired in the hook, mid-payoff or final 20 s.
- Load `plans/knowledge/TRANSITIONS.md` for any change that cuts, dissolves, fades or re-times a scene change: run the transitions census on the changed beats (0 beats >10 s without an internal camera/visual change, 0 ramps <0.33 s presented as dissolves, 0 fades to black outside a unit/act break, 0 boundaries with a cue <0.5 s on both sides) and flag any dissolve outside 0.5–2 s.
- Load `plans/knowledge/STORY.md` for any change that rewords narration, re-orders beats or re-times a unit: run the story census on the changed beats (0 units >6 min, 0 units whose first beat states no organizer, 0 named setups without a payoff beat, 0 payoff gaps outside 60–180 s without a reminder line) and flag any beat with 0 spoken signposts and no visual marker as a REVIEW item.
- A FAIL never blocks other work: write the failing items as the next fix instruction (same run). A verdict is a signal; if it
  is wrong, fix this playbook. Integration into the live branch still needs PASS (Hadi: only verified changes go live).

## You run the plan's verification list
Run exactly the PLAN's verification list for this change (+ validator + identity outside the range) and measure the plan's
effectiveness metric AFTER with the same command; record BEFORE and AFTER. A check you think is missing goes to PLAN as a
finding; do not improvise it into the verdict. Steps below are the methods those list rows refer to.

## Inputs
The staged change on `muse/sz-next` (stage_writer ledger entry), its instruction doc and execution log. The reviewer is never the executor.
Work from a copy of the current muse/sz-next files plus the job's changed files; never a fresh full download.

## Four checks every review runs first (CND-3: each one caught a defect the author's own checks missed)
A. **The label's promise, per item.** For any user-facing switch, mode, button or card, prove what the user gets in EACH
   state, item by item (e.g. per voice line: which file plays in mixed and in ravi mode, and whose voice it is). Three
   reviews passed P063 "Ravi only" while it still played Hadi on all 20 converted lines; Hadi caught it (05:05).
   Mechanism working ≠ feature working. Get the per-item answer by SIMULATING what the player resolves (run its
   pick logic, e.g. applyVoiceMode, over every clip in each mode), never from field presence: a clip with no `voices`
   plays its main file in every mode (J0191 found a "fix" whose premise was false; J0134 counted 19→0 this way).
B. **Combined state.** Load live root + EVERY pending stretch fragment together before PASS (asset/cue id collisions
   only show when stretches meet: J0124 found `label-speed` in b036+b041). Rebase/sync onto the latest live head first.
   List every layer whose time end is open (1e9) and render one frame after its stretch ends: a never-ending layer
   leaks under the next stretch the moment that stretch has a gap (B040 tray under B083, J0173; word-map at 557 s, J0182).
   Fastest way: a per-leaf visibility timeline (time × opacity × clocks) from the resolved scene
   (`plans/jobs/J0202-backward3/vis.py`) lists never-ending layers and slate blinks in one pass (J0202 found 6 layers).
C. **Clocks and onsets, re-measured.** Read which clock the voice clip is on first (film vs node, J0184). Node TRACK keys:
   node = film − 2.1333 s after 33.466 s. Signal `at` values (pulse/bounce) run on the global film clock G — never node
   time (J0179 wrote node times, all 5 pulses fired 2.133 s early; J0188 fixed). Re-measure every pulse against the
   waveform onset: first frame ≥ gap floor + 20 dB after the inter-word gap (a %-of-peak rise lands mid-/m/, 35 ms late,
   J0194); never whisper word starts (70–180 ms off, J0124/J0179). **A pulse is proven only by a before/peak frame pair
   that visibly differs at phone size** — timing right is not enough: on a dotted ball (sphereDots) the pulse scales each
   dot, not the ball, so +10% (2.4→2.64 px) was invisible; it needs ~1.5× dots + opacity lift (J0197: dark px
   11,026→23,230). Render the FIRST frame of each slate/edit/build boundary, not only mid-beat; leak sweeps use the same
   boundary frames (J0167 slates 2.13 s late, J0182 557 s leak).
D. **Moving outlines vs labels, and readability of the move.** Pixel-scan the label's own rows across ALL frames of the
   motion (hull + ring/halo), not just the extremes (J0133: hull 12 px into "Size"; J0145; J0184). A move must travel
   ≥30 px on a 412-px phone (~95 px at 720p) to read, and a highlight ring belongs on/concentric with the move's path,
   drawn in step with it (J0173: galleon loop 14×7 phone px swung out of its ring; fixed 32×13, J0184).
   Also run the two label-placement passes the stretch audits lack: **label vs arrow shafts** (`plans/jobs/J0187-v079/
   arrowchk.py`, 15/s) and **safe area** (label box inside 5 % title-safe, x 64–1216 / y 36–684 at 720p, and above the
   caption band y ≤ 634; STANDARDS). Two verify passes missed B079 tags cut by the top edge and a B082b label under the
   caption box; a phone check caught them (07:17–07:29, P141).

## Steps
1. Job start (`--family REVIEW --cat REVIEW`). Copy the staged files (muse/sz-next at the reviewed ledger entry) into /tmp/$J/wt.
2. Validator: `0 errors, 0 warnings`, smoothness 0. Copy the SUMMARY line. Run ONE validator at a time on this VM
   (1.5 CPU): four in parallel took 7:45 for one run and one was killed (J0204); check `pgrep -f validate_scene` first.
   Before any frame request: `pgrep -f render_runner` and the warm server must be up — a VM replacement (~06:36) left
   the async runner stopped and J0192's frames waited on nothing (start: `python3 tools/render_runner.py start`; P133).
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

## Lessons (edited in place, newest wins; condensed CND-7)
- Retiming a stretch to new takes: remap every key, not only the cues: offsets on changed beats by word-onset anchors,
  absolute space camera/point keys by the same old→new layout, then re-audit (cue-only retime left the camera still
  1.1 s and chips off-frame 13 frames, J0125). time_insert.py also adds holds to opening-only clocks; drop them when
  later cues assume the plain film lag.
- Prove "local = pushed" with `git hash-object` vs the GitHub contents sha; `gh.py GET` truncates at 20k chars and
  `get-file` fails over 1 MB (use the blobs API) (J0112, J0136).
- JSON still detectors miss pulses, views pose and space3d `spaces` cameras: confirm every flagged hold with 2–3 frame
  diffs (mean≈0 = real still) before filing (J0173: B041–045 "stills" were a moving camera). Clock claims (node vs film)
  are settled by one frame pair, not by cue arithmetic (J0173 disproved P124's 2.133 s claim this way).
- Reusable checkers beat re-writing: slates/tree `plans/jobs/J0132-p110/review_d/check.py`, camera
  `plans/jobs/J0125-p086v082/audit2.py` (after a time insert, patch its sampling start to the film clock, J0128).
- Tool reviews: re-run the author's scratch-branch tests plus one pure-function test of your own (J0176 7/7 dedupe).
- After integrate, `refresh_wt.py` updates changed files but does NOT delete files removed on live (J0204 deleted 6
  slate PNGs by hand): list `git ls-tree` live vs wt and remove extras until P134 lands.
- `pipeline/wt` is not always clean live: hash-object it against the base AND current live trees before diffing
  (J0186: it held live 21f1423 + an unpushed P122 edit in a file the reviewed commit also touched). Name the overlap in
  the verdict so the integrator 3-way merges instead of copying files. Audio reviews: own stems (stem.py/voicesim.py)
  on 48 kHz, joins vs score-downbeat p90, ebur128 on 32-bit files scaled −12 dB (pre-limiter peaks exceed 0 dBFS).
- A voice line whose only take is `previous`: adding `voices.ravi` changes the MIXED pick too, so move the clip asset
  with it or flag it (J0134).
- Pulses on space3d prims (J0211): an arrow with pivot 'tip' scales only its HEAD and a dots prim scales the dot size, so gain×amount 0.05–0.1 is invisible at phone size; needs ≥ +40% (gain 4–5 at amount 0.1). Re-measure every pulse onset on the take (spectrogram, stressed syllable), never trust words.json alone.
- Label-offset fixes: diff live vs after with the SAME audit (sorted label/arrow pair list) — proves pairs removed and none added in one line (J0233); reviewer-suggested offsets still go through the audit (both J0222 suggestions failed it).
- Label placement vs arrows/safe area: run a grid-search placer over the label's visible window (J0211 plans/jobs/J0211-v082/placer.py) instead of hand offsets; residual hits mean the camera/timing or an ink-tag backing must change (generic param version for any stretch generator with off_* params: plans/jobs/J0230-v083/placer.py; J0230 cut B094e–j arrow hits 750→88, safe 320→13). A stretch built off-live never merges while a time insert holds root: its fragment is not in the insert's worktree and would land unshifted — PASS, write RESUME (regen with shifted end_t), merge after (J0230). Warm fast lane: when the warm scene load is >60 s, 10 frames/call gets killed at 120 s — use 5.
- Label boxes vs arrow SHAFTS: now Check D (J0187). When a fix moves a label that the next stretch continues (J0177 reads
  P079's tr-tag), apply the same offset in the next stretch's fragment AND its generator params, or the join jumps (J0198:
  225 px at 613.0 → 0).
- A paused picture at a slate beat's exact start shows the bare room: the card fades in from the beat start (by design of
  `gen_slates.py`, not a player bug; J0199). Check paused slate frames at start + 0.4 s; the blink between cards is P136.
- Stretches built away from live (Noema): before anything else, check node `time` values against the slate they
  replace (slate node = film − 2.1333) and render the first 2 s of the stretch with slates dropped. J0220: P071 keyed
  nodes on film time (all 2.13 s late) and had no opaque background, so the old tray showed through all 5 beats; the
  slate plate had hidden both.
- Player/tool reviews: test every background or late path in both orders, e.g. a late sound file arriving before Play and
  during playback (J0208 `rev_J0208_lateplay.py` proved the mid-play restart the author's test never reached).

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "REVIEW: ..." --deliverable <Drive link>` (COMMON §5).

- Load `plans/knowledge/SPACE3D.md` for any 3D/void beat: run `plans/knowledge/obs/space3d_census.py` — 3D only for true 3D data, 13 arrows/5–8 labels, rays ≥10 px / axes ≥4 px / leaders ≥4 px at 720p, ≥2 depth cues, 0 labelled things occluded, FOV stated in JSON.
- Load `plans/knowledge/NARRATION.md` for any narration/audio beat: run `plans/knowledge/obs/narration_census.py` — running 110–140 wpm over ≥30 s (flag >170), speech 140–170 wpm, voice 4.8–5.4 syl/s, density ≤75%, new term ≤140 + ≥0.6 s pause.

## NOVELTY GATE (FIX-2155-6, Hadi 21:52 "are we faking it"; SPOTCHECK-2155: 20/20 rows true, but restated-report rows and copies of rows already in the file were scored effective)
Before `effective: yes`, check each counted row: does it add a NEW measurement, quote or source fact not already in the beat file before this job (grep the file's earlier lines)? Rows that restate the job's own report/log ("re-read verbatim", "gap CLOSED", one-line done notes) or copy another family's row (CLK repeating AUD times) count as duplicates. effective = yes only if ≥1 new fact closes a named gap; write `new_facts: N` and `duplicates: N` in the review block.

## TOOL-VISIBLE OUTCOME GATE (FIXR-2155-6, 2026-12-13; supersedes novelty-only yes)
Novelty is necessary, never sufficient: the novelty fields were present in 62/62 review blocks while
reviewed-effective ran 97% against 12% of jobs moving a requirement row — the verdict did not discriminate.
`effective: yes` now ALSO requires ≥1 tool-visible outcome, cited in the review block as
`outcome: <kind> <evidence a tool can re-check>`:
1. **Requirement row moved** — a named gap/requirement line in a beat file changes open→closed citing an
   outside source, with before→after counts quoted (completeness_beats.jsonl / open_gap_lines). A bare
   `gaps_closed: N` field, a token/stamp grep, or closing a gap in a manifesto/lesson/report file is not
   a requirement row moved. A newly opened gap offsetting the count is named, not hidden.
2. **Staging commit landed** — a stage_writer `_landed` receipt / ledger entry naming the job with
   spool sha ≠ base sha (an enqueue id or exit 0 alone is not landed; json_writes ≥1 credited).
3. **ALT row created** (TX/ALT work) — the created ALT row id, existing as a file.
4. **Measured pace in band** (TX/audio wording) — the take's measured pace in syl/s inside 4.8–5.4,
   with the measurement named; a join/pause duration is not a pace.
No outcome of these kinds → `effective: no` with the cause named, and an `-R` redo row minted in the
same step (never a silent yes, never a family exception invented by the reviewer: a family that cannot
produce one of these outcomes is scored no under this gate until HQ writes it a named outcome kind here).
Correctness (ok/wrong counts) is still scored separately — a job can be correct and still effective:no.
Check (rolling, by family): reviewed-effective % and moved-a-row % within 30 points of each other, or
every point of the gap explained by a named family outcome above. Re-review evidence: FIXR-2155-6
sampled 10 random effective:yes rows updated 21:14–22:14 EST 2026-12-13 (seed 5424, pool 22); 8/10 flip
to no under this gate (plans/context/reports/FIXR-2155-6.md).
- Load `plans/knowledge/COLOUR.md` for any colour/emphasis beat: run `plans/knowledge/obs/colour_census.py` — categorical ≤6 target/≤8 hard per frame, 1 accent hue, colour never alone (2nd cue or lightness ≥3:1), meaningful graphics ≥3:1 vs bg, dim opacity 0.25–0.45 with 1 highlighted group, palette values in JSON.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: lock/merge-into-live procedure for reviewers (integration is Ravi's live push; staging is stage_writer) → deleted
- 2026-12-12 SWEEP-0135-B: removed: (continuation of the lock/merge procedure) → kept only the check rule
- 2026-12-12 SWEEP-0135-B: removed: review input on per-stretch branch → sz-next ledger entry
- 2026-12-12 SWEEP-0135-B: removed: base = live → base = sz-next
- 2026-12-12 SWEEP-0135-B: removed: worktree on per-stretch branch → copy from sz-next
- 2026-12-12 SWEEP-0135-B: removed: hand-merge-into-live lesson (superseded by stage_writer + Ravi's live push) → deleted
- 2026-12-12 SWEEP-0135-B: removed: branch-behind-live hand-merge stopgaps (stretch branches retired) → deleted
