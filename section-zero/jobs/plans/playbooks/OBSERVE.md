# OBSERVE: find problems / improvements, gather context, explore options
Family: OBSERVE. Output: observation doc `OBS-<n>` (Drive working/observe/, mirror `plans/observe/`). Commit on
`muse/sz-jobs` (via jobcommit.py). Light (no edits to the scene); may run proxies (render slot) or frames.

## Expected duration
No rows yet (RES/PLAN rows exist only as planning). Log yours; target 10–20 min per stretch (4–6 beats).

## Inputs
Scope (stretch, theme, or open question such as the ending), the instruction that asked for it, what to compare against
(ChatGPT's cut frames in `plans/frames/`, the Doc transcript, Hadi's comments, STANDARDS.md).
Load `plans/knowledge/PACING.md` for any pacing check: run the gap census (`plans/jobs/J0173-backward2/speech.py 0 800`) and compare against the 0.6–1.2 s band.
Load `plans/knowledge/DENSITY.md` for any density check: run the event census (`plans/knowledge/obs/events_census.py`) and compare against ≤3–4 new elements per beat, ≥0.5 s between events; a whole-map reveal ("every vessel named") is a defect on sight.
Load `plans/knowledge/SYNC.md` for any timing check: run the sync census (`plans/knowledge/obs/sync_census.py`) and compare pulse peaks against the waveform onsets (house −40..0 ms, target −20 ms); a pulse outside the window, or a shutter click >33 ms from its flash, is a defect on sight.
Load `plans/knowledge/CLUTTER.md` for any frame-clutter check: run the frame-elements census (`plans/knowledge/obs/frame_elements_census.py`) and compare against ≤4 items at a glance, ≤8 chunks and ≤6 labels per frame, ≥1 cap-height label spacing; a frame over 8 chunks is a flag, over 12 a defect.
Load `plans/knowledge/MOTION.md` for any motion or camera check: run the motion census (`plans/knowledge/obs/motion_census.py`) and compare against spline for multi-key moves (0 interior smooth stops), no designed `linear` move over 0.3 s, peak screen speed ≤6 px/frame, camera moves are the cut's only; a move that stops dead at an interior key, or a camera move the cut does not have, is a defect on sight.
Load `plans/knowledge/LEGIBILITY.md` for any text check: run the legibility census (`plans/knowledge/obs/legibility_census.py`) and compare caption speed against ≤17 CPS target / 20 CPS cap, labels against ≤3 words / ≤20 chars and ≥0.83 s on screen, rendered cap height against the 34 px target / 27 px floor (STANDARDS §6); a caption over 20 CPS or a label under 27 px is a defect on sight.
Load `plans/knowledge/MUSIC.md` for any audio/music check: run the music census (`plans/knowledge/obs/music_census.py`) and compare the ducked music gap against 10–14 LU under the voice, duck attack ~40 ms / release 500–750 ms / hold through gaps < 1 s, every score edit on a downbeat, master −14 LUFS ±1 / TP ≤ −1 dBTP; an edit off a bar line is a defect on sight. This film's 29.3 dB ducked gap is Hadi-approved (MUSIC.md) — do not flag it.
Load `plans/knowledge/ATTENTION.md` for any attention/outro check: run the attention census (`plans/knowledge/obs/attention_census.py`) and compare narration sentences per beat against 1–2 (flag ≥4), new labels against ≤2 per beat, attention views against 1 head + 1 layer + ≤8 tokens with row weights summing to 1; an attention beat showing all heads/layers at once, or an end screen outside the last 5–20 s, is a defect on sight.
Load `plans/knowledge/TRANSITIONS.md` for any cut/dissolve/fade or scene-change check: run the transitions census (`plans/knowledge/obs/transitions_census.py`) and compare beat durations against 2–10 s (flag >10 s without an internal camera/visual change), opacity ramps against the dissolve band 0.5–2 s (a ramp <0.33 s presented as a dissolve reads as a mistake — it is a pop-in), fades to black against 1–2 s structural only, and cue-based holds against ≥0.5 s event-free on at least one side of each boundary (both sides <0.5 s is a flag).
Load `plans/knowledge/STORY.md` for any story-structure check: run the story census (`plans/knowledge/obs/story_census.py`) and compare unit durations against ≤6 min, the hook against ≤30 s, each unit's first beat against a ≤1-sentence organizer, signposts against ≥1 per beat (spoken or visual — 0 spoken + 0 visual is a REVIEW, not a breach), and setups against a listed payoff beat with a 60–180 s gap; a setup with no payoff beat is an OPEN gap.

## Steps
1. Job start (`--family OBSERVE --cat OBSERVE`). Read the scope's fragment(s) via the joined scene (read-only).
2. Look: frames every 0.5 s of the range (`tools/warm_png.py … --only` on the fast lane, DISPATCH §3), the audio of the range (no proxy clip; motion read from consecutive frames).
3. Findings table (COMMON §4 OBSERVE template), each with an evidence image and its label: objective defect / standard choice (plan decides) / story-leading (Hadi).
   Objective = measurable against a standard (pop, rim crossing, contrast < 4.5:1, sync > 45 ms, stop-start, defect copied
   from ChatGPT). Standard choices are decided by the plan from STANDARDS.md; only story-leading-edge questions (ending, text calculator,
   Attention, Prediction, wording/story) are for Hadi.
4. Context and options (for exploration jobs: 2–3 options with pros/cons and references).
5. Recommended plans: each a one-paragraph instruction the PLAN job can take.
5b. **Blind-spot check** (last section of every OBS): what was NOT looked at (ranges, audio, phone size, motion, legibility
   over time, ChatGPT comparison) and why. Hadi's flags are added as findings with his words and time.
6. Write the doc to `plans/observe/OBS-<n>.md`, upload to Drive working/observe, commit via one jobcommit.py at job end
   (muse/sz-jobs).

## Worked example
First real OBSERVE run: the B021–035 label-fade finding (Hadi caught it at B030; worker 450be33a fixed it). An OBSERVE job
would have produced: finding "axis labels fade below 4.5:1 at 188.3–195.9 s", evidence frames, objective, → PLAN.

## Lessons (edited in place, newest wins)
- Whole-film backward pass: build a per-leaf visibility timeline (time × opacity × clocks) from the resolved scene first
  (`plans/jobs/J0202-backward3/vis.py`, gaps `gaps.py`); it lists never-ending layers, slate blinks and speech gaps in
  one pass, then render only boundary frames. Fast lane held >2 min → queue on the async runner (12 frames back in <2 min,
  J0202). JSON-only defects still need one confirming frame pair before a job is filed (P124 was a false claim).

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "OBSERVE: ..." --deliverable <Drive link>` (COMMON §5).
- Backward pass (J0109): scan audio/pulses from JSON first (seconds, no render); full-range 1-fps frames cost ~2–4 min per 40 frames behind the fast queue — render only flagged spans, then pause instead of waiting.

- Load `plans/knowledge/SPACE3D.md` for any 3D/void beat: run `plans/knowledge/obs/space3d_census.py` — 3D only for true 3D data, 13 arrows/5–8 labels, rays ≥10 px / axes ≥4 px / leaders ≥4 px at 720p, ≥2 depth cues, 0 labelled things occluded, FOV stated in JSON.
- Load `plans/knowledge/NARRATION.md` for any narration/audio beat: run `plans/knowledge/obs/narration_census.py` — running 110–140 wpm over ≥30 s (flag >170), speech 140–170 wpm, voice 4.8–5.4 syl/s, density ≤75%, new term ≤140 + ≥0.6 s pause.
- Load `plans/knowledge/COLOUR.md` for any colour/emphasis beat: run `plans/knowledge/obs/colour_census.py` — categorical ≤6 target/≤8 hard per frame, 1 accent hue, colour never alone (2nd cue or lightness ≥3:1), meaningful graphics ≥3:1 vs bg, dim opacity 0.25–0.45 with 1 highlighted group, palette values in JSON.

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: contradictory 'sz_job.py commit' + jobcommit in one step → jobcommit only
