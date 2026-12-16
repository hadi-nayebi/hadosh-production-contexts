# SPEC GAPS — described vs implemented (audit 2026-12-16T13:36-05:00, fresh git d023d84d4)

IMPLEMENTED 16 · PARTIAL 25 · DESCRIBED-ONLY 11 of 52. Rerun after each landing; discuss DESCRIBED-ONLY first.

| id | stage | requirement | status | first_seen | evidence / gap |
|---|---|---|---|---|---|
| R-06 | MINT | Next type ranked by instances its graduation unlocks, upstream first | DESCRIBED-ONLY | 2026-12-16 | pipeline.py:160 says rank 'set at mint planning'; unlocks never computed |
| R-08 | MINT | New input each round; never same unit twice in a row | DESCRIBED-ONLY | 2026-12-16 | sprint-body prose only; no mint check found |
| R-11 | PICK | Skills carry approved GOOD + rejected BAD examples | DESCRIBED-ONLY | 2026-12-16 | drafts/style_library/{workshop,computer_space,bad} in git; no example injector in lane_wake INJECTORS (lane_wake.py:233) |
| R-12 | PICK | Workshop vs computer space shown as a pair: shared + different | DESCRIBED-ONLY | 2026-12-16 | drafts/style_library/STYLE_PAIRS.md + contrast png in git; nothing injects the pair at pickup |
| R-28 | CROSS | Outputs differ on same input = type ambiguity; no star until adjudicated | DESCRIBED-ONLY | 2026-12-16 | no adjudication gate in star_ledger.py |
| R-33 | GRAD | Explainer after every graduation, Noema opinion first | DESCRIBED-ONLY | 2026-12-16 | no gate; SEGMENT/CONTEXT explainers owed, 3 await opinion |
| R-40 | CALIB | Judgment types get context-based skills defining good | DESCRIBED-ONLY | 2026-12-16 | drafts only (LEGIBILITY, FRESH-CHECK), not in _skills |
| R-41 | CALIB | Half-built inputs fed at the stage that consumes them | DESCRIBED-ONLY | 2026-12-16 | no mint rule found |
| R-43 | TEAM | Shared mechanism not settled before Noema's view | DESCRIBED-ONLY | 2026-12-16 | prose; D28-D33 OPEN, rows duplicated |
| R-46 | TEAM | A warning that repeats is a bug fixed same turn | DESCRIBED-ONLY | 2026-12-16 | AGENTS prose; no repeat detector |
| R-50 | REPORT | Unit 6 stamped before any Unit 7+ PDF shown | DESCRIBED-ONLY | 2026-12-16 | no gate found |
| R-01 | MINT | Mint >=2 rounds ahead per open test type | PARTIAL | 2026-12-16 | pipeline.py:82 MINT_AHEAD=2 only PRINTS a gap; nothing mints; lanes starved 6x today |
| R-02 | MINT | Up to 3 non-TLDR types in testing; refill a slot the same wake | PARTIAL | 2026-12-16 | pipeline.py:142 counts open slots; refill is prose in sprint body, no gate |
| R-04 | MINT | Graduation mints ALL production instances for this video | PARTIAL | 2026-12-16 | mint_followons.py covers SEGMENT chain only; no generic gate (SEG-IMAGE gap 08:02) |
| R-05 | MINT | Production minted once, never duplicated | PARTIAL | 2026-12-16 | pool_conflict blocks new; 2 duplicates still DONE (SEGMENT U10, PANEL U6S1P2) |
| R-07 | MINT | Every limit names its source; unsourced limit removed | PARTIAL | 2026-12-16 | dashboard S3 lists limits; nothing refuses an unsourced one |
| R-13 | PICK | One-sided bias: skill lines only forbid defects or carry decisions | PARTIAL | 2026-12-16 | lesson_exit_check gates NEW lines; existing 6 skill files untagged, no lint |
| R-15 | PICK | Lane cadence derived from measured job minutes | PARTIAL | 2026-12-16 | all lanes fixed 3m; lane_speed.py measures, nothing sets cadence |
| R-16 | RUN | Worker only does the job; never reviews or communicates | PARTIAL | 2026-12-16 | W-LAYER ~40 types warn, gate not strict |
| R-17 | RUN | Submit record at <instance_id>.files/submit.md | PARTIAL | 2026-12-16 | TEMPLATE.md:85 right; 5 graduated types still lead-inbox path (pusher exempted) |
| R-18 | RUN | Long job not killed by cadence; kill at 2x size bucket | PARTIAL | 2026-12-16 | jobs.py stamps kill_at; 2x rule not verified; seal race killed 2 sealed jobs 11:36 |
| R-19 | TLDR | Worker drops TLDR with actions + full session log | PARTIAL | 2026-12-16 | OPS-LANE-TLDR v11; worker_session binding parked r11-1 |
| R-20 | TLDR | Leads review the whole session, not only output | PARTIAL | 2026-12-16 | sprint-body prose; ops_checks lane-pair only |
| R-21 | REVIEW | Side-chat agent always answers each TLDR | PARTIAL | 2026-12-16 | type exists; 26 missing-response sightings, 12 open, no gate |
| R-22 | REVIEW | PASS exit captures lesson into skill/type/template or lesson:none | PARTIAL | 2026-12-16 | OPS-LANE-RESPOND v10 + lesson_exit_check.py in git; ctx lane cron carries lesson exit, prod/testb lane crons 0 lesson: lines; no live resp with lesson: yet (sampled lane_tldr/*/*-resp.md) |
| R-23 | REVIEW | FAIL exit: REJECTED + diagnosis; input->remint, type->owner fix list | PARTIAL | 2026-12-16 | v10 written; engine has no hold-on-redo: -R claimable in a race |
| R-24 | REVIEW | Production pass sealed DONE by agent; lead spot-checks a sample | PARTIAL | 2026-12-16 | v10 says it; spot-check is prose in prod cron, no sampler |
| R-25 | REVIEW | Repeated lesson with no landed change escalates major | PARTIAL | 2026-12-16 | check refuses repeat w/o owner request; 47 ACTION lessons open |
| R-34 | LESSON | Every finding tagged [L:layer]; busiest layer improves next | PARTIAL | 2026-12-16 | layer_ledger counts (warn on unknown); nothing routes next bump to top layer |
| R-35 | LESSON | Every completed run leaves a lesson that lands | PARTIAL | 2026-12-16 | lessons.py counts; landing is manual LESSONS_DONE.json |
| R-36 | LESSON | A mistake seen twice gets a code gate with planted test | PARTIAL | 2026-12-16 | lessons.py flags ACTION; no enforcement |
| R-39 | CALIB | Judges calibrated on Hadi-approved PDFs (expected PASS) | PARTIAL | 2026-12-16 | LEGIBILITY v12 anchor mode; CAL1/CAL2 CLAIMABLE; no gate; graduated visual types never calibrated |
| R-44 | TEAM | Peer audit both ways each run | PARTIAL | 2026-12-16 | Ravi side in cron; file skipped 12:42; Noema job not named |
| R-47 | REPORT | Charts not text: time series, ahead, compositions | PARTIAL | 2026-12-16 | dashboard gated (20 words); sprint/liaison/manifesto still text |
| R-51 | AUDIT | Spec-gap worker flags described-but-not-implemented | PARTIAL | 2026-12-16 | cron exists, first run 13:36; glossary rotation not yet at scale |
| R-52 | AUDIT | Glossary up to 500 concepts iterated to flag gaps | PARTIAL | 2026-12-16 | seeded this run (see glossary.json); far from 500, separate glossary worker owed |
| R-03 | MINT | One production pool; any fitting lane on either side claims | IMPLEMENTED | 2026-12-16 | lane_wake.py:416 side=None, selftest pool e; first cross-side claim not yet seen |
| R-09 | PICK | Picker is the only claimer | IMPLEMENTED | 2026-12-16 | lane_wake.py LAYER_CONTRACT + check_types.py:118 |
| R-10 | PICK | Picker injects instance, history, layer, overlay, standards, skill | IMPLEMENTED | 2026-12-16 | lane_wake.py:233 six injectors, INJECTED manifest |
| R-14 | PICK | Video decisions (13 arrows) live in video.json standards, injected | IMPLEMENTED | 2026-12-16 | lane_wake.py:163 inj_standards video+unit+beat |
| R-26 | CROSS | Both sides run the same job on the same input | IMPLEMENTED | 2026-12-16 | star_ledger.json every star 'yes' |
| R-27 | CROSS | Leads cross-review each other's run before a star | IMPLEMENTED | 2026-12-16 | jobs.py:743 review stamps reviewed_at |
| R-29 | CROSS | Agreed star holds respected by the counter | IMPLEMENTED | 2026-12-16 | fresh git star_ledger.json totals stars=29 graduated=5 held_rounds=1 (13:36Z gen); hold respected |
| R-30 | CROSS | At most one bump between rounds (no star loops) | IMPLEMENTED | 2026-12-16 | job_types/_plan_jobs/round_check.py |
| R-31 | GRAD | Graduate = 5 stars + real path through both lane pairs | IMPLEMENTED | 2026-12-16 | star_ledger.py:219-222 |
| R-32 | GRAD | Skill injected and pinned in graduation round | IMPLEMENTED | 2026-12-16 | star_ledger.py:222 |
| R-37 | GAP | Every 10 graduations: gap review, 0+ new types, queued not worked | IMPLEMENTED | 2026-12-16 | pipeline.py:146 + selftest |
| R-38 | GAP | New types written + cross-reviewed before testing | IMPLEMENTED | 2026-12-16 | check_types/review_check |
| R-42 | TEAM | Every Hadi message shared with Noema same turn | IMPLEMENTED | 2026-12-16 | share_hadi.py + sprint-body check |
| R-45 | TEAM | One inbox note per wake | IMPLEMENTED | 2026-12-16 | hq/new_note.py:7 |
| R-48 | REPORT | Fresh voice note on every reply | IMPLEMENTED | 2026-12-16 | tools/voice_once.py; tts in cron bodies |
| R-49 | REPORT | Dashboard every 30 min, <=1800x3360 | IMPLEMENTED | 2026-12-16 | sz-dashboard-30min cron, draw.py size assert |
