Load first: plans/CONTEXT_HUB.md (the one shared map: where every branch, lane, beat file and source lives — https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/CONTEXT_HUB.md). Write context to muse/sz-jobs only.

# STD — standards into every beat's context (Learning family)

Owner: Learning side chat. Ids: STD-<BEAT> (live beats) and STD-T-<collection> (future beats). One job = one file plans/jobs/ctx/<row>.md, rows granted by HQ (2141–2197, ack hq-20261211-1526b, lease_learn=2; granted range started 2140 but that row was already taken by REVIEW-CODE-B046, so it shifted by one). One worker, one job, ≤2.5 min. Front matter is the only state: set status running + updated at claim, update after each write, done/failed at the end.

## Why
Learning's knowledge docs (plans/knowledge/*.md) reached only 3–4 of 125 context files by 15:13 on 2026-12-11. This family puts their numbers into every beat file, so PLAN can use them.

## Commits (Hadi 15:44: git is the workplace; Hadi 18:47: ONE commit per job)
ONE enqueued commit per job, at its end, through the single pusher — workers
never call GitHub directly. Run `python3 plans/context/jobcommit.py <JOB-ID> "done: <what>"`
once at end (it enqueues only; exit 0 = QUEUED, the pusher lands it when quota
allows). Do NOT commit at claim or after each write — front-matter state is
local until the end commit. If jobcommit reports "nothing changed" because
the sync already pushed the same bytes, note the sync commit in the job file
and move on; never force a duplicate commit.

## STD-<BEAT> (beats with live JSON, B001–B040 now)
1. Read plans/knowledge/INDEX.md + the docs it lists (PACING, DENSITY, CLUTTER, SYNC, MOTION, LEGIBILITY, MUSIC, ATTENTION, later ones too).
2. Measure the beat from the live JSON with the census scripts in plans/knowledge/obs/ (filter to the beat's time range): gaps before/after its lines (PACING), new things + spacing (DENSITY), elements/labels per frame (CLUTTER), pulse/entry offset vs word onset (SYNC), interior stops + peak px/frame (MOTION), caption CPS + label words/chars/persistence (LEGIBILITY — `legibility_census.py [BEAT]`), ducked music gap + duck timing + score edits on bar lines + master loudness (MUSIC.md — `music_census.py`; the gap/duck/edits/master are film-wide numbers from the root JSON, so record them once per beat with the same values and the root-JSON src), narration sentences + new labels (ATTENTION — `attention_census.py`; one idea per beat, ≤2 sentences target, ≥4 flag), beat duration + opacity ramps + cue-based holds (TRANSITIONS.md — `transitions_census.py [BEAT]`; beat 2–10 s target, >10 s flag without an internal camera/visual change; dissolve 0.5–2 s, <0.33 s as a dissolve = mistake; ≥0.5 s event-free on at least one side of each boundary, both <0.5 s flag), unit duration + hook + organizer + signposts + setups/payoffs + recap (STORY.md — `story_census.py`; unit ≤6 min target, hook ≤30 s, organizer in the unit's first beat, ≥1 signpost per beat spoken or visual, every named setup has a payoff beat with a 60–180 s gap, ≥1 recap beat per unit, motif terms pay off ≥2×), 3D readability (SPACE3D.md — `space3d_census.py`; rays ≥10 px / axes ≥4 px / leaders ≥4 px at 720p, 13 arrows/5–8 labels, ≥2 depth cues, FOV in JSON; n/a before B036), narration speed (NARRATION.md — `narration_census.py`; running 110–140 wpm over ≥30 s window flag >170, speech 140–170 wpm, voice 4.8–5.4 syl/s, density ≤75%, new term ≤140 + ≥0.6 s pause), colour/emphasis (COLOUR.md — `colour_census.py`; categorical ≤6 target/≤8 hard, 1 accent, colour never alone, graphics ≥3:1, dim 0.25–0.45, palette in JSON).
3. Append to plans/context/<BEAT>.md under `## STANDARDS` (create once; edit in place on reruns, never duplicate) one PROPOSED bullet per rule:
   `- **std.<doc>.<rule>**: measured <value> vs band <min/target/max> → OK | BREACH | n/a — src: <script> on <live fragment>@<node id/time> — pass: STD-<BEAT> — maturity: raw`
4. Speech times (gaps, pace, onsets) come from a fixed −35 dB, 10 ms level scan (−40 dB cross-check), never whisper word ends or silencedetect (L-017: they invent pauses under music).
5. Never edit scene JSON, assets, player or live branches. json_writes = 0.

## STD-T-<collection> (future beats, B041+)
Per collection (b041-045 …): write `## STANDARDS TARGETS` into each beat file: the bands its plan must hit (lines' gaps, ≤3–4 new things, ≤8 chunks/≤6 labels per frame, pulse −40..0 ms, spline/peak ≤6 px/frame, captions ≤17 CPS target / 20 cap, labels ≤3 words / ≤20 chars, cap ≥34 px at 720p, ducked music 10–14 LU under the voice, duck attack ~40 ms / release 500–750 ms, every score edit on a downbeat, master −14 LUFS ±1, one idea per beat — 1–2 narration sentences, 1 head + 1 layer + ≤8 tokens per attention view, end screen last 5–20 s with 2 elements, cards ≤2 within 5 s of the mention; cut is the default, dissolve 0.5–2 s (<0.33 s as a dissolve = mistake), beat 2–10 s, ≥0.5 s event-free on at least one side of each boundary, fade to black 1–2 s structural only; unit ≤6 min, hook ≤30 s, organizer in the unit's first beat, ≥1 signpost per beat, every setup has a payoff beat (gap 60–180 s), ≥1 recap beat per unit; 3D only for true 3D data, 13 arrows/5–8 labels, leaders ≥4 px at 720p, ≥2 depth cues, FOV in JSON; narration running 110–140 wpm over ≥30 s, voice 4.8–5.4 syl/s, density ≤75%; categorical colours ≤6/≤8, 1 accent hue, dim opacity 0.25–0.45…), citing the doc lines, plus any cut/ChatGPT-code value already in the file that would breach them (maturity raw).

## Review
Reviewer writes the review block first: new_items, sourced_items, verified_ok/wrong (re-run one measurement), effective = yes only if a bullet carries a measured number with a source. Sampling (Hadi 18:47): STD family is ≥80% effective, so from the next run review 1-in-2 STD jobs; the sampled-out job's review block records `sampled-out` and the run still counts its bullets in UPTAKE.md. One enqueued commit at the review's end, never per step — under the WORKER job's id (jobcommit.py refuses REVIEW-* ids: no job file exists for them), e.g. `jobcommit.py STD-B009 "review STD-B009"`.
