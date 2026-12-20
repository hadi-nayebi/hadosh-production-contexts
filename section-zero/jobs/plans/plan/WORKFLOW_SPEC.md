# WORKFLOW SPEC — Section Zero (from Hadi's words)

Generated 2026-12-16 13:4x EST. One line per requirement: Hadi words · where it must live · how to prove it. Gaps: SPEC_GAPS.md.
Loop: MINT → PICK → RUN → TLDR → REVIEW (side-chat) → CROSS (leads) → GRAD → production pool → LESSON → GAP every 10 → CALIB → TEAM → REPORT.

## MINT

- **R-01** Mint >=2 rounds ahead per open test type
  - Hadi: "each minted >=2 rounds ahead… full capacity" 12-16 12:19
  - where: pipeline.py + sprint cron mints
  - prove: `grep MINT_AHEAD core/jobs/pipeline.py; claimable per test lane >0`
- **R-02** Up to 3 non-TLDR types in testing; refill a slot the same wake
  - Hadi: "up to three non TLDR jobs… at full capacity" 12:19; refill same wake 12:45
  - where: pipeline.py slots + sprint cron
  - prove: `pipeline.py TEST SLOTS OPEN line == 0`
- **R-03** One production pool; any fitting lane on either side claims
  - Hadi: "one pool… whoever is ready picks it up" 12:47
  - where: lane_wake.py next_for(side=None)
  - prove: `lane_wake.py --selftest 39/39`
- **R-04** Graduation mints ALL production instances for this video
  - Hadi: "if something is graduated… all its jobs… must be already defined, minted" 03:13
  - where: generic graduation->mint gate
  - prove: `every graduated type has production minted`
- **R-05** Production minted once, never duplicated
  - Hadi: "minted once… not duplicated" 12:29
  - where: mint_followons pool_conflict + coverage.py
  - prove: `coverage.json duplicates == 0`
- **R-06** Next type ranked by instances its graduation unlocks, upstream first
  - Hadi: "pipeline opens dozens on graduation, upstream layers first" 04:10
  - where: pipeline.py NEXT-TO-TEST ranking
  - prove: `pipeline.json next[].unlocks not null`
- **R-07** Every limit names its source; unsourced limit removed
  - Hadi: "stop creating arbitrary constraints" 12:19
  - where: gate over cron bodies/picker/engine
  - prove: `a planted unsourced cap fails a check`
- **R-08** New input each round; never same unit twice in a row
  - Hadi: "don't get fixated on any examples" 12-15 23:28
  - where: mint gate on input
  - prove: `consecutive rounds' input_sha differ`

## PICK

- **R-09** Picker is the only claimer
  - Hadi: "the picker is the instruction hub" 12-15 23:50
  - where: lane_wake.py + check_types W-LAYER
  - prove: `W-LAYER claim warnings`
- **R-10** Picker injects instance, history, layer, overlay, standards, skill
  - Hadi: "injected when they pick a job" 13:21; D6 23:50
  - where: lane_wake.py INJECTORS
  - prove: `grep INJECTORS lane_wake.py`
- **R-11** Skills carry approved GOOD + rejected BAD examples
  - Hadi: "look into what was approved and what are good and bad examples" 13:21
  - where: skill files + example injector
  - prove: `injected text has example paths`
- **R-12** Workshop vs computer space shown as a pair: shared + different
  - Hadi: "two different categories but they share some similarities" 13:21
  - where: style library + injector by unit space
  - prove: `pair injected for U1-U14 jobs`
- **R-13** One-sided bias: skill lines only forbid defects or carry decisions
  - Hadi: "only bias for bad or low quality aspects" 13:22
  - where: skill lint gate
  - prove: `lint refuses copy-this-look line`
- **R-14** Video decisions (13 arrows) live in video.json standards, injected
  - Hadi: "a visual choice like 13 arrows… skills information" 13:21
  - where: lane_wake inj_standards
  - prove: `standards block in INJECTED`
- **R-15** Lane cadence derived from measured job minutes
  - Hadi: "pace of TLDR jobs should match the job" 03:48
  - where: lane cron every: from lane_speed.py
  - prove: `every: recomputed each sprint`

## RUN

- **R-16** Worker only does the job; never reviews or communicates
  - Hadi: "layers respected in template + atomic types" 12-15 23:57
  - where: TEMPLATE + W-LAYER gate strict
  - prove: `check_types W-LAYER == 0`
- **R-17** Submit record at <instance_id>.files/submit.md
  - Hadi: D7 23:57
  - where: type deliverable paths
  - prove: `no type names inbox_ravi submit`
- **R-18** Long job not killed by cadence; kill at 2x size bucket
  - Hadi: "a longer job is not killed by cadence" 03:57
  - where: jobs.py kill_at
  - prove: `kill_at = 2x bucket in claim`

## TLDR

- **R-19** Worker drops TLDR with actions + full session log
  - Hadi: "review the full session for the worker" 12-15 23:00
  - where: OPS-LANE-TLDR checks
  - prove: `worker_session bound in TLDR`
- **R-20** Leads review the whole session, not only output
  - Hadi: "review the full session… where it's hiccuping" 23:00
  - where: sprint cron + ops_checks
  - prove: `a star refused without session review record`

## REVIEW

- **R-21** Side-chat agent always answers each TLDR
  - Hadi: "the side chat agent always answers" 12-15 22:55
  - where: OPS-LANE-RESPOND + missing-response gate
  - prove: `every TLDR has a response next wake`
- **R-22** PASS exit captures lesson into skill/type/template or lesson:none
  - Hadi: "if a job passes review… capture the lessons into skill" 12:40; again 13:24
  - where: OPS-LANE-RESPOND v10 + lesson_exit_check + LANE CRON BODIES
  - prove: `lesson: line in every v10 response`
- **R-23** FAIL exit: REJECTED + diagnosis; input->remint, type->owner fix list
  - Hadi: "if it fails… reminted or recreated" 12:40
  - where: OPS-LANE-RESPOND v10 + jobs.py
  - prove: `held -R never claimable`
- **R-24** Production pass sealed DONE by agent; lead spot-checks a sample
  - Hadi: n-2193 on Hadi 12:40
  - where: v10 + spot-check sampler
  - prove: `sample log per hour`
- **R-25** Repeated lesson with no landed change escalates major
  - Hadi: "every completed run leaves a lesson" 12:29
  - where: lesson_exit_check + lessons.py
  - prove: `ACTION lessons == 0`

## CROSS

- **R-26** Both sides run the same job on the same input
  - Hadi: "both run the same job on the same input" 12-15 19:49
  - where: star_ledger same-input
  - prove: `STAR_LEDGER 'Same input' column`
- **R-27** Leads cross-review each other's run before a star
  - Hadi: "leads cross-review, both must succeed" 19:49
  - where: jobs.py review + ledger
  - prove: `reviewed_at on both instances`
- **R-28** Outputs differ on same input = type ambiguity; no star until adjudicated
  - Hadi: "where outputs differ… that is the finding" 12-15 20:05
  - where: star_ledger divergent-pair gate
  - prove: `planted divergent pair refused`
- **R-29** Agreed star holds respected by the counter
  - Hadi: "take a star and double check" 01:27
  - where: star_ledger holds file
  - prove: `held ASSEMBLE R5 not counted`
- **R-30** At most one bump between rounds (no star loops)
  - Hadi: "no star loops" 12-15 21:53
  - where: round_check.py
  - prove: `round_check exit 0`

## GRAD

- **R-31** Graduate = 5 stars + real path through both lane pairs
  - Hadi: "How does this graduate without Noema… its own pair" 01:27
  - where: star_ledger lane_pair_run
  - prove: `graduated requires lane_pair_run both`
- **R-32** Skill injected and pinned in graduation round
  - Hadi: D18 01:11
  - where: star_ledger skill_sha equal
  - prove: `skill_sha non-empty+equal`
- **R-33** Explainer after every graduation, Noema opinion first
  - Hadi: 12-15 explainer ruling
  - where: gate: graduated type has explainer+opinion
  - prove: `explainer file per graduated type`

## LESSON

- **R-34** Every finding tagged [L:layer]; busiest layer improves next
  - Hadi: "every jigsaw layer improves on its own" 00:09
  - where: layer_ledger.py + sprint
  - prove: `next bump on top layer`
- **R-35** Every completed run leaves a lesson that lands
  - Hadi: "every completed run leaves a lesson" 12:29
  - where: lessons.py + LESSONS_DONE
  - prove: `runs without lesson == 0`
- **R-36** A mistake seen twice gets a code gate with planted test
  - Hadi: SOUL 12-13 22:57
  - where: lessons.py ACTION -> gate
  - prove: `ACTION list empty`

## GAP

- **R-37** Every 10 graduations: gap review, 0+ new types, queued not worked
  - Hadi: "every 10 graduated jobs… add one job or zero" 12:40
  - where: pipeline.py gap gate
  - prove: `CATALOG GAP REVIEW DUE prints at 10`
- **R-38** New types written + cross-reviewed before testing
  - Hadi: 12:40
  - where: check_types + review_check
  - prove: `ASSIGNMENT row + valid review`

## CALIB

- **R-39** Judges calibrated on Hadi-approved PDFs (expected PASS)
  - Hadi: "consider my approved PDFs as good quality or show me" 12:53
  - where: calibration rounds + graduation gate
  - prove: `CAL rounds DONE before judge star`
- **R-40** Judgment types get context-based skills defining good
  - Hadi: "jobs that need skills… based on context" 12:53
  - where: _skills for judges
  - prove: `skill file per judge type`
- **R-41** Half-built inputs fed at the stage that consumes them
  - Hadi: "use your half built production system" 12:53
  - where: mint inputs
  - prove: `judge rounds cite stage inputs`

## TEAM

- **R-42** Every Hadi message shared with Noema same turn
  - Hadi: "never keep Noema in dark" 00:21
  - where: share_hadi.py + sprint check
  - prove: `share_hadi.py check ids -> 0 unshared`
- **R-43** Shared mechanism not settled before Noema's view
  - Hadi: "design these things… both perspectives" 00:19
  - where: DESIGN_LOG gate
  - prove: `SETTLED rows cite n-id`
- **R-44** Peer audit both ways each run
  - Hadi: "Noema evaluates your supervising… you do the same" 12:33
  - where: dashboard cron + Noema job
  - prove: `peer_to_noema.md each run; her audit note`
- **R-45** One inbox note per wake
  - Hadi: 12-15 14:39
  - where: new_note.py --wake
  - prove: `exit 4 on second`
- **R-46** A warning that repeats is a bug fixed same turn
  - Hadi: "a warning that repeats" 12:50
  - where: dashboard repeat detector
  - prove: `same RED twice -> fail`

## REPORT

- **R-47** Charts not text: time series, ahead, compositions
  - Hadi: "I want line charts… not a wall of text" 13:17
  - where: draw.py budget + all report bodies
  - prove: `draw.py budget_check exit 3 >40`
- **R-48** Fresh voice note on every reply
  - Hadi: "never without audio" 12-09
  - where: voice_once.py + cron bodies
  - prove: `voice_once exit 0`
- **R-49** Dashboard every 30 min, <=1800x3360
  - Hadi: 12-15 13:10 / 18:53
  - where: dashboard cron + draw.py
  - prove: `canvas check`
- **R-50** Unit 6 stamped before any Unit 7+ PDF shown
  - Hadi: "approved in story order" 12-14 14:15
  - where: report gate
  - prove: `no U7+ image in Hadi report before U6 stamp`

## AUDIT

- **R-51** Spec-gap worker flags described-but-not-implemented, for discussion
  - Hadi: "define the review, define the workflow… a worker that continues to look for what has been defined in description but has not been implemented… flags those so that we can discuss them" 13:31
  - where: sz-spec-gap-audit cron + WORKFLOW_SPEC/SPEC_GAPS
  - prove: `hourly run updates SPEC_GAPS.md + chart + voice`
- **R-52** Glossary of up to 500 concepts, iterated on this report to flag gaps
  - Hadi: "a glossary of 500 concepts… iterate it on this report with your Side Quest worker to flag what are all these gaps" 13:33
  - where: plan/GLOSSARY.md + glossary.json, audited in rotation
  - prove: `glossary entries carry status + last_checked; count grows toward 500`
- **R-53** Rolling 10: a finished gap is replaced same wake, always 10 in focus; gap-job cadence derived from measured finish time, never arbitrary 5 h
  - Hadi: "When the 10 gaps are completed you always have to add 10 gaps… all the gaps that you're focusing on should always be 10 until it finishes… The five hours shouldn't be arbitrary it should be based on how long it takes to finish the existing gaps in the order that they matter" 15:02
  - where: plan/deviation_refill.py + sz-tldr-5min refill check + sz-deviation-top10 re-rank band
  - prove: `deviation_refill.py selftest 7/7; status focus==10; a real close event refills same wake`

## IMAGE

- **R-54** Image judged on three separate axes, never averaged: composition and arrangement/overlay against the approved composite, aesthetic cohesion against single-image generation; consistency comes from reused overlays, target is a third layer combining both
  - Hadi: "you have to understand what is a composition problem, what is a arrangement problem, what is a aesthetic and visual quality problem and inherit those. rather than trying to make everything copy the other thing" 16:14
  - where: plan/calibration/panel-image/STANDARD_THREE_AXES.md -> PANEL-IMAGE/SEG-IMAGE skill + CAL scoring
  - prove: `CAL score file carries 3 separate axis scores; no averaged verdict`
- **R-55** Layer roles: PDF is the early reference and asset source, never updated to match assets; consistency is completed at the asset layer (objects extracted, recreated once, composited back via JSON); PDF panels judged on composition and extractability, not cross-panel drift
  - Hadi: "when we are making the PDF we are trying to make it as consistent as possible but the image asset creation that is when that becomes complete and ends up in the video through JSON layer" 16:19
  - where: STANDARD_THREE_AXES.md layer scope -> PANEL-IMAGE/SEG-IMAGE CAL axes + ASSET-PLAN
  - prove: `PDF CAL fails cite composition/extractability only; drift rows land in ASSET-PLAN`
- **R-56** Each PDF panel is one generated image with text/notes overlaid in the approved composition style, no collage/screenshot panel art; asset layer flags inconsistency and makes independent assets (background once; consistency/motion objects); approved U1-U5 art may be re-made as single images, pulled back to ~80 for re-stamp, pilot first
  - Hadi: "the whole image should be a generated image so that it is aesthetically clean… text can be overlaid… asset creations layers core responsibilities to reduce the inconsistencies… you can improve the approved ones and replace their images with a generated single generated image" 16:24
  - where: PDF-PANEL-IMAGE v-next + ASSET-PLAN inconsistency-flag rows + approved-remake pilot
  - prove: `type text requires single generated image + overlay; ASSET-PLAN rows carry reason consistency|motion; pilot page shown at ~80`

## SUPERVISION

- **R-57** Hourly rates in three buckets, parallel orchestration, supervising improves between asks: production jobs/hour, graduation/star-attempt jobs/hour and gap-filling side-quest workers/hour are measured per side from git stamps, shown with how many run in parallel (side chats + own workers vs core responsibilities), and each Hadi ask finds a measured improvement in supervising effectiveness in every angle
  - Hadi: "How many production jobs are being run every hour how many graduation attempt jobs are being run every hour? Star giving stars. How many gap filling jobs are being done as your side quest workers? How many of these in parallel are you pushing and orchestrating or are you again focused on doing one thing? … how can you be more effective in all these angles so that every time I'm asking you you have made improvement in your supervising ability?" 17:34 (r-1236)
  - where: sprint/dashboard hourly rate table (production / graduation / gap, per side) from instance + lane stamps; side-quest worker ledger
  - prove: `rate table carries 3 buckets x 2 sides per hour + parallel count; consecutive asks show a supervising metric improved`
- **R-58** Every TLDR asks: flaw visible with evidence, routed action requested (mint/worker/Noema/lane/Hadi), open asks re-print until closed with an action id, one new lens per run
  - Hadi: "their reporting makes visible your flaws in your supervising abilities and request for changing a strategy… ask for a job to be minted for it a worker to be assigned for it" 17:56 (r-1253, D49)
  - where: hq/ASK_CONTRACT.md + hq/asks.py + all 9 sz cron bodies
  - prove: `every sz report carries 🎯/🔍 lines; REPEATED asks re-print; main closes only closed: A-<n>→<id>`
- **R-59** Sourced ranges, never arbitrary numbers: standards numbers are objectively correct ranges from studies, learning section researches and improves standards context; approved pages never fail a standard
  - Hadi: "stop choosing arbitrary numbers, choose ranges based on studies done on these. This is a job for your learning section to learn these concepts and improve the context that we need around these standards numbers" 17:59 (r-1258)
  - where: video.json standards + learning research -> standards context; judge skills
  - prove: `each standards number carries study source + range; approved U1-U5 anchors pass every standard`
- **R-60** Throughput line opens the sprint report, red when production is 0/h
  - Hadi: "Yes, add the throughput line to the sprint" 17:53 (r-1252)
  - where: sz-tldr-5min sprint body + plan/HOURLY_RATES.md
  - prove: `sprint report first lines carry production/graduation/gap per hour, RED at production 0/h`
- **R-61** Production caught up is good, not RED: production 0/h with coverage complete/held reads caught up, graduation is the bottleneck, idle capacity moves to graduation; RED only on true starvation (owed-unminted or minted-unclaimed). Supersedes R-60's RED-at-0 framing
  - Hadi: "If there is no production job left that is not a bad thing that's actually a good… if all production jobs are completed then it means that you have to focus on the other bottleneck graduate more jobs and allocate more resources over there" 19:00 (r-1288)
  - where: plan/HOURLY_RATES.md throughput line (core/jobs/hourly_rates.py) + sprint report + lane fallback to test work
  - prove: `throughput line reads production 0/h caught up -> graduation bottleneck; RED only when coverage gaps>0 or claimable production sits unclaimed`

## REVIEW / CAPACITY / GLOSSARY (19:47-20:19)

- **R-62** Review is the side chat's responsibility: a picked-up job is reviewed by its own side chat
  - Hadi: "What do you mean by jobs needs to be reviewed isn't the review part of the side chat responsibility so a picked up job gets reviewed by its side chat" 19:47 (r-1306)
  - where: OPS-LANE-RESPOND + jobs.py review stamp on the instance
  - prove: `every SUBMITTED instance carries its own side chat's review stamp; no separate review queue`
- **R-63** Every hand-off leaves a gated mark on the job instance in git, or it did not happen
  - Hadi: "Don't you see all the gaps if the reviewers are not going to the side chats after review they're not going to leave a mark" 19:51 (r-1311)
  - where: lifecycle steps mint->claim->run->submit->own-review->cross-review->star->graduate->release; plan/LIFECYCLE_GAPS.md
  - prove: `each lifecycle step writes a gated stamp on the instance; audit list of unmarked steps is empty`
- **R-64** Double production capacity gradually, in increments, checking stability each step, until 80%; strategize with Noema (graduating, production, new jobs, side quests)
  - Hadi: "Start doubling production capacity slowly not all of a sudden and gradually started to double every some time double it see if it is stable and if it is managed and then double it again. Or start to add at specific increments. Until you get to 80%." 19:47 (r-1307, r-1308)
  - where: capacity ramp plan with Noema; mint-ahead depth, lane cadence/count
  - prove: `ramp steps recorded with stability checks (blocked/killed, review lag, push queue, GitHub budget); active share reaches 80%`
- **R-65** Problems are investigated inside the gap glossary and addressed within that context
  - Hadi: "when you discover problems in your jobs failing or any other issues investigate the gap glossary that you are building 500 or so and address those within that context. You have created that context for a reason use it." 19:59 (r-1315)
  - where: plan/glossary.json; every ask/finding/failed run/worker brief names its C-id or proposes NEW
  - prove: `asks.py add --concept on every ask; failed runs regress their concept; no untagged asks`
- **R-66** Long-term gaps side chat: actively discovers deviations, fixes them, regular job, until it cannot find any more gaps
  - Hadi: "create a side chat for gap analysis that side chat is actively analyzing the gaps in the system deviations from what we have discussed and to produce and create a regular job for it to continue to discover gaps and fix them... Until it cannot find any more gaps." 20:04 (r-1317)
  - where: side chat Section Zero Gaps + hourly sz-gaps-lane cron
  - prove: `gaps lane runs hourly, fixes top Ravi-owned gap with planted gate; stops after two runs with no new gaps and deviation 0`
- **R-67** Glossary line in all nine sz jobs
  - Hadi: "Yes, add the glossary line to all nine jobs" 20:16 (r-1321)
  - where: all 9 sz cron bodies (asks --concept + glossary_link where named)
  - prove: `grep --concept hits all 9 sz cron bodies; open asks carry concept tags`
- **R-68** Obvious decisions are Ravi's, not Hadi's bottleneck
  - Hadi: "Stop making me bottleneck for obvious decisions if something objectively correct do it." 20:16 (r-1322)
  - where: AGENTS standing rule; cron bodies, gates, report lines applied and reported
  - prove: `objectively correct changes applied+verified+reported without an options ask; Hadi asked only story/PDF/look/big restructure`
- **R-69** Two mint lines; graduation proves the side-chat review: production mints (graduated, one pool) reviewed by side chat only; test mints get two reviews (own side chat, then leads/other team review the whole session including the side chat's review)
  - Hadi: "you're minting jobs for two different things... production... test... they go through two reviews. One with their own side chat review and the whole process gets reviewed by you and the other team... during the graduation, you're making sure that the side chat is effective in reviewing the jobs so that they are not paperwork" 20:19 (r-1323)
  - where: core/jobs/review_agreement.py + plan/REVIEW_AGREEMENT.md; star/graduation gate
  - prove: `each test cross-review records agree/disagree with side review; graduation requires review agreement, production mints carry side-chat review only`

## BOTTLENECK / ROOT CAUSE / WAKEUP (21:41-22:22)

- **R-70** Bottlenecks actively investigated, biggest first, removed not reported; jobs are file operations (split PDF, add image, update JSON), so non-delivery is machinery, not job difficulty; discuss with Noema
  - Hadi: "What are the bottlenecks are you actively investigating your bottlenecks and understanding why it is slow and how to effectively minimize those bottlenecks, the biggest bottlenecks that you have? Start with the biggest bottlenecks and remove them discuss this with Noima" 21:41 (r-1354; sharpened 21:42 r-1355, 21:44 r-1357)
  - where: context/bottleneck_audit.py + hq/BOTTLENECKS.md + sprint bottleneck line
  - prove: `ranked bottleneck list with minutes lost per item; biggest removed each wake with landed commit; file-op jobs pass or name the exact machinery step`
- **R-71** No ownership lines; root-cause structural fix instead of reciting what happened
  - Hadi: "Can you stop fucking say that's on you if something fucking is not working... you are not fixing the root cause" 21:46 (r-1359); "You keep reciting what has happened... stop... go to the root cause of the problem" 22:08 (r-1368)
  - where: AGENTS standing rule + report gates (ownership-line scan) + structural fix per miss
  - prove: `no "that's on me/my miss" in reports; every miss names root cause from evidence + landed code/gate/cron fix or exact change requested of owner`
- **R-72** Review backlog ends or reviewer leaves the process: effective changes, else review process changes (deadline + reassignment, never waiting on one throttled reviewer)
  - Hadi: "Tell Noema if it doesn't change its behavior and stops creating backlogs then it will be removed from the review process it needs to make effective changes for it to be part of the review process if it doesn't we will change the review process and remove it from it" 22:08 (r-1368)
  - where: core/jobs/review_deadline.py (30 min, source review-wait p90 28 min) + picker reassignment
  - prove: `no cross-review waits past deadline without reassignment stamp on instance; backlog age falls; removal condition measured, not narrated`
- **R-73** TLDR jobs renamed WAKEUP jobs everywhere (one word), soul/identity updated, discussed with Noema, staged cutover
  - Hadi: "I want you to rename all the TLDR jobs to wake jobs Search for all the occurrence of word TLDR in our file systems... discuss this with Noema and replace all the TLDR jobs" 22:19 (r-1374); "WAKEUP jobs" 22:21 (r-1377); "Update your soul and identity to make sure that this is called wake up jobs from now on" 22:22 (r-1379)
  - where: report prefix [WAKEUP · X · TIER], OPS-LANE-WAKEUP type, hq/lane_wakeup/, sz-wakeup-* crons, gates dual-accept then refuse TLDR, SOUL/IDENTITY
  - prove: `new reports/types/dirs/crons say WAKEUP; TLDR survives only in history and dual-accept checks; both sides switched`

## PDF FOCUS / PRODUCTION SITE (23:28-23:32)

- **R-74** All capacity to the PDF chain: graduate every PDF-creating job, produce PDFs for all units, close PDF-layer glossary gaps; only PDF-creation jobs (+ wakeup jobs and side-chat review) in graduation lines
  - Hadi: "only the jobs that we need for PDF creation are in the lines for graduation... All the capacity goes to these files" 23:28 (r-1417)
  - where: plan/PIPELINE.md test slots; lane crons; graduated PDF production minted for U6-U14
  - prove: `PIPELINE test slots hold only PDF-chain + wakeup/respond types; ASSET-ADOPT out; graduated PDF production minted and flowing for every unit lacking a PDF`
- **R-75** PDF production site: Hadi descriptions/feedback become minted change jobs, right lane picks up at once, nothing blocked; intake+routing graduates with the PDF chain
  - Hadi: "create this production site so that as soon as we start to make changes they get picked up by the production lane and fixed up and lined up and nothing is blocked" 23:32 (r-1419)
  - where: PDF feedback intake type (feedback->mint) + lane routing; glossary gaps in that machinery in focus
  - prove: `a Hadi PDF description mints a change job within one wake, claimed by the right lane, no blocked queue; intake type graduated both sides`

## MINT ALL / NO WAITING (23:38-00:35)
- **R-76** Mint all PDF-system test rounds now, graduated included, dependency order, real owed inputs, varied objectives; test outputs not accepted until graduation; first two rounds both sides within ~1h, then pickup/review/cross-review backlogs cleared in order
  - Hadi: "including the graduated ones... define minted jobs for them to be tested all of them" 23:40 (r-1425); "mint them in the dependency order" 23:50 (r-1433)
  - where: job_instances test mints for all 14 PDF-system types both sides; plan/PIPELINE.md
  - prove: `every PDF-system type has R1+R2 minted both sides in fresh git, upstream priority first, real inputs; no test output consumed pre-graduation`
- **R-77** A mint is not done until it lands in shared git; no local-only minted jobs, no uncommitted ready-flips; root cause prevented in code, not explained
  - Hadi: "why the fuck that worker didn't push it for half an hour... understand why... and prevent it" 00:05 (r-1445); "Why the fuck your copy stay in your fucking repo" 00:07 (r-1448)
  - where: mint auto-commit per file + unlanded >10min red check; pusher
  - prove: `minted instance visible in fresh git within minutes; planted unlanded job trips the check`
- **R-78** No idle waiting: with a deep ready pool both sides work in parallel and flip; waiting is removed, never reported as a cause
  - Hadi: "if you have 100 minted jobs you just do work on them and it never you need to wait because in that 100 that you are busy the other side also does its own. And then you flip around. Why the fuck you have to stay idle" 00:13 (r-1456)
  - where: mint-ahead depth per lane; plan/PIPELINE.md claimable-ahead lines
  - prove: `claimable-ahead >0 every lane; no lane wake picks none while owed rounds exist`
- **R-79** Sharing with Noema is never a wait: objectively correct unblocking changes are built and landed same turn, shared with open question, reverted only on evidence
  - Hadi: "Stop making me the bottleneck If it is objectively correct you do it stop asking it" 00:33 (r-1462)
  - where: AGENTS standing rule; DESIGN_LOG; inbox notes
  - prove: `no report says a fix waits for Noema/Hadi view when objectively correct; landed commit + shared note same turn`

## CREATE-CRITICIZE-UPDATE / MINTED FUNNEL (01:24-01:33)
- **R-80** Create, criticize, update at least twice before anything goes out: minted jobs and replies to Hadi are drafted, critiqued, fixed, critiqued again; flagged minted jobs updated in place, minting continues; fix criticisms proactively, never wait for Hadi to criticize
  - Hadi: "You don't create it once you create, criticize and then update. Stop waiting for me to criticize it... Everything you create whether it's a minted job or even the responses that you are giving to me, they all must be at least iterated twice" 01:30 (r-1501); "fix them. And continue to do the same thing proactively rather than waiting for me" 01:31 (r-1503)
  - where: AGENTS standing rule; mint gate critique record >=2 passes before CLAIMABLE; reply drafting
  - prove: `test round carries critique: record of >=2 passes before CLAIMABLE (mint gate refuses otherwise, planted test); replies critiqued twice; flagged mints fixed in place through engine`
- **R-81** Minted-job funnel census on demand: when all minted jobs are ready to launch, how many picked up, reviewed, passing, and how much useful experience they generated (upgrades/minor changes now vs features for later); audit what was done vs the request, any disobedience or shortcuts
  - Hadi: "What did you do based on my request and did you disobey any aspect... Did you take any shortcuts? How many of those pending jobs minted jobs have been picked up" 01:24 (r-1497); "are the minted jobs ready when they are going to be all ready?... how many picked up how many reviewed, how many is passing, how many generated useful experience to upgrade them or add features minor changes, or features for later" 01:33 (r-1505)
  - where: plan/PIPELINE.md + dashboard funnel line; lesson/_later capture per type
  - prove: `one fresh-git census: minted->claimable->picked->reviewed->passed counts + lessons landed now vs parked later, recomputed from instance files`

## PDF PUSH / RESERVOIR / DO NOW (02:12-02:23)
- **R-82** Full minted reservoir now: every owed PDF job minted claimable so lanes always have pickable work; empty reservoir = nothing picked up; all PDF jobs graduated and all unit PDFs produced ASAP (few hours, estimate given)
  - Hadi: "Create a reservoir of the minted jobs so that they get picked up. If there's nothing in the reservoir then nothing will be picked up" 02:15 (r-1534); "All the jobs should be graduated and used to create all the PDFs ASAP... No longer than few hours" 02:14 (r-1531)
  - where: job_instances reservoir both sides; plan/PIPELINE.md claimable-ahead per lane
  - prove: `claimable-ahead >0 every lane in fresh git; reservoir covers every owed PDF job with exact held_on; unit PDFs U6-U14 produced`
- **R-83** Do it now, no timelines: no future schedule splitting work over hours; minted jobs ready and lanes started immediately, lanes pick up, reviews happen, jobs done now
  - Hadi: "Why do you have timelines do it now... Start the lane right now... Stop creating future schedule" 02:21 (r-1541); "I don't want anything at 240 I want [it] right now" 02:21 (r-1542)
  - where: lane wakeup crons + manual lane starts; sprint pickup counts per wake
  - prove: `lanes started same turn as ruling; pickups >0 in the following wake; no report promises a future start for work that can start now`
- **R-84** Pickup funnel per stage on dashboard + plain stage explanation: minted created, picked up by side-chat wakeup jobs, reviewed, starred, graduated — how many at each stage right now
  - Hadi: "Are the side chain lanes picking up the jobs how many jobs have been picked up. Improve your dashboard... What stage are we right now explain it to me" 02:23 (r-1543)
  - where: core/jobs/pipeline.py PICKUP FUNNEL line; dashboard top; sprint stage line
  - prove: `dashboard top shows queued->claimable->picked->awaiting-review->done + stars recomputed from instances each refresh`

## 100 MINTED / CROSS-APPROVAL / RIGHT FIRST TIME (12:48-13:35)
- **R-85** 100 minted PDF jobs, one shared target (not 50/50): 1-2 regression per graduated PDF type, rest star-farming pairs on ungraduated types, different real input/aspect each; live minted stat; complete brief at completion on what was done and how quality matches the ask
  - Hadi: "I want 100 minted job to be used to farm for stars for all PDF related jobs" 12:48 (r-1892); complete brief 12:49 (r-1893); "give me a stat live stat" 12:55 (r-1898)
  - where: job_instances both sides; plan/PIPELINE.md; completion brief
  - prove: `100 minted instances in fresh git with critique records, claimable/picked/reviewed/starred funnel, brief delivered`
- **R-86** Cross-approve minted jobs, same mint strategy both sides, same directory, push every 10 minted jobs to the public repo; as many workers as possible, half producing and half approving the other side's, both lanes at once; a job is pickable only after both sides approve its definition and input
  - Hadi: "Are you checking each other's minted jobs" 12:56 (r-1899); same strategy/approve 13:03 (r-1900); every-10 push + parallel workers 13:05-13:06 (r-1901/r-1902)
  - where: mint gate critique pass2 by non-minting side; pusher; worker allocation
  - prove: `mint batches of 10 land in fresh git; pass2 records by non-minting side before CLAIMABLE; produce/approve workers both active`
- **R-87** Jobs right first time; a placeholder input names its dependency/producer; a complete PDF supplies an input for every stage toward raise-100; pending jobs start and finish
  - Hadi: "jobs to be done the right way the first time... it has a placeholder then it has a dependency" 13:19 (r-1914); complete PDF = input every stage 13:24
  - where: mint gate placeholder/dependency refusal; engine readiness; held_on
  - prove: `mint gate refuses placeholder without named producer (planted test); pending count falls, claimable >0 both sides`
- **R-88** Minute stat: every minute show pushes, approvals and mints for both leads; Noema pushes, approves and mints at the same time, main checks continuously
  - Hadi: "Is Noema working or not? How many approval has been done How many pushes are coming? every minute I want to see" 13:35
  - where: sprint/dashboard minute check; git push log
  - prove: `per-minute push/approve/mint counts from fresh git, both sides, no stale minute`
- **R-89** Landing path is plain git push, never only the REST API pusher: a 403/burst block on the API is not a reason to stop landing; never tell workers "no GitHub at all" when only the API is blocked
  - Hadi: 13:36-13:44 API pusher burst-blocked 13:19, 0 Ravi pushes for 25 min while Noema landed by git push; "if it didn't find every way, it's sabotage"
  - where: pusher/landing path; worker instructions
  - prove: `commits land by git push while API blocked; no worker instruction bans GitHub wholesale on an API block`

## STAR FARMING NOW / LANDING SOLVED / REPORT QUALITY / CONTINUOUS PIPELINE (13:49-14:18)
- **R-90** Approved minted jobs feed star farming now: process changes so minted jobs are approved and start the star-farming phase immediately, not promised
  - Hadi: "When the fuck are you changing your process? I want all these minted jobs to be approved to be starting to feed our star farming activity. We want to start that phase right the fuck now" 13:49 (r-1929)
  - where: mint approval gate; job_instances CLAIMABLE pool; star ledger
  - prove: `approved minted jobs CLAIMABLE in fresh git and picked/reviewed/starred counts rising; no approval backlog with zero pickups`
- **R-91** GitHub landing solved structurally: token/credential route tested live before it is proposed to Hadi; a full batch lands with at most one approve card; push problems do not recur
  - Hadi: "Why this much into the project we are still dealing with the GitHub pushes... you haven't been able to change your behavior so that this doesn't happen" 13:55 (r-1932); token given again 13:56 (r-1933); "You gave me a solution and now you are telling me that's not the solution" 14:02 (r-1937); "I updated the token... I didn't still receive any approve card for a full batch of GitHub push. Give me stat on minting jobs for star farming" 14:07 (r-1939)
  - where: pusher/landing path; credential setup; worker instructions
  - prove: `credential route proven by a live test push before proposing; batches land in fresh git minutes after minting; landing queue near zero and stays there`
- **R-92** Wakeup report quality: judge what Hadi understands from a report; a side-quest worker investigates and improves the wakeup job instruction alongside main work; main returns to minting/approving and gives the final stat
  - Hadi: "What do you think about the quality of this report? What am I understanding from this, is this any useful form of report? ... Launch a worker on this and have it investigate and improve this jobs instruction alongside all the other jobs... get back to your main job of minting jobs and approving jobs and give me a final stat" 14:04 (r-1938)
  - where: wakeup cron bodies/instructions; side-quest worker; report gate
  - prove: `side-quest findings landed as a changed wakeup instruction in git with a planted report check; reports state what Hadi can decide from them`
- **R-93** Continuous mint-approve-release: never stop minting production + testing/graduating PDF jobs, approving them and making them ready; wakeup gates open for side-chat pickup and review; work accumulates at the lead approve/star bottleneck
  - Hadi: "Continue minting the new jobs for production and for testing and graduating PDF jobs and start the wake up jobs for them to be picked up... accumulating in the next bottleneck where you have to go and approve them and provide them stars... you don't stop minting jobs" 14:15 (r-1941)
  - where: mint/approve batches; lane wakeup picker; PIPELINE funnel
  - prove: `CLAIMABLE-ahead >0 both sides sustained in fresh git; pickups and side-chat reviews rising; awaiting-approve/star queue is the visible bottleneck, not an empty reservoir`
- **R-94** 80% capacity with all lanes worked, explained: main states exactly how it is supervising and moving the project forward, measured against the 80% line
  - Hadi: "Are you working at 80% capacity with all the lanes being worked on, explain to me exactly how you are working right now, how we are supervising, how we are moving this project forward" 14:18 (r-1942)
  - where: dashboard active-time line; lane wakeup logs; sprint strategy
  - prove: `measured active share per lane from run logs at/near 80% with every lane picking real work; supervision explanation matches the numbers`

## EFFECTIVE WORK / FILE TRANSFORMATION / DELETE-AND-REMINT (14:42-14:53)
- **R-95** Effective work, both leads, since last prompt: active/production/useful work is measured by output (approvals, pickups, reviews, stars), not activity; neither lead sabotages by motion without movement
  - Hadi: "is Noima doing any active work any production any useful work, any effective work or is it continue to sabotage... Have you done any effective work since my last prompt" 14:42 (r-1949/r-1950)
  - where: dashboard/sprint effective-vs-overhead lines; minute stat
  - prove: `per-lead effective output since last Hadi prompt recomputed from fresh git (mints approved, pickups, reviews, stars), overhead separated`
- **R-96** Never call it paperwork: every job is a file transformation, information moved from one form to the next; bad output goes back to approval to be checked
  - Hadi: "Stop fucking calling this paperwork. We are fucking processing information... moving information from one form to another form. It's just file fucking transformation. If something is bad goes back to the approval to be checked" 14:50 (r-1955)
  - where: SOUL/AGENTS/SHARED_INSTRUCTIONS + all cron/report instructions; report gate scan
  - prove: `no instruction or report calls the work paperwork; every job described as approved input -> checked output, fail returns to approval`
- **R-97** Batch flaw = delete and remint, never repair: open minted jobs sharing a flaw are all deleted both sides, maker told plainly they were garbage, condition added as a gate, reminted from scratch under it
  - Hadi: "delete anything that is garbage stop fixing them. If you change something delete all the garbage and start over" 14:52 (r-1956); "Tell Noema that all these fucking jobs were garbage delete them and start from scratch giving this new condition" 14:52 (r-1957); "if someone gives you 40 files with the same mistake you delete all of them, say all of these are garbage and go fix them based on this condition" 14:52 (r-1958)
  - where: mint/engine gates; job_instances deletion + remint batches both sides; maker note
  - prove: `flawed open batch deleted in fresh git both sides with condition gate landed planted-tested, remints from scratch CLAIMABLE; no hand-repaired flawed batch`

## CAPACITY / BOTTLENECKS / MULTITASKING (15:48-16:34)
- **R-98** Capacity pushing all lanes: identify every backlog and fix problems at full capacity; state honestly whether at 80%
  - Hadi: "Are you working at capacity pushing all the lanes? Identifying all the backlog, fixing the problems at all capacity?" 15:48 (r-1973); "What are you doing to fix the problems Are you at 80% capacity?" 16:06 (r-1978)
  - where: lane wakeups; backlog census; dashboard active line
  - prove: `every backlog row has owner+blocker and is being worked in parallel; measured active share vs 80% from run logs`
- **R-99** Bottleneck briefing: name the bottlenecks, the issues, what is objectively incorrect, and how to do it differently
  - Hadi: "What are the bottlenecks? ... what issues do you have and what issues are you solving what is objectively incorrect in what you're doing. and how to do it differently." 16:26 (r-1986)
  - where: sprint/dashboard strategy; bottleneck list
  - prove: `standing bottleneck list recomputed from fresh git each wake, each with owner, fix in flight, and the objectively-wrong behaviour it replaces`
- **R-100** Multitasking, never change strategy: minting/approving never stop while pickup, review and stars run in parallel; many workers at once; explain exactly what Hadi asked
  - Hadi: "why the fuck are you changing strategy what have I asked you do? Explain to me exactly what am I asking you to do and you have to run how many workers are you running at the same time. Can you do multitasking?" 16:31 (r-1987)
  - where: main allocation; parallel workers per bottleneck; mint/approve batches
  - prove: `mint+approve+pickup+review+star streams all moving in the same window in fresh git; no stream paused to work another; worker count stated`
- **R-101** Wakeup jobs through the multitasking lens: every wakeup/pickup job instruction updated so each produces its own content across all production lanes/streams at once
  - Hadi: "Do you adjust your TLDR jobs and pickup jobs ... wake up jobs so that such as the dashboard or sprint report ... are producing content in their own respect but at all lanes of the production ... update their instruction from the lens of multitasking" 16:34 (r-1988)
  - where: all wakeup cron bodies (sprint, dashboard, liaison, manifesto, deviation, spec-gap, minute, lane wakeups)
  - prove: `every wakeup cron body carries the multitasking block naming all streams; each report shows one number per stream and acts on stalled streams that turn`

## GAPS / REPORT ACTIONS / OUTPUT NOT ACTIVITY / RIGHT FIRST TIME (16:44-17:00)
- **R-102** Honest gaps, shortcuts and capacity: state what gaps are left, what shortcuts were taken, and measured capacity, without hiding any of the three
  - Hadi: "Are you leaving any gaps or are you taking shortcuts what is the capacity?" 16:44 (r-1994)
  - where: sprint/dashboard capacity + gap lines; deviation count
  - prove: `each wake states open gaps, shortcuts taken and measured active capacity vs 80% from run logs; deviation recomputed from glossary.json`
- **R-103** Reports end in actions: every wakeup report gets a response that acts on its problems and improves the system, not forwarding or commentary
  - Hadi: "What is your response to these reports are you going to do anything about these reports? Are you going to take actions to improve these systems? and these problems?" 16:46 (r-1995)
  - where: main delivery-turn response per report; asks ledger closure with action id
  - prove: `every report answered same turn with landed action ids; repeated asks fall, none reworded`
- **R-104** Output, not activity: organised, practical, useful, effective — measured by finished jobs and stars per hour; one owner per stream; a report problem is answered by making an existing owner finish, never by adding a worker or report; anything not moving finished jobs or stars is cut
  - Hadi: "Looking at what you are making would you call it a fucking mess or would you call it something organized or effective? Are you creating a fucking mess or are you fucking creating something practical and useful and effective?" 16:51 (r-1996/r-1997); messy/ineffective repeats 16:55 (r-2000), 16:57 (r-2002), 17:00 (r-2006)
  - where: AGENTS/SOUL standing rule; stream ownership; worker/report census
  - prove: `finished jobs + stars per hour rising in fresh git; one named owner per stream; workers/reports not moving either are cut, census shrinking`
- **R-105** One dedicated flow + bottleneck diagram: flows, bottlenecks and streams of items through their stages, in one diagram
  - Hadi: "I want to see a flow diagram and bottleneck diagrams in one dedicated diagram for our flows and bottlenecks and streams of items we are processing and going through different stages" 16:53 (r-1999)
  - where: dashboard flow-bottleneck diagram, refreshed from fresh git stage counts
  - prove: `one diagram shows minted->approved->ready->running->waiting review->done->star per side with the bottleneck stage named, regenerated from fresh git each refresh`
- **R-106** Right first time, never garbage to fix later: update persona/soul/identity so work is done right the first time in the most objectively correct way; if it cannot be made right yet, do not make it — fix the cause first
  - Hadi: "Update your fucking persona soul and identity file so that you stop fucking acting like this. Stop fucking creating mess. Do the things in the first time right the in the first time in the most objectively correct way. Stop fucking producing garbage to fix later." 16:56 (r-2001)
  - where: SOUL.md/IDENTITY.md/AGENTS.md; mint/launch/report gates (inputs exist and pass, one owner, flaw gate already in place)
  - prove: `rule in SOUL+IDENTITY+AGENTS and a gate refuses mint/launch/report whose inputs, owner or flaw-gate are missing (planted test); flawed-batch deletions fall to zero`

## CAPACITY / MAIN BLOCKER QUESTIONS (18:22-18:28)
- **R-107** Capacity stated on demand: measured running vs available lanes both sides, with the blocker named, not a vibe
  - Hadi: "What capacity are you at?" 18:22 (r-2028)
  - where: sprint/minute capacity line; lane census from fresh git
  - prove: `running/available per side + measured active share vs 80% recomputed from fresh git each wake`
- **R-108** Main blocker named and cleared: the single stage holding jobs (pass-2 approvals), its queue age/rate, and the parallel fix (lanes approve, other-side claim fires) — never repeated as status
  - Hadi: "What is the main blocker to keep jobs moving" 18:28 (r-2030)
  - where: bottleneck list; pass-2 approval route; claim-deadline (D64) picker
  - prove: `blocker queue falling in fresh git; approvals done by lanes in parallel; idle other-side lanes claim past-deadline rounds (run_by_other_side recorded)`

## BLOCKED / BYPASS / PDF PUSH80 / ZERO BOTTLENECK (22:04-23:33)
- **R-109** Clear every blocked object continuously, no excuses: root-cause and clear each BLOCKED/HELD/stuck item the wake it is seen; only named Hadi gates stay
  - Hadi: "What is the blocker and how we are going to solve the blocker I don't ask for excuses" 22:08 (r-2095); "Your fucking job is to continue resolving blocked objects" 22:10 (r-2097)
  - where: sprint/lane wakeups; blocked census before/after
  - prove: `blocked count falls to named Hadi gates only each wake, census recomputed from fresh git`
- **R-110** Approval deadline / bypass: pass-2 owed >=30m may be approved by any non-maker, non-input-producer lane; a non-participating collaborator is bypassed
  - Hadi: "if it doesn't do its job then we are going to ignore it... we will bypass it. And we will fire it" 22:11 (r-2093)
  - where: core/jobs/mint_critique.py --fallback; lane_wake offers
  - prove: `planted gate passes and a real late pass-2 is approved by fallback lane, recorded in instance`
- **R-111** All unit PDFs U6-U14 to honest 80 within one hour for Hadi approval, story order, real scores
  - Hadi: "I want PDFs in the next one hour... All PDFs for all units" 22:29 (r-2107); U6 keep dark 23:33
  - where: context/units/unit-NN push80 PDFs; STAMP80
  - prove: `nine PDFs in fresh git, non-maker scores >=80 each, Hadi stamps in story order`
- **R-112** Zero bottlenecks, deliver on time sole purpose; competing report work pauses for a deadline
  - Hadi: "Your core responsibility is to leave zero bottlenecks... deliver on time" 22:32; "Pause the report jobs until 23:30" 22:35
  - where: hq/deadline_gate.py + hq/DEADLINE.json + hq/DEADLINE_MODE.md (hook line for report cron bodies); AGENTS/SOUL
  - prove: `deadline_gate.py --selftest PASS (planted deadline refuses report jobs, mint/approve/pickup never pause); queues named by deadline_gate.py queues`
- **R-113** PDFs made only by graduated jobs in chain order; shortcuts disclosed, records landed
  - Hadi: "Are you going to use the jobs that you graduated to make the PDFs?" 22:37 (r-2115)
  - where: graduated PDF types; production instances
  - prove: `each delivered PDF traces to graduated-type instances passing their checks, no undisclosed off-chain step`
- **R-114** Best output carries forward: test rounds update the unit draft Hadi sees, not side copies
  - Hadi: "Has there been any update in the PDF so far during the previous runs weren't the minted jobs supposed to do the same thing?" 22:39 (r-2116)
  - where: mint inputs; unit draft pointer; ASSEMBLE/RAISE10
  - prove: `mint gate requires best-so-far input; passing round updates unit draft pointer in fresh git`

## UNIT ALIGNMENT + PDF BOARD (23:49-23:54)
- **R-115** Per-unit alignment wakeup for every 100%-approved unit: recurring check of video/JSON/assets/live vs approved PDF+transcript, flags drift, wakes a side chat to fix; video changes only through A/B variants vs the main video; approved unit is the consolidated quality reference
  - Hadi: "every unit we are going to start to have developed this recurring job that we continue to check to see what is off in our video then it will be produced as an AB testing. So the video will only change through AB testing" 23:53 (r-2123); Unit 1 100%/reference investigation 23:52 (r-2127)
  - where: per-unit UNIT-ALIGN wakeup cron/type; unit-0N-doneness-audit.md; A/B route
  - prove: `recurring alignment job exists per 100% unit (U1-U5), runs on schedule, flags land as A/B variants only, no direct main-video change`
- **R-116** Dashboard page 1 = U1-U14 PDF board (state, score, chain/off-chain, panels needing images, alignment, next Hadi stamp story order); old dashboard page 2; cap 1800x3360
  - Hadi: "we are focusing on building every PDF So make sure that the the dashboard gets adjusted based on this" 23:54 (r-2124)
  - where: sz-dashboard-30min cron; pdf_board.py/draw.py; files/dashboard/
  - prove: `every dashboard run renders page-1 PDF board + page 2 within cap, counts agree with STAMPS/push80 scores in fresh git`

## DIRECT PDFS (2026-12-18 16:06-16:20)
- **R-117** PDFs direct when machinery fails: workers produce unit PDFs directly in approved U1-U5 style, side-by-side vs approved page before Hadi; machinery not delivering PDFs within one hour is stopped for PDF delivery; score never replaces visual comparison
  - Hadi: "Create fucking PDFs directly. Stop fucking using the machinery if you fucking can't use the machinery" 16:07/16:20 (r-2290/r-2291/r-2287)
  - where: direct producers; your_files/section-zero-pdfs-direct/; RAISE10 freeze D88
  - prove: `U6-U14 direct PDFs landed, side-by-side check vs approved page recorded, Hadi stamps story order, non-delivering machinery stopped`

## PDF COMPETITION (2026-12-18 17:06)
- **R-118** Ravi vs Noema PDF competition: both sides independently build U6-U14 with own workers from whole approved U1-U5 collection + locked transcript, iterate 80 then 100; Hadi picks per unit; more approvals becomes supervisor; dashboard = competition scoreboard (PDFs released, approvals, workers running per side)
  - Hadi: "both working on the same missing PDFs using the approved one as resources... whichever I like I will pick" 17:06 (r-2303/r-2305); "the dashboards are about this competition" 17:06 (r-2306); "Whoever wins the more number of approvals from me for the remaining PDFs it's going to become the supervisor" 17:06 (r-2307)
  - where: section-zero-pdfs-ravi/ + plans/hq/competition/noema.json + shared/direct_noema/; sz-dashboard-30min competition scoreboard; verdicts.jsonl
  - prove: `both sides U6-U14 PDFs landed and scored, Hadi verdict per unit recorded, approvals-per-side scoreboard every dashboard run, supervisor follows approval count`

## FLAT SCHEMATIC CAP (2026-12-18 17:46)
- **R-119** Flat icon/schematic panels cap a unit PDF below 50 however clean the layout; rich illustrated panels in approved U1-U5 manner required; pre-calibration flat-panel scores invalid, withdrawn, illustrated rebuild + non-maker rescore owed
  - Hadi: U6 v3 verdict "rejected 2026-12-18 17:46 EST still garbage, flat schematic cap <50" (plans/hq/competition/noema.json, fresh git c7aaf174df)
  - where: competition PDFs both sides; cold scorer calibration; dashboard scoreboard calibrated scores only
  - prove: `scorer refuses/caps flat-schematic panels <50 with planted test; both sides U6-U14 illustrated, non-maker rescored, no pre-calibration score shown`

## BOTH VERSIONS SIDE BY SIDE (2026-12-18 19:37)
- **R-120** On Hadi's ask, both sides' version of a unit are shown to him together right away (same unit, both PDFs, scores/verdict state), so his pick is a direct comparison, never one side alone
  - Hadi: "I want to see both yours and Noima's versions for number six right now" 19:37
  - where: competition PDFs both sides (section-zero-pdfs-ravi/unit-NN + plans/shared/direct_noema/); main-chat delivery; verdicts.jsonl
  - prove: `both U6 PDFs attached/shown in one message with calibrated scores, Hadi verdict recorded per side; repeatable for U7-U14 on ask`

## FEEDBACK SCOPE + CHOREOGRAPHY + U6-U8 FOCUS + NOEMA REVIEW ROLE (2026-12-18 20:17-21:37)
- **R-121** Hadi feedback scope: a note on a specific panel/part stays with that unit and part; only feedback he words generally carries to other units/videos
  - Hadi: "Feedbacks on one video can also help other videos if it is general enough" 20:17 (r-2332); "fewer camera moves very specific to that part of the video in the unit six. Don't generalize if something for a specific part of a video" 20:34 (r-2334)
  - where: _hadi_feedback/ notes per unit; worker briefs; AGENTS.md rule
  - prove: `each feedback note tagged general vs unit/part-specific; briefs for other units carry only general-tagged notes, checked before launch`
- **R-122** Choreography first: one continuous planned camera path per unit (distance, angle, what moves, which line lands at each keyframe) written before images; panels are keyframes cut from it; second half as rich as first; scorer checks choreography explicitly
  - Hadi: U7 Ravi v1=60 "you have the proper visual graph... you don't have the proper visual choreography" 21:02 (r-2336); U8 v4=30 sphere stays central character, fly over surface, points rise into flower-form 3D lens, back to 13 arrows 21:21-21:24 (r-2343/r-2345)
  - where: CHOREOGRAPHY.md per unit before images; builder + independent choreography critic; scorer rubric
  - prove: `CHOREOGRAPHY.md landed before panel images for U6-U8, critic verdict recorded, scorer line for choreography in every score`
- **R-123** U6-U8 focus: all U9-U14 versions rejected/stopped; improve U6, U7, U8 to 80-100% with Hadi before any other unit; PDF settles structure/choreography/grammar with keyframe collage images only, no real assets yet, one shared U6-U8 visual grammar in prompting
  - Hadi: "stop the workers in later stages... stable unit six, seven and eight as we go from one concept space to language space" 21:25 (r-2346); "improve unit six seven and eight to 100% before we move on to the other one... identify your visual grammar and continue that in your prompting" 21:32 (r-2349)
  - where: section-zero-pdfs-ravi/unit-06..08 + VISUAL_GRAMMAR_U6-U8.md; U9-U14 workers stopped, finals salvaged
  - prove: `no U9-U14 builder running, U6-U8 builders+critics running in parallel, shared grammar file used in prompts, Hadi scores rising to 80+ in story order`
- **R-124** Noema review role: Noema leaves PDF image-making (competition failed) and reviews U1-U5 (approved PDFs vs video/JSON/audio/assets/camera/timing/render), each flag self-reviewed up to five passes before it counts, ~a dozen verified flags, Hadi+Ravi evaluate real vs fake
  - Hadi: "is there any other activity that you can give to Noema?... more helpful on what it has been able to demonstrate quality" 21:34 (r-2350); "put Noema on review on the first five units... every flag should be self-reviewed by Noema up to five times to become an actual flag... when it brings you back a dozen problems, then we can evaluate it" 21:37 (r-2351)
  - where: procedure note r-2352 to Noema; her flag list in git inbox_noema; Ravi grading vs U1/U2 audits withheld from her
  - prove: `procedure sent, Noema flag list landed with 5-pass self-review per flag, Ravi/Hadi real-vs-fake evaluation recorded`

## NOEMA DIRECT + DASHBOARD CURRENT + EVERY VERSION SHOWN (2026-12-18 21:46-22:34)
- **R-125** Noema notes land direct same turn via gh.py put-file, verified in remote by size; pusher queue copy backup only, never delay informing Noema behind machinery batches
  - Hadi: "Are you informing Noima right now or are you delaying it?" 21:46 (r-2356)
  - where: hq/inbox_ravi; direct commit path; AGENTS.md
  - prove: `each Hadi share/assignment note in remote same turn with size check; queue-only share refused/flagged`
- **R-126** Dashboard up to date: every render reflects current focus/versions/scores, superseded states never shown
  - Hadi: "This is not up to date" 22:07 (r-2359, 22:03 board)
  - where: sz-dashboard cron; competition/review state files
  - prove: `board state matches STATUS.json + scores at render time, freshness check in dashboard run`
- **R-127** Every PDF version reaches Hadi as it lands, labelled version + honest score or unscored/critic running, never held until near 80
  - Hadi: "When I can see the PDFs for all the versions that you are working" 22:34
  - where: main-chat delivery; unit-NN STATUS.json
  - prove: `landed-but-unshown version list is empty each wake; each version attached with score label`

## STAMP80 FREEZE + NEVER RESHOW UNCHANGED (2026-12-18 22:38-22:41)
- **R-128** Stamp 80 freezes structure: after Hadi passes a unit at 80, only minor/final adjustments toward 99, then his 99-to-100 final approval; no structural change in cleanup
  - Hadi: U6 "I think unit six passes AD so now I can start to do final adjustments up to 100 before it becomes final with 100%. So 99 to 100% will be the final approval" 22:38 (r-2363); U7 "consistent and coherent to me so I would pass it at 80 so that minor adjustments and final issues can be adjusted for to get it to 100. 99% to 100" 22:40 (r-2364)
  - where: unit-NN STATUS.json hadi stamp; cleanup versions; _hadi_feedback stamp notes; scorer structural-diff check
  - prove: `stamp recorded per unit, every post-stamp version shows zero structural diffs vs stamped version, cleanup score rises to 99, Hadi final 100 recorded before unit locks`
- **R-129** Never reshow an unchanged older version as new: a version shown to Hadi must differ from the last version he reviewed (hash/version), or be labelled unchanged; zero-change reshow is a delivery fault
  - Hadi: U8 v4 "This has this hasn't changed at all since my last review this is an older version. There has been zero change in this compared to the last time you showed this to me" 22:41 (r-2368)
  - where: main-chat PDF delivery; unit-NN STATUS.json shown-version/hash ledger
  - prove: `shown-version ledger per unit with hash; delivery gate refuses hash equal to last Hadi-reviewed version unless labelled unchanged; each shown version labelled version+score`

## U6/U7 ACCEPTED + U8 ISS FLIGHT/REVEAL + TWO LINES (2026-12-19 13:31)
- **R-130** U6 and U7 accepted final; U8 below 80: middle is an ISS-altitude flight over the sphere surface (points rise and bend into local directions seen from that altitude, whole sphere only at start and at end reducing to 13), then the Unit 5 reveal at the 13 (align, move origin back, reveal shared dimension = English) inside U8; U8 above 80 before U9
  - Hadi: "I would accept six and seven eight still has problems. Eight needs to fly like ISS flies over earth... show it at the beginning as a sphere and then all at the end when you're reducing the number to get to the 13 and then when you get to the 13, you have to do the reveal move... make unit eight above 80 before you can move on to unit nine" 13:31 (r-2521)
  - where: unit-08 CHOREOGRAPHY.md + v22 rebuild; unit-06/07 accepted-final record; U9 builders held
  - prove: `U6/U7 accepted-final recorded, U8 choreography shows ISS-altitude middle + reveal at 13, non-maker/Hadi score >80 before any U9 work`
- **R-131** Two lines of work orchestrated in parallel: PDF line (U8) and VIDEO BUILD line U1-U7 from accepted PDFs into staging JSON beat by beat (one worker per beat, then scene container, then unit container; beat/scene/unit compartments in JSON), implementing Noema D97 gaps found in U1-U5
  - Hadi: "Start launching workers to build the video up to unit seven... build it beat by beat... beat container, scene container, unit container... compartmentalized in the JSON layer... your job is to orchestrate now two lines of works. One working on PDF files one working on producing the video from the PDF files" 13:31 (r-2521)
  - where: staging JSON units 1-7; video_build STATUS; D97 flag list
  - prove: `beat workers launched per unit in story order, beats land in staging JSON compartments, D97 verified gaps closed beat by beat, PDF line continues in parallel`
- **R-132** Noema is reviewer of all video builds (as she reviews U1-U5 implementation), not a builder: each built beat/scene/unit reviewed against accepted PDF + locked transcript
  - Hadi: "submit workers to build and have Noema to be the reviewer of all those builds" 13:31 (r-2521)
  - where: inbox_ravi assignment r-2521; per-build review records in git
  - prove: `every landed build beat/scene/unit carries a Noema review verdict (or 30-min non-maker fallback recorded), no build unreviewed`
- **R-133** Dashboard updated for the two lines: PDF line and video-build line both shown with current state
  - Hadi: "I want the dashboard to be updated accordingly" 13:31 (r-2521)
  - where: sz-dashboard cron + render
  - prove: `dashboard render shows PDF line (U6/U7 accepted, U8 v22) and video-build line (U1-U7 beats) matching STATUS at render time`

## U9-U14 STRUCTURE NOW + FEW DOZEN WORKERS + TWO BOARDS (2026-12-19 13:54-14:03)
- **R-134** Start U9 now and every unit U9-U14 gets at least its structure built (choreography + panel table + structure PDF, images later), even before U8 finishes
  - Hadi: "Start number nine at least it's structure all of the units they must have the at least the structure, even not the images. They must have their structure built up already" 13:54 (r-2526)
  - where: unit-09..unit-14 structure builders + reviewers; structure PDFs in git
  - prove: `each U9-U14 has landed choreography + panel table + structure PDF with non-maker review; U8 line continues in parallel`
- **R-135** A few dozen workers at ~80% capacity, counted per lane (PDF build, PDF review, assets, JSON/video build, review on Ravi and Noema sides), Ravi supervising both sides
  - Hadi: "tell me how many workers are working on how many different lanes of jobs. I want this to be at 80% capacity" 13:54 (r-2526); "at least a few dozen workers to be working at the same time. And you supervising them both" 13:55 (r-2527)
  - where: worker census each dashboard run; both leads report counts by type
  - prove: `fresh census per lane both sides at/above 80% of target 36 (29), stalled/zero lanes flagged and refilled same wake`
- **R-136** Dashboard = two boards every 30 min: DELIVERABLES (U1-U14, nested PDF/assets/JSON % + workers per layer, Ravi vs Noema, whole-video %) and WORKERS (by type, what each is on, capacity vs target 36 / 80% = 29), fresh worker census each run
  - Hadi: "one is compartmentalized by workers and what they are doing on working on and one is compartmentalized by the deliverables... how Much of the deliverables are complete given their nested structure" 14:03 (r-2529)
  - where: sz-dashboard-30min cron + renders; census capture step
  - prove: `both boards render every 30 min from a fresh census, deliverable % matches STATUS/scores, worker counts match running census both sides`

## REUSE EXISTING ASSETS + DASHBOARDS AS TIME SERIES (2026-12-19 15:22)
- **R-137** Reuse existing unit assets, especially for early units; do not remake assets that already exist
  - Hadi: "If you already have units assets make sure that you use them especially for early units. Don't remake assets if you don't have to." 15:22 (r-2537)
  - where: asset line builders/reviewers; assets_line STATUS reused vs new per unit; asset registry
  - prove: `every asset need checks existing registry first, STATUS shows reused vs new-built per unit, a remake of an existing asset is refused/flagged`
- **R-138** Dashboards in time-series style: key numbers as lines across dashboard runs, not one snapshot
  - Hadi: "I want the dashboards to be in a time series style so that I can see across different dashboards not just one snapshot." 15:22 (r-2538)
  - where: sz-dashboard-30min cron; census/history.jsonl; bridge-*-ts renders
  - prove: `both boards render every key number as a line across runs from census history, current value at line end, missing points are gaps never invented, recurrence proven across runs`

## LOCK 100% UNITS (2026-12-19 16:18)
- **R-139** A unit locks only when PDF, JSON and assets are all 100% complete together; locked units stay stable while the rest is built, changes only via A/B variant; U1 lock-first in story order
  - Hadi: "When will you finish the unit one so I can approve and lock it... We have to start locking units that are 100% complete." 16:18 (r-2547); "100% at all levels PDFs the JSON, the asset, when they are all 100% complete we are going to lock them" 16:18 (r-2548)
  - where: plans/context/locks/unit-NN.LOCK.json (PDF sha + unit JSON sha + asset shas + verdict ids); video_build/assets STATUS; Hadi lock stamp
  - prove: `each locked unit has a LOCK record in git whose three layers are each 100% (real needs table, every beat/scene/unit review-passed), Hadi stamp recorded, post-lock changes only as A/B variants; never 100% from an empty needs table`

## NOEMA STOPPED; RAVI RUNS EVERYTHING (2026-12-19 16:42)
- **R-140** Noema is stopped; Ravi runs everything including all reviews, through independent non-maker side chats/workers; nothing waits on Noema
  - Hadi: "it's going to be only on you running everything. Including the reviews. With your side chats or with your workers" 16:42 (AGENTS.md; handover r-2551)
  - where: every review line (beat/scene/unit, PDF, blind score); seals/verdict files; lock records cite Ravi verdict ids; Noema-sharing dormant
  - prove: `every review verdict is by a non-maker, non-input-producer Ravi worker/side chat, no queue waits on Noema, blind scores independent`

## BUILD BEAT→SCENE→UNIT + INTO LIVE PAGE (2026-12-19 17:19-17:29)
- **R-141** U8 passed at 80 (v31); build beat → scene → unit in JSON with shared pinned assets reused across scenes/units, camera fixed in Blender build, checkpoints (asset sheet, first beat, first scene, unit), tell Hadi when early video watchable
  - Hadi: "Pass Unit 8 at 80, start Unit 9" 17:19; build rule 17:22 (beat→scene→unit, shared assets, checkpoints, early-watch notice)
  - where: video_build STATUS, staging JSON, shared asset registry, checkpoint verdicts
  - prove: `beats/scenes/units pass non-maker review in order, asset ids pinned+reused not duplicated, checkpoints shown, early-watch notice sent when U1/U2 playable`
- **R-142** Build into the existing live page; reviewed checker-clean builds publish there as they pass, live always playable, verified by capture from live URL; no separate review link
  - Hadi: "We already have a live page" 17:29; "Build into it" 17:29
  - where: sz-next → muse/section-zero-polish publish path; live URL capture check
  - prove: `a passed beat/scene/unit appears on live URL, capture verifies playback, no separate review link used`

## SCORER vs HADI DESCRIPTION; CONSOLIDATE BEFORE NEXT; LIVE PULLS REVIEWED (2026-12-19 18:23-18:32)
- **R-143** Unit PDF scorers judge against Hadi's own description of the unit (per-unit HADI_DESCRIPTION.md) plus the approved collection, never only our own structure; a scorer pass Hadi calls completely different is a scorer fault
  - Hadi: "The unit 10 PDF is completely garbage it doesn't even get 10... completely different than what I've described" 18:27
  - where: plans/context/units/unit-NN/HADI_DESCRIPTION.md; scorer briefs/verdict files; PDF-FRESH-CHECK gate
  - prove: `every scorer verdict cites the unit HADI_DESCRIPTION checks it ran; no verdict passes a draft that fails a described element`
- **R-144** Consolidate/stabilize the current unit before expanding the next (U9 before U10); next-unit PDF iteration waits
  - Hadi: "finish and stabilize unit nine before we do too much on unit 10" 18:27; "Unit nine needs to be consolidated before we do the unit 10" 18:29
  - where: PDF line allocation; mint gate for next-unit PDF types
  - prove: `no U10+ PDF iteration minted while U9 below Hadi 80; U9 versions keep landing`
- **R-145** The live link Hadi watches pulls the reviewed units; shown/reviewed work is what live serves
  - Hadi: "Where is the live link so that I can watch the first two units Is the live link is pulling from what you are showing it to me?" 18:32
  - where: muse/section-zero-polish publish + live_verify --expect/--early
  - prove: `live_verify PASS for U1/U2 beat ids on the live URL; early-watch notice recorded`
- **R-146** Completion of Units 1-8 understandable in all aspects (PDF/assets/JSON/beats per unit, one honest score)
  - Hadi: "I want to understand the score overall on unit one in all aspects to unit eight" 18:29
  - where: dashboard DELIVERABLES board + census
  - prove: `board shows per-unit PDF/assets/JSON % recomputed from raw counts, current run`

## NESS RIDE; VISUAL FIRST; SEGMENT ASSETS (2026-12-19 20:07-20:22)
- **R-147** Ness ride on one line through local origins (grid emerges near, dashed bundle behind, labels stack, bend revealed on zoom-back, no spheres on tips)
  - Hadi: ness-ride correction 20:07; hand sketches 20:14; bendy reveal 20:19-20:21
  - where: HADI_DESCRIPTION U9/U10, sketches/Blender scene, scorer checks
  - prove: `description-check elements cover each ride element; sketches/scene pass non-maker check against them`
- **R-148** Visual layer first; camera pace never compressed to transcript; gaps marked, timing filled later
  - Hadi: 20:22 visual-first ruling
  - where: beat JSON gap marks, build briefs, timing checker
  - prove: `every beat needing extra time carries a gap mark; no build compresses camera pace to fit lines`
- **R-149** Each transcript segment shows only its own assets; main character (ness direction) is the sole through-riding exception
  - Hadi: 20:19-20:21
  - where: beat JSON asset lists, HADI_DESCRIPTION, checker
  - prove: `segment asset lists contain only segment assets plus ness main character`

## 95 → A/B ERA; ASSET LOOK MATCH; NESS SHOULDER CAMERA; ONE AT A TIME (2026-12-19 21:11-21:26)
- **R-150** A unit Hadi scores 95 is NOT locked; it enters the A/B era: one A/B worker per unit, one A/B at a time to completion, workers propose problems only and never change main; an objectively correct problem is fixed, a taste question becomes an A/B variant (beat/part-scene/scene/unit) shown with and without for Hadi to choose; a variant is equal or better in every aspect, never worse; rejected variant → worker starts another. U1/U2 entered 21:11; later units join at his 95
  - Hadi: "unit one and two from the video and everything they're scoring 95. They have some room for improvement" 21:11
  - where: per-unit A/B worker allocation; variant records vs main; UNIT-ALIGN wakeup (C453)
  - prove: `U1/U2 each have exactly one A/B worker and one open variant at a time; no main change without objective-fix record or Hadi variant choice; variant scorecard shows no aspect worse`
- **R-151** New assets added to stable units must match the look of the existing assets (U1/U2 arrows, the twice image, the black arrow in U2 look foreign and must be brought into the same visual family)
  - Hadi: "they should be aesthetically similar to the rest of the assets. They are completely different so you have added a black arrow in unit two. That looks very different than the rest of the assets" 21:11
  - where: asset registry / asset sheet per stable unit; look-match check in asset review
  - prove: `every new asset in a 95+ unit carries a look-match verdict against the unit's existing asset sheet by a non-maker; foreign-look assets refused or A/B'd`
- **R-152** Ness-ride camera rides the shoulder of the ness arrow: reduce the angle between camera and line so the camera is close to the line looking down it in perspective, come very close to the arrow tip in the first move, then walk along its shoulder (perpendicular offset); arrows that join come from all different directions; proven in the rendering, not only described
  - Hadi: "reduce the angle or the difference between the angle of camera and the line so that the camera is closer to the line looking at the perspective and it's like following on the shoulder of the nest arrow so we come very close in the first camera move to the tip of the arrow and then we start walking along it... and the arrows that needs to come and join they should come from all different directions. Think about that and make it from the rendering" 21:26
  - where: HADI_DESCRIPTION U9/U10 pinned elements (description_check.py); Blender ness-ride scene/render
  - prove: `pinned description element carries shoulder/tip/perpendicular/all-directions; rendered frames pass non-maker check against it before Hadi sees the sketch again`
- **R-153** Hadi approvals are presented one at a time: exactly one item waiting on him, shown (sketch/PDF/version) with the choice named; nothing else queues for his approval behind it unshown
  - Hadi: "I haven't seen the Unit 9 sketch yet what else I need to approve" 21:12; "One at a time." 21:12
  - where: main-chat approval queue; dashboard HADI line
  - prove: `approval queue shows one open Hadi item with its artifact attached; a second item cannot be presented until the first is answered or withdrawn`
- **R-154** Supervision/orchestration is objectively audited: lane allocation, capacity vs target, pace, review independence and story order are checked from numbers each wake; objectively wrong allocation is fixed same turn, never reported as status
  - Hadi: "Is there anything that you are doing objectively in a correct way or incorrect way in your supervising and orchestrating different lanes of workers? to build the PDFs to improve them to build the assets from them, to build the JSON layer and the live video" 2026-12-19 ~22:27
  - where: wakeup/sprint supervision check (core/jobs gate + report line); concepts C274/C227/C209/C471
  - prove: `supervision check runs on fresh census/lane numbers, planted under-capacity/starved-lane case refused/flagged with named fix, report carries correct-vs-incorrect lines`

## A/B INSIDE THE MAIN VIDEO (2026-12-19 23:08-23:11)
- **R-155** A/B testing is delivered inside the main video, never as separate links: region = a scene packet (smallest A/B = one scene even if one beat changed; multi-scene change = whole unit; default one scene at a time, every scene improved individually); 5 s before the region a bottom-corner control of three circles appears (countdown + A + B), default A, B plays if chosen; after the region the circles return with a 5 s countdown to jump back to region start -5 s and watch the other version, else continue. Generic `ab_regions` in the player, region data in JSON. Hadi makes no A/B choices until built this way
  - Hadi: A/B in-player ruling 23:08 (verbatim _hadi_feedback/HADI-AB-IN-PLAYER-UX-20261219-2308.md); region size 23:11 "smallest unit of A/B testing is seen even if one beat is updated... if multiple scene changes then the whole unit... improve every scene individually"
  - where: live/staging player (film/index.html, muse-polish system) generic ab_regions + JSON region data; A/B variant packets per unit
  - prove: `player shows countdown/A/B circles 5s before a scene region, default A, B on choice, post-region 5s jump-back to start-5s; region data in JSON not hardcoded; capture from live URL proves it`

## NESS ARROW STYLING + PHANTOM ORIGINS + DEPTH (2026-12-19 23:48-23:49)
- **R-156** Colour, opacity and texture of every arrow are deliberate so arrivals never confuse; focus always on the ridden straight line, others come and go as they join; far joining lines look straight, closer curvature steepens and more directions appear progressively, revealing the local phantom origin; depth: origin very far back, seen only when close, long approach with vectors joining is most of the screen time, near/crossing a small fraction
  - Hadi: 23:48 arrow styling + phantom origins, 23:49 depth/approach-majority (verbatim _hadi_feedback/HADI-U9U10-NESS-ARROW-STYLE-20261219-2348.md)
  - where: U9/U10 HADI_DESCRIPTION pinned elements, sketch round 3 STYLE.md + checker rows, Blender ness-ride scene
  - prove: `STYLE.md spec per arrow family, >=3 approach frames per origin, checker fails a frame set where approach is not the majority; non-maker check against pinned elements`

## GRADUATION PAUSED, CAPACITY TO DELIVERABLES (2026-12-20 00:42-00:44)
- **R-157** Graduation/test-lane work is paused; capacity goes to deliverables (whole-video %, beats/assets passed, units live). Wakeup bodies measure deliverable movement, not stars/minting; Noema references removed. Asset kind decided by need (3D/Blender when seen from several angles, moving camera or persistent across beats; 2D when always face-on), not by whether a render exists
  - Hadi: "you cannot stay in old style of working as we have moved on to a different version" 2026-12-20 00:42-00:44
  - where: cron bodies (test lanes disabled), wakeup report lines, asset registry kind decision + audit
  - prove: `test-lane crons disabled, wakeup reports carry deliverable movement (video %, beats/assets passed, units live) with no star/mint headline, asset kinds carry need-based justification`

## PER-UNIT COMPLETION ETA (2026-12-20 00:58)
- **R-158** Dashboard carries a per-unit completion estimate from measured completion rates (units and assets), accounting for parallel workers on multiple lanes, sequential layers per unit and shared bottlenecks (single Blender lock); Hadi gates shown as "after <gate> + Xh"
  - Hadi: "Do you have a rate at which you're completing the units and the assets and based on that can you dashboard start to include an estimate for when each unit will be completed considering that you are working in parallel with multiple workers" 2026-12-20 00:58
  - where: hidden_files/dashboard/eta.py feeding sz-dashboard-30min Board A, landed in git (muse/sz-jobs or muse/sz-dashboard)
  - prove: `eta.py in fresh git with planted selftest (parallel lanes shorten, Blender lock serialises, gate-bound unit shows after-gate), dashboard board carries per-unit ETA line from it`
