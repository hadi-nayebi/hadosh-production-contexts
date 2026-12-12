# PLAN: observation or stretch (4–6 beats, one talking point) → instruction doc + execution list
Family: PLAN. Output: `PLN-<n>` (Drive working/plan/, mirror `plans/plan/`), one commit via jobcommit.py on `muse/sz-jobs` (BRANCHES-2025: sz-plans retired). Light.

## Expected duration
Planning rows are logged as PLAN/RES by the planning coordinator (42e986f8); no median yet. Stretch plans are iterated
≥ 2× against STANDARDS.md plus a cross-plan review (AGENTS 21:38).

## Steps
1. Job start (`--family PLAN --cat PLAN`). Read the upstream (observation or stretch brief `plans/BRIEF.md`,
   `plans/CONTEXT.md`, `plans/STANDARDS.md`), ChatGPT's version of the stretch, Hadi's decisions (DECISIONS.md).
   Load `plans/knowledge/PACING.md`: state the between-line gaps for the stretch (0.6–1.2 s, target 0.8–1.0 s; 1.5–2 s at unit boundaries) and use the gap census as the effectiveness metric where pacing is in scope.
   Load `plans/knowledge/DENSITY.md`: run the event census (`plans/knowledge/obs/events_census.py`) on the stretch's beats and state the count per beat — 0 beats with ≥5 new elements, 0 beats over 2 events/s; a beat over the cap is a defect in the plan, fixed by staggering arrivals ≥0.5 s apart or splitting the beat.
   Load `plans/knowledge/SYNC.md`: run the sync census (`plans/knowledge/obs/sync_census.py`) on the stretch's beats — 0 measured pulses outside −40..0 ms vs the waveform onset, 0 signals off the 0.10/0.15/0.20 shape, 0 peak pairs <0.5 s apart; a pulse outside the window is a defect in the plan.
   Load `plans/knowledge/CLUTTER.md`: run the frame-elements census (`plans/knowledge/obs/frame_elements_census.py`) on the stretch's beats and state the total per frame — 0 beats with ≥9 elements, 0 beats with ≥7 text items; a frame over 8 chunks is fixed by grouping into one chunk, staggering arrivals into groups of ≤4, or removing the element (never by shrinking labels below the 34 px floor).
   Load `plans/knowledge/MOTION.md`: run the motion census (`plans/knowledge/obs/motion_census.py`) on the stretch's beats and state the result — 0 position/angle tracks with interior smooth stops (multi-key moves use `{"interp":"spline"}`), 0 designed `linear` moves over 0.3 s, peak screen speed ≤6 px/frame on every move, camera moves are the cut's only; a move breaking these is a defect in the plan.
   Load `plans/knowledge/LEGIBILITY.md`: run the legibility census (`plans/knowledge/obs/legibility_census.py`) on the stretch's beats and state the result — 0 captions over 20 CPS (target ≤17), 0 labels over 3 words / 20 chars, 0 labels under 0.83 s on screen, every rendered label cap ≥34 px at 720p (27 px hard floor); a beat breaking these is a defect in the plan, fixed by splitting the caption, shortening the label, or re-laying out — never by shrinking labels below the 34 px floor.
   Load `plans/knowledge/MUSIC.md`: run the music census (`plans/knowledge/obs/music_census.py`) and state the result — ducked music 10–14 LU under the voice (this film: 29.3 dB, Hadi-approved — do not flag), duck attack ~40 ms / release 500–750 ms / hold ≥1 s, 0 score edits off a bar line, master −14 LUFS ±1 / TP ≤ −1 dBTP; a plan that re-times beats must re-run `tools/music_fill.py` so the edits stay generated on bar lines.
   Load `plans/knowledge/ATTENTION.md`: run the attention census (`plans/knowledge/obs/attention_census.py`) on the stretch's beats and state the result — 0 beats with ≥4 narration sentences, 0 beats with ≥3 sentences + ≥2 new labels, 0 beats with >2 new labels; for attention/outro beats state the view (1 head + 1 layer, ≤8 tokens, row weights sum to 1), the end-screen window (last 5–20 s, target 15 s, 2 elements, clean plate, voice through the first 10 s) and every card's firing time vs its spoken mention (within 5 s, never in the hook, mid-payoff or final 20 s); a beat breaking these is a defect in the plan.
   Load `plans/knowledge/TRANSITIONS.md`: run the transitions census (`plans/knowledge/obs/transitions_census.py`) on the stretch's beats and state the result — 0 beats >10 s without an internal camera/visual change, 0 opacity ramps <0.33 s presented as dissolves (dissolve band 0.5–2 s), 0 fades to black outside a unit/act break, 0 boundaries with a cue <0.5 s on both sides; a beat breaking these is a defect in the plan.
   Load `plans/knowledge/STORY.md`: run the story census (`plans/knowledge/obs/story_census.py`) on the stretch's beats and state the result — 0 units >6 min, the hook inside 30 s, each unit's first beat states its organizer (≤1 sentence), every setup the plan names has a payoff beat with a 60–180 s gap, ≥1 recap beat per unit; name the setups, payoff beats and recap beats in the plan itself — a setup with no payoff beat is a defect in the plan.
1a. **Clock check (CND-1):** for every node you will time, find which clock it runs on (film, camera `push`, warp
   `table-top`/`computer-front`, teaching clock, or the node's own local clock) and convert voice-time onsets into THAT clock
   New or reworded narration: write each line by `plans/knowledge/VOICE_FAL.md` (target s, stress note, per-line settings) — fal only after Hadi approves the text; until then plan with Ravi-TTS placeholders.
   before writing a time. Example: the B035 word map runs 2.133 s behind film; B035 pulse times written in film time missed.
1b. **Baked-asset check (CND-1):** before deciding to remove or change any prop/motion, list the later pre-rendered assets
   (stills, frame sequences, video clips) that already contain it. If one does, the plan must re-render that asset in the same
   run or keep the prop as one clean motion; never remove it in JSON while it stays baked downstream. Example: B021 3D frames
   contain the register/keeper/ribbon/atlas, so B019–020 removals had to wait for a B021 re-render.
2. Write the instruction doc (COMMON §4 PLAN template). Split every change into execution-list rows, one job category
   each (this folder's playbooks), naming the fragment/asset each row OWNS. Rows that touch the same fragment are
   sequential (depends-on), rows on different fragments run in parallel. Shared assets: exactly one row makes them.
2a. **Effectiveness metric**: the before/after numbers that prove the observation is resolved (metric, command, BEFORE
   measured now, target AFTER). No plan without one.
2c. **Verification list**: the checks VERIFY will run (method, pass condition, evidence). EXECUTE and VERIFY only run your lists.
2b. Write each row's **success check now, before execution** (what VERIFY looks at, on the rendered thing at 412×915, in motion).
3. Decide minor/standard choices yourself from STANDARDS.md (cite the clause); they auto-run. Only story-leading-edge choices
   (ending, text calculator, Attention, Prediction, wording/story) become proposals for Hadi.
4. Review criteria for VERIFY (which checks matter most here).
5. Iterate (≥ 2 passes against STANDARDS.md), write `plans/plan/PLN-<n>.md`, upload, commit, add one pending row
   plans/jobs/ctx/<row>.md per execution-list row, each naming its target file, measurable change and playbook
   (EMPTY-JOB GATE).

## Deviations
An EXECUTE job that cannot follow a row writes why in its log and stops that row; the planner amends the doc (revision
PLN-n.r2, old → new row) the same run, then the row continues.

## Worked example
`plans/` B021–025 v1 by 388d4c1e (planning coordinator 42e986f8): plan compared with ChatGPT's version and STANDARDS.md.

## Lessons (edited in place, newest wins)
- Colours cited from ChatGPT code name their library: cv2 tuples are BGR (flip to RGB), PIL/ImageDraw tuples are already RGB (never flip). PLN-B044-047-v2 flipped PIL strip colours (rust (149,70,32) written as (32,70,149)) — REVIEW-PLAN-VERT-B044-B047-RW 19:20.
- A row with >4 keyed items (or >1 gesture group) does not fit 5 min — split it at plan time.

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "PLAN: ..." --deliverable <Drive link>` (COMMON §5).

- Load `plans/knowledge/SPACE3D.md` for any 3D/void beat: run `plans/knowledge/obs/space3d_census.py` — 3D only for true 3D data, 13 arrows/5–8 labels, rays ≥10 px / axes ≥4 px / leaders ≥4 px at 720p, ≥2 depth cues, 0 labelled things occluded, FOV stated in JSON.
- Load `plans/knowledge/NARRATION.md` for any narration/audio beat: run `plans/knowledge/obs/narration_census.py` — running 110–140 wpm over ≥30 s (flag >170), speech 140–170 wpm, voice 4.8–5.4 syl/s, density ≤75%, new term ≤140 + ≥0.6 s pause.
- Load `plans/knowledge/COLOUR.md` for any colour/emphasis beat: run `plans/knowledge/obs/colour_census.py` — categorical ≤6 target/≤8 hard per frame, 1 accent hue, colour never alone (2nd cue or lightness ≥3:1), meaningful graphics ≥3:1 vs bg, dim opacity 0.25–0.45 with 1 highlighted group, palette values in JSON.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: rows into legacy JOBS.md queue without target file → ctx rows with target + change
