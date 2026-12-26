# Daily review — Fri Dec 25, 2026 (21:30 EST run)

Images: files/dashboard/daily-2026-12-25.png, files/dashboard/performance-2026-12-25.png
(performance CSV: hidden_files/ops/perf/performance-2026-12-25.csv)

## Film
- Unit 1 GEN locked by Hadi 05:16 EST, published (GitHub draft PR #82, Drive cut folder).
- Unit 2 GEN preview delivered 16:22; Hadi locked Unit 2 16:31 from the draft preview
  ("I don't see any problems"). Units locked 2/14. Unit 2 final queued until all video work done.
- Render policy changed by Hadi 15:28–16:46: drafts until lock (every 3rd frame, 10 fps,
  40% 512×288, samples 1, per chunk); finals only for locked units, queued to the end.
- Unit 3 is the focus since 16:31, but no Unit 3 draft reached Hadi by 21:30. Last watchable
  delivery: draft-size contact sheet 17:10. Blender idle at review time; chunk-scoped build
  (KIT-CHUNK-SCOPED-BUILD) code-done, in review, so chunk C1 can build/draft on its own inputs.

## Jobs (register, jobs.json)
- 419 jobs finished today: 189 review, 165 build, 39 ops, 26 research.
- Method verdicts on today's finishes include ~126 "shortcut" vs ~131 right-way variants
  (rest unreviewed/None) — first-try quality is still the weak point, not worker count.
- At 21:30: 4 running, 5 code-done, 33 scheduled, 56 held, 1 waiting Blender admission.
- performance.py only sees the 15 old plan blocks (10 done); its "60.6 h actual" is two stale
  open blocks (GG5 superseded, FA5 held, started Dec 24) counted to now. Do not quote it as
  today's work. Median build block 19 min; renders in 24/68 samples, 25% of CPU budget average,
  all work 79%, memory over budget in 0 samples, peak memory 54% (daily picture).
- 533 workers across the day (daily picture); 199 ops git commits today.

## Work debt
- Daily picture: DEBT now 0. Asks ledger rows to 188; latest Hadi asks (21:03–21:19) are
  running with live jobs (chunked Unit 3 rendering H167, timeline correction H168, checks in
  skills H169, Blender-never-waits + pipeline freeze H173).

## Lessons / standing changes today
- Five structural changes agreed 18:32 (film-only gates; CI frozen snapshot; remove bad states
  structurally; redesign after two rejected rounds; coverage + known-bad probes in briefs).
- 21:19: Blender never waits on code tests; pipeline freeze inside a unit.
- Visible role reports with prefixes; every watcher poll reports, including "nothing found"
  (silence = blindness) — SOUL.md, IDENTITY.md, AGENTS.md updated today.
- No first drafts (16:48); right first time over fast (18:02); checks mapped into builder
  skills (SKILL-CHECKS-IN-SKILLS code-done 21:19, in review).
- lessons.md gained only 2 dated lines today; most lessons landed in skills/AGENTS instead.

## Discussion questions for Hadi
1. Unit 3 first chunk draft tonight vs tomorrow morning: chunk-scoped build is in review;
   if it passes, C1 (frames 1–842) drafts first. Is a late-night partial draft useful, or
   should the first thing he sees be the whole Unit 3 draft?
2. The daily/performance pictures still draw the old 15 plan blocks, so the headline numbers
   mislead. Fix the pictures to read jobs.json (system lane, between units per freeze), or
   drop the performance picture and keep the register numbers in text?
