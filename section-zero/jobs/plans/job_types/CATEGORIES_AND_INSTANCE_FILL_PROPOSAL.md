# Job categories + instance-fill spec (PROPOSAL, awaiting Hadi consent)

Hadi 2026-12-15 01:11: PDF types named, JSON types named — what categories remain
(assets? others?) before type files get front matter + detailed instructions, and what
must be filled when a type file becomes a pending job so side-chat workers can pick it up.
Main answered 01:14 (66 named, ~94 total); this file is that answer as a checkable proposal.
Counts verified TLDR-0112: pdf/ = 13 type files; json INDEX_v3 = 27 types (22 at 3–10 min,
schema jobs longer by design); assets = Noema's 26 (draft_reply_noema_combined_0102.md:13).
13 + 27 + 26 = 66. Under the 100 ceiling (Hadi 2026-12-14 23:51) with ~28 slots left.

## Categories: named vs still to discuss (in discussion order)
| # | Category | Types | State |
|---|---|---:|---|
| 1 | PDF (transcript → unit PDF 80→99→100) | 13 | files exist plans/job_types/pdf/, all ≤10 own min (TLDR-0057); Noema review fixes owed |
| 2 | JSON (containers → audio line → visual line → unit ladder → schema) | 27 | INDEX_v3 readiness groups; option C structure decided Hadi 01:08; type files to rewrite on C |
| 3 | Assets (image / Blender / video / audio / SFX, from 100% PDFs only) | 26 | Noema list accepted as start, not yet gone through in detail — NEXT big group; 8 audio types overlap JSON audio line: asset job MAKES the take, JSON job only LINKS it |
| 4 | A/B (prompt → variant → fork in JSON → Hadi pick → retire loser) | ~5 | to discuss |
| 5 | Review/quality (independent check, checker spot-check, frame-vs-PDF, phone watch, mistake→gate) | ~7 | to discuss; RAISE10 already embeds most review |
| 6 | Team ops (type→pending instance, lane pickup, report, comms, plan blocks) | ~11 | to discuss; instance-fill spec below is its first piece |
| 7 | Delivery (promote live, final timing, MP4 capture, publish) | ~4 | to discuss |
| — | Choreography | 0 | folded into JSON (BEAT-CHOREO-ADD); transcript change = 1 small type inside PDF/JSON |
Total ≈ 94. Tight under 100: merges must beat additions from here.

## Instance fill: type file → pending job (the fields filled at creation)
A pending job is a COPY of the type file (Hadi 00:22) plus instance front matter.
The type file carries the objective instructions (steps, done-check, report criteria);
the instance adds only what makes THIS job pickable. Every type file gets an
"Instance fill" section listing exactly these fields for its type:
- source: the locked input this instance consumes (e.g. PDF job: locked transcript
  path + sha; JSON visual job: 100% PDF path; asset job: approved PDF panel).
- unit / segment / beat / scene ids the instance covers (one segment per PDF instance).
- target_files: exact files the commit may touch; target_paths: JSON pointers allowed
  to change; may_create_paths: CREATE jobs only (Hadi 01:04; checker refuses the rest).
- depends_on: instance ids whose output this job consumes (readiness = input exists;
  a job is claimable only when its input class is present, INDEX_v3 groups A–D).
- lane + tier + deadline: which side chat picks it up, priority, measured deadline.
- check: the type's done-check instantiated with this instance's numbers/paths.
- git stamp schema: job id in commit, author lane, trailer fields (per type file).
Rule: no instance enters a lane queue with an empty source, target_files or check —
minting ≠ claimable (M-07); the mint step verifies the row appears in lane_queue
claimable for its lane before it counts as pending work.
