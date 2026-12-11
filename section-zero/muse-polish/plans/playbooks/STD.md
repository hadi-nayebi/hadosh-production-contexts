# STD — standards into every beat's context (Learning family)

Owner: Learning side chat. Ids: STD-<BEAT> (live beats) and STD-T-<collection> (future beats). One job = one file plans/jobs/ctx/<row>.md, rows granted by HQ (2141–2197, ack hq-20261211-1526b, lease_learn=2; granted range started 2140 but that row was already taken by REVIEW-CODE-B046, so it shifted by one). One worker, one job, ≤2.5 min. Front matter is the only state: set status running + updated at claim, update after each write, done/failed at the end.

## Why
Learning's knowledge docs (plans/knowledge/*.md) reached only 3–4 of 125 context files by 15:13 on 2026-12-11. This family puts their numbers into every beat file, so PLAN can use them.

## Commits (Hadi 15:44: git is the workplace)
Every step commits under the job id with `python3 plans/context/jobcommit.py <JOB-ID> "<what changed>"` — at claim, after each write, at end. If jobcommit reports "nothing changed" because the ctx-loop sync already pushed the same bytes, note the sync commit in the job file and move on; never force a duplicate commit.

## STD-<BEAT> (beats with live JSON, B001–B040 now)
1. Read plans/knowledge/INDEX.md + the docs it lists (PACING, DENSITY, CLUTTER, SYNC, MOTION, LEGIBILITY, MUSIC, ATTENTION, later ones too).
2. Measure the beat from the live JSON with the census scripts in plans/knowledge/obs/ (filter to the beat's time range): gaps before/after its lines (PACING), new things + spacing (DENSITY), elements/labels per frame (CLUTTER), pulse/entry offset vs word onset (SYNC), interior stops + peak px/frame (MOTION), caption CPS + label words/chars/persistence (LEGIBILITY — `legibility_census.py [BEAT]`), ducked music gap + duck timing + score edits on bar lines + master loudness (MUSIC.md — `music_census.py`; the gap/duck/edits/master are film-wide numbers from the root JSON, so record them once per beat with the same values and the root-JSON src), narration sentences + new labels (ATTENTION — `attention_census.py`; one idea per beat, ≤2 sentences target, ≥4 flag).
3. Append to plans/context/<BEAT>.md under `## STANDARDS` (create once; edit in place on reruns, never duplicate) one PROPOSED bullet per rule:
   `- **std.<doc>.<rule>**: measured <value> vs band <min/target/max> → OK | BREACH | n/a — src: <script> on <live fragment>@<node id/time> — pass: STD-<BEAT> — maturity: raw`
4. Never edit scene JSON, assets, player or live branches. json_writes = 0.

## STD-T-<collection> (future beats, B041+)
Per collection (b041-045 …): write `## STANDARDS TARGETS` into each beat file: the bands its plan must hit (lines' gaps, ≤3–4 new things, ≤8 chunks/≤6 labels per frame, pulse −40..0 ms, spline/peak ≤6 px/frame, captions ≤17 CPS target / 20 cap, labels ≤3 words / ≤20 chars, cap ≥34 px at 720p, ducked music 10–14 LU under the voice, duck attack ~40 ms / release 500–750 ms, every score edit on a downbeat, master −14 LUFS ±1, one idea per beat — 1–2 narration sentences, 1 head + 1 layer + ≤8 tokens per attention view, end screen last 5–20 s with 2 elements, cards ≤2 within 5 s of the mention…), citing the doc lines, plus any cut/ChatGPT-code value already in the file that would breach them (maturity raw).

## Review
Reviewer writes the review block first: new_items, sourced_items, verified_ok/wrong (re-run one measurement), effective = yes only if a bullet carries a measured number with a source.
