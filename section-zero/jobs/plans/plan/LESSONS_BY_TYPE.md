# LESSONS BY TYPE — generated 2026-12-16T17:40:20Z by core/jobs/lessons.py (do not hand-edit)

Hadi 2026-12-16 12:29 (D28): every completed run leaves a lesson that lands as a skill/instruction change. Since 2026-12-16T00:00:00+00:00.
ACTION = seen >=2 times with no landed change on its layer since the first sighting. Close a cron/input lesson by adding its key to plan/LESSONS_DONE.json with the change.

## ACTION (47)
- **OPS-LANE-TLDR** [mint] ×16 (2026-12-16T15:58→2026-12-16T17:31): F1 step 1 lane_wake exit 3 NONE claimable for TestB ravi side, review-instead list named above not claimed by worker [L:mint]  
  key `OPS-LANE-TLDR|mint|step lane wake exit none claimable testb ravi`
- **PDF-SEG-CONTEXT** [check] ×13 (2026-12-16T09:50→2026-12-16T10:49): F1 commit line queued TLDR-P0450 required by this lane body fails OPS-LANE-TLDR v10 deliverable-1 regex (allows TLDR-<HHMM>, not TLDR-P<HHMM>), repeat [L:check]  
  key `PDF-SEG-CONTEXT|check|commit line queued tldr required lane body fails`
- **PDF-SEG-CONTEXT** [fm] ×13 (2026-12-16T09:50→2026-12-16T10:49): F3 submit record still names lead inbox plans/hq/inbox_ravi/ instead of <instance_id>.files/submit.md, written exactly there as check requires [L:fm]  
  key `PDF-SEG-CONTEXT|fm|submit record names lead inbox instead written exactly`
- **PDF-SEG-CONTEXT** [cron] ×13 (2026-12-16T09:52→2026-12-16T10:41): F2 step 1 cron-mandated jobcommit id TLDR-B0452 still fails the OPS-LANE-TLDR v10 commit regex, so this wake queues TLDR-0452b [L:cron]  
  key `PDF-SEG-CONTEXT|cron|step cron mandated jobcommit tldr fails ops lane`
- **OPS-LANE-TLDR** [mint] ×11 (2026-12-16T11:41→2026-12-16T15:32): F1 Ravi-side production queue empty this wake while 3 noema-side CLAIMABLE remain — agent to judge mint fault / lane starvation [L:mint]  
  key `OPS-LANE-TLDR|mint|ravi side production queue empty wake while noema`
- **OPS-LANE-TLDR** [cron] ×11 (2026-12-16T09:15→2026-12-16T10:16): F3 step 3 cron-mandated jobcommit id TLDR-B0415 still fails the OPS-LANE-TLDR v10 commit regex, so this wake queues TLDR-0415b [L:cron]  
  key `OPS-LANE-TLDR|cron|step cron mandated jobcommit tldr fails ops lane`
- **OPS-LANE-TLDR** [mint] ×6 (2026-12-16T15:56→2026-12-16T16:29): F1 Ravi-side production queue empty this wake (0 CLAIMABLE, 203 DONE) while 18 noema-side CLAIMABLE production instances remain — agent to judge mint fault / lane starvation [L:mint]  
  key `OPS-LANE-TLDR|mint|ravi side production queue empty wake claimable done`
- **OPS-LANE-RESPOND** [respond] ×5 (2026-12-16T08:56→2026-12-16T09:11): F2 [L:respond] step 1 previous TLDR 20261216-0353 had no paired -resp.md at this wake start (one wake old, so claim proceeded per OPS-LANE-TLDR v10)  
  key `OPS-LANE-RESPOND|respond|step previous tldr had paired resp wake start`
- **OPS-LANE-RESPOND** [respond] ×5 (2026-12-16T14:07→2026-12-16T14:25): F1 step 1/claim previous TLDRs 0902 and 0904 have no -resp file locally or in fresh git e8736a211, gating this wake under do_not_pick_when while a candidate waits [L:respond]  
  key `OPS-LANE-RESPOND|respond|step previous tldrs have resp file locally fresh`
- **OPS-LANE-TLDR** [mint] ×5 (2026-12-16T14:42→2026-12-16T15:11): F1 step 6/claim lane_wake exit 3 NONE claimable; queue holds 25 CLAIMABLE all noema-PROD and 0 ravi-PROD claimable while TestB (ravi) wakes on a 3-min cadence, so ravi-side mint-ahead is empty [L:mint]  
  key `OPS-LANE-TLDR|mint|step lane wake exit none claimable queue holds`
- **PDF-SEG-CONTEXT** [cron] ×5 (2026-12-16T09:52→2026-12-16T10:05): F1 step 6 context deliverable check exit 1 as minted in this lane (cite root unprovisioned: --root . is not a git repo here, no SZ_GIT_ROOT), passes verbatim once SZ_GIT_ROOT points at the fetched repo mirror; lane provisioning should set i  
  key `PDF-SEG-CONTEXT|cron|step context deliverable check exit minted lane cite`
- **PDF-SEG-CONTEXT** [cron] ×5 (2026-12-16T10:13→2026-12-16T10:23): F1 step 7 context deliverable check needs SZ_GIT_ROOT provisioned to the repo mirror in this lane (--root . is not a git repo here), passes verbatim once set; lane provisioning should set it so the minted check runs as written [L:cron]  
  key `PDF-SEG-CONTEXT|cron|step context deliverable check needs git root provisioned`
- **OPS-LANE-TLDR** [mint] ×4 (2026-12-16T12:02→2026-12-16T12:11): F1 step 1 lane_wake exit 3 NONE claimable while 2 own BLOCKED await agent routing and 3 review-instead ids exist — mint-ahead/lane queue starved for Context/ravi [L:mint]  
  key `OPS-LANE-TLDR|mint|step lane wake exit none claimable while own`
- **OPS-LANE-TLDR** [mint] ×4 (2026-12-16T17:23→2026-12-16T17:32): F1 production queue still empty (0 CLAIMABLE, counts unchanged since 1220) — agent to judge mint fault / lane starvation vs production complete for graduated types [L:mint]  
  key `OPS-LANE-TLDR|mint|production queue empty claimable counts unchanged since agent`
- **PDF-PANEL-IMAGE** [fm] ×4 (2026-12-16T11:17→2026-12-16T11:57): F3 submit record still names lead inbox plans/hq/inbox_ravi/ instead of <instance_id>.files/submit.md, written exactly there as check requires, repeat [L:fm]  
  key `PDF-PANEL-IMAGE|fm|submit record names lead inbox instead written exactly`
- **PDF-SEG-DRAFT** [cron] ×4 (2026-12-16T10:01→2026-12-16T10:46): F1 step 9 cron-mandated jobcommit id TLDR-B0501 still fails the OPS-LANE-TLDR v10 commit regex, so this wake queues TLDR-0501b [L:cron]  
  key `PDF-SEG-DRAFT|cron|step cron mandated jobcommit tldr fails ops lane`
- **PDF-SEGMENT** [cron] ×4 (2026-12-16T09:01→2026-12-16T09:31): F1 step 11 cron-mandated jobcommit id TLDR-B0401 still fails OPS-LANE-TLDR v10 commit regex and jobcommit REPORT_ID (0355 F2, unfixed), so this wake queues TLDR-0401b [L:cron]  
  key `PDF-SEGMENT|cron|step cron mandated jobcommit tldr fails ops lane`
- **OPS-LANE-TLDR** [mint] ×3 (2026-12-16T12:35→2026-12-16T15:02): F1 step3 lane_wake exit 3 NONE claimable while 6 CLAIMABLE exist all noema-side; ravi Context queue empty, mint-ahead/lane balance fault to route [L:mint]  
  key `OPS-LANE-TLDR|mint|step lane wake exit none claimable while claimable`
- **OPS-LANE-TLDR** [picker] ×3 (2026-12-16T17:20→2026-12-16T17:29): F2 lane_wake suggested review-instead PDF-ASSEMBLE-U8-ravi-R5, a test SUBMITTED instance, to the production lane that never picks test instances — routing is agent's [L:picker]  
  key `OPS-LANE-TLDR|picker|lane wake suggested review instead pdf assemble ravi`
- **PDF-ASSEMBLE** [mint] ×3 (2026-12-16T15:42→2026-12-16T16:32): F1 step 2 lane_wake WARN instance not on FETCH_HEAD (unlanded mint, half 1 no evidence) yet claim proceeded [L:mint]  
  key `PDF-ASSEMBLE|mint|step lane wake warn instance fetch head unlanded`
- **PDF-PANEL-IMAGE** [input] ×3 (2026-12-16T12:49→2026-12-16T13:40): F1 step 2 prompt input: pinned prompt verbatim twice both collage-split (gen1 fbc9486e-0b94-4096-b870-cb49e18ad8ff bottom strip of 4 sub-panels plus right inset, gen2 573aee9e-d04e-4603-904e-7ddee4fb4f15 top panel plus 3 bottom sub-panels k  
  key `PDF-PANEL-IMAGE|input|step prompt input pinned prompt verbatim twice both`
- **PDF-SEG-CONTEXT** [cron] ×3 (2026-12-16T05:20→2026-12-16T07:20): F2 [L:cron] step commit: cron body PART A step 3 still names jobcommit <instance_id>, contradicting the proven TLDR-<HHMM> route until the engine rowless allowlist lands  
  key `PDF-SEG-CONTEXT|cron|step commit cron body part step names jobcommit`
- **PDF-SEG-CONTEXT** [check] ×3 (2026-12-16T09:26→2026-12-16T09:53): F4 [L:check] step 8 deliverable check --root . is not a git repo in polish tree, passed only with SZ_GIT_ROOT=repo mirror set  
  key `PDF-SEG-CONTEXT|check|step deliverable check root git repo polish tree`
- **PDF-SEG-DRAFT** [cron] ×3 (2026-12-16T06:00→2026-12-16T07:30): F2 [L:cron] step commit: cron PART A step 3 names jobcommit <instance_id>, proven rowless refusal in prior wakes, so queued under TLDR-0100 instead of repeating the failed call  
  key `PDF-SEG-DRAFT|cron|step commit cron part step names jobcommit instance`
- **PDF-SEG-IMAGE** [mint] ×3 (2026-12-16T16:52→2026-12-16T17:02): F2 step 3 lane_wake WARN fresh-git claim check instance not on FETCH_HEAD (unlanded mint or no mirror) [L:mint]  
  key `PDF-SEG-IMAGE|mint|step lane wake warn fresh git claim check`
- **PDF-SEG-IMAGE** [cron] ×3 (2026-12-16T09:07→2026-12-16T09:49): F3 step 10 cron-mandated jobcommit id TLDR-B0407 still fails OPS-LANE-TLDR v10 commit regex (0401 F1, 0405 F2, unfixed), so this wake queues TLDR-0407b [L:cron]  
  key `PDF-SEG-IMAGE|cron|step cron mandated jobcommit tldr fails ops lane`
- **PDF-SEG-IMAGE** [history:blocked] ×3 (2026-12-16T17:04→2026-12-16T17:06): lettering check cannot pass: transcript_sha minted 64-hex sha256 488d3f029de7db0a78ede58e71da295b69a67f91 but check compares git hash-object blob 488d3f029de7db0a78ede58e71da295b69a67f91; pages.json built, other 3 deliverables pass; fix min  
  key `PDF-SEG-IMAGE|history:blocked|lettering check cannot pass transcript sha minted hex`
- **PDF-SEGMENT** [fm] ×3 (2026-12-16T09:29→2026-12-16T09:35): F3 [L:fm] step 5 deliverable submit record still names lead inbox plans/hq/inbox_ravi/... instead of <instance_id>.files/submit.md, written exactly there as check requires  
  key `PDF-SEGMENT|fm|step deliverable submit record names lead inbox instead`
- **PDF-SEGMENT** [check] ×3 (2026-12-16T09:02→2026-12-16T09:09): F1 [L:check] step 9 OPS-LANE-TLDR v10 deliverable-1 check refuses this lane's queued TLDR-P0402 commit id (regex allows only TLDR-<HHMM>), repeat of 0359 F2, so checks 4/5: instance deliverables 3/3 and TLDR deliverable 2 pass, deliverable   
  key `PDF-SEGMENT|check|step ops lane tldr deliverable check refuses lane`
- **PDF-SEGMENT** [input] ×3 (2026-12-16T09:11→2026-12-16T09:14): F1 [L:input] step 4 pdf_segment_check.py exit 1: unit-12 TRANSCRIPT_LOCKED.md changelog bullets lines 32-35 (- B099.2 / - B100.1 / - B102 / - B102.1 objective-fix notes) refused as markdown beat-like lines, so deliverable check 1 cannot pas  
  key `PDF-SEGMENT|input|step pdf segment check exit unit transcript locked`
- **PDF-SEGMENT** [history:blocked] ×3 (2026-12-16T09:13→2026-12-16T09:16): step 4 pdf_segment_check exit 1: unit-12 transcript changelog bullets lines 32-35 (- B099.2 etc) refused as beat-like lines; checker vs pinned transcript conflict, fix is lead-owned (checker scope or TX-AMEND), segments.json written 7 seg/1  
  key `PDF-SEGMENT|history:blocked|step pdf segment check exit unit transcript changelog`
- **OPS-LANE-RESPOND** [respond] ×2 (2026-12-16T13:29→2026-12-16T14:43): F2 previous TLDR 20261216-0826 had no -resp file at this wake start [L:respond]  
  key `OPS-LANE-RESPOND|respond|previous tldr had resp file wake start`
- **OPS-LANE-TLDR** [mint] ×2 (2026-12-16T16:41→2026-12-16T16:44): F1 step 3 lane_wake exit 3 NONE claimable, review-instead PDF-PANEL-IMAGE-U13S6P13-noema-PROD and PDF-PANEL-IMAGE-U13S6P14-noema-PROD [L:mint]  
  key `OPS-LANE-TLDR|mint|step lane wake exit none claimable review instead`
- **OPS-LANE-TLDR** [mint] ×2 (2026-12-16T12:08→2026-12-16T16:34): F1 Ravi-side production queue empty second consecutive wake (0706, 0708) while 4 noema-side CLAIMABLE remain — agent to judge mint fault / lane starvation [L:mint]  
  key `OPS-LANE-TLDR|mint|ravi side production queue empty second consecutive wake`
- **OPS-LANE-TLDR** [mint] ×2 (2026-12-16T15:44→2026-12-16T15:47): F1 Ravi-side production queue empty this wake (consecutive starved wakes incl. 1017, 1032, 1041, 1044) while 20 noema-side CLAIMABLE production instances remain — agent to judge mint fault / lane starvation [L:mint]  
  key `OPS-LANE-TLDR|mint|ravi side production queue empty wake consecutive starved`
- **OPS-LANE-TLDR** [picker] ×2 (2026-12-16T17:32→2026-12-16T17:35): F2 lane_wake suggested review-instead ASSET-PLAN-U3-ravi-R1, PDF-ASSEMBLE-U8-ravi-R5 and PDF-LEGIBILITY-U9-ravi-R2, test instances, to the production lane — routing is agent's [L:picker]  
  key `OPS-LANE-TLDR|picker|lane wake suggested review instead asset plan ravi`
- **OPS-LANE-TLDR** [mint] ×2 (2026-12-16T10:11→2026-12-16T10:16): F1 step 3 picker found no claimable instance for TestB this wake, leaving the lane idle while review-instead candidates exist [L:mint]  
  key `OPS-LANE-TLDR|mint|step picker found claimable instance testb wake leaving`
- **OPS-LANE-TLDR** [mint] ×2 (2026-12-16T12:05→2026-12-16T12:07): F1 step 3 picker found no claimable instance for TestB this wake, lane idle while 3 own BLOCKED instances await agent routing and review-instead candidates exist [L:mint]  
  key `OPS-LANE-TLDR|mint|step picker found claimable instance testb wake lane`
- **PDF-PANEL-IMAGE** [fm] ×2 (2026-12-16T06:50→2026-12-16T07:40): F2 [L:fm] step 6: deliverable submit record still names lead inbox path instead of <instance_id>.files/submit.md, written exactly there as check requires, migration at next bump  
  key `PDF-PANEL-IMAGE|fm|step deliverable submit record names lead inbox path`
- **PDF-PANEL-IMAGE** [input] ×2 (2026-12-16T11:53→2026-12-16T11:58): F1 step 2 pinned prompt_file briefs/P6.prompt.txt bans speech balloons yet 2 verbatim generations both drew them (gen1 empty balloons, gen2 balloons with pseudo-text marks); language-cluster/comic-collage wording invites balloons, skill for  
  key `PDF-PANEL-IMAGE|input|step pinned prompt file prompt txt bans speech`
- **PDF-PANEL-IMAGE** [mint] ×2 (2026-12-16T11:46→2026-12-16T11:49): F1 step 6 hq_note check exit 1: lead_inbox fill is ravi so minted deliverable path/check is plans/hq/ravi/PDF-PANEL-IMAGE-U8S2P3-ravi-PROD-submit.md, but target_files names plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U8S2P3-ravi-PROD-submit.md (cor  
  key `PDF-PANEL-IMAGE|mint|step note check exit lead inbox fill ravi`
- **PDF-PANEL-IMAGE** [history:blocked] ×2 (2026-12-16T11:55→2026-12-16T12:03): step 2 prompt input: 2 verbatim generations both drew speech balloons despite prompt ban (gen1 empty balloons kept as evidence, gen2 pseudo-text); language-cluster/comic-collage wording invites balloons, upstream prompt fix needed, never qu  
  key `PDF-PANEL-IMAGE|history:blocked|step prompt input verbatim generations both drew speech`
- **PDF-PANEL-IMAGE** [history:blocked] ×2 (2026-12-16T12:52→2026-12-16T12:59): step 2 prompt input: 2 verbatim generations both collage-split (gen1 bottom strip+right inset, gen2 top+3 bottom sub-panels kept evidence); skill collage-split seal BLOCKED route prompt upstream  
  key `PDF-PANEL-IMAGE|history:blocked|step prompt input verbatim generations both collage split`
- **PDF-SEG-CONTEXT** [history:escalated] ×2 (2026-12-16T08:32→2026-12-16T08:32): producer held twice: PDF-SEG-CONTEXT-U9S3-ravi-PROD  
  key `PDF-SEG-CONTEXT|history:escalated|producer held twice pdf seg context ravi prod`
- **PDF-SEG-IMAGE** [mint] ×2 (2026-12-16T17:02→2026-12-16T17:05): F1 step 8 lettering check cannot pass: transcript_sha minted as sha256 891091586b0b068682b802edec3de8a8dee53aabd6b800b49771fd1f278d3d3f but check compares git hash-object 488d3f029de7db0a78ede58e71da295b69a67f91 (siblings U13S1/S2/S3/S6 car  
  key `PDF-SEG-IMAGE|mint|step lettering check cannot pass transcript sha minted`
- **PDF-SEGMENT** [check] ×2 (2026-12-16T09:11→2026-12-16T09:14): F2 [L:check] OPS-LANE-TLDR v10 deliverable-1 regex refuses queued TLDR-P0411 (allows only TLDR-<HHMM>), repeat of 0405/0409 F1; lane_wake also SKIPPED PDF-SEG-CONTEXT-U9S2-ravi-PROD (PDF-SEG-CONTEXT@v12 not graduated v10)  
  key `PDF-SEGMENT|check|ops lane tldr deliverable regex refuses queued tldr`
- **PDF-SEGMENT** [history:rejected] ×2 (2026-12-16T09:22→2026-12-16T09:22): stale submit note segments 6 != real 7, check1 exit 1  
  key `PDF-SEGMENT|history:rejected|stale submit note segments real check exit`

## Where findings land (type × layer, sightings; open = in ACTION lessons)

| type | layer | sightings | open |
|---|---|---|---|
| OPS-LANE-TLDR | mint | 119 | 59 |
| OPS-LANE-TLDR | untagged | 67 | 0 |
| PDF-PANEL-IMAGE | untagged | 47 | 0 |
| PDF-SEG-CONTEXT | cron | 30 | 26 |
| OPS-LANE-RESPOND | respond | 26 | 12 |
| PDF-PANEL-IMAGE | input | 21 | 5 |
| PDF-SEG-DRAFT | fm | 19 | 0 |
| PDF-SEG-CONTEXT | fm | 17 | 13 |
| OPS-LANE-TLDR | picker | 17 | 5 |
| PDF-SEG-CONTEXT | check | 16 | 16 |
| OPS-LANE-TLDR | check | 16 | 0 |
| PDF-SEG-IMAGE | mint | 15 | 5 |
| PDF-PANEL-IMAGE | history:blocked | 14 | 4 |
| PDF-PANEL-IMAGE | mint | 13 | 2 |
| PDF-PANEL-IMAGE | engine | 13 | 0 |
| OPS-LANE-TLDR | cron | 12 | 11 |
| PDF-SEG-IMAGE | untagged | 12 | 0 |
| PDF-SEG-DRAFT | engine | 9 | 0 |
| PDF-SEG-DRAFT | cron | 8 | 7 |
| PDF-SEG-IMAGE | history:blocked | 8 | 3 |
| PDF-SEGMENT | check | 7 | 5 |
| PDF-ASSEMBLE | untagged | 7 | 0 |
| PDF-PANEL-IMAGE | fm | 6 | 6 |
| PDF-SEGMENT | cron | 6 | 4 |
| PDF-ASSEMBLE | mint | 6 | 3 |

Untagged findings: 147 (the lane contract requires one [L:<layer>] per finding; untagged lines are never ACTION — tag them at source).

## Per type

| type | runs | redo | redo % | kill | kill % | lessons | open ACTION |
|---|---|---|---|---|---|---|---|
| ASSET-PLAN | 4 | 4 | 100 | 0 | 0 | 6 | 0 |
| OPS-LANE-RESPOND | 0 | 0 | 0 | 0 | 0 | 17 | 3 |
| OPS-LANE-TLDR | 0 | 0 | 0 | 0 | 0 | 122 | 15 |
| PDF-ASSEMBLE | 10 | 10 | 100 | 2 | 20 | 11 | 1 |
| PDF-LEGIBILITY | 4 | 4 | 100 | 0 | 0 | 9 | 0 |
| PDF-PANEL-IMAGE | 138 | 23 | 17 | 1 | 1 | 91 | 7 |
| PDF-SEG-CONTEXT | 68 | 11 | 16 | 0 | 0 | 27 | 8 |
| PDF-SEG-DRAFT | 62 | 11 | 18 | 0 | 0 | 16 | 2 |
| PDF-SEG-IMAGE | 58 | 13 | 22 | 0 | 0 | 37 | 4 |
| PDF-SEGMENT | 26 | 14 | 54 | 0 | 0 | 32 | 7 |

### ASSET-PLAN
- [picker] ×1: F1 step 5 plan_check exit 3 claimed_head race: fresh head bcce4b9be inserted 12:30:27 after claim, claim batch 861d landed without it, insert landed in ad608535 so bcce is great-grandparent not parent/grandparent of introducing commit [L:pi
- [check] ×1: F2 step 5 minted check in polish tree exit 3 job file is not in a git repo, plan_check git binding cannot run where lane_wake claims [L:check]
- [check] ×1: F1 step 10 plan_check exit 3 REFUSED job file is not in a git repo; claimed_head cannot be verified — polish has no .git and lane_wake claim does not write claimed_head, so the minted check cannot pass on the real lane path; claimed_head 7f
- [mint] ×1: F2 step 8 minted panels_per_page 4 but unit-03 collage pages 2-7 hold 6/6/5/5/4/5 panels, layout slots 5-6 cannot be cited under the bound, rows cite slot<=4 panels where element appears [L:mint]
- [picker] ×1: F3 step 4 lane_wake WARN instance not on FETCH_HEAD (unlanded mint) though claim-commit queued CLAIM-TestB-1228 [L:picker]
- [history:blocked] ×1: step 5 plan_check exit 3: claimed_head bcce4b9be not parent/grandparent of introducing commit ad608535 (claim batch 861d landed before worker insert; insert landed next batch); polish tree check also exit 3 not a git repo

### OPS-LANE-RESPOND
- [respond] ×5 **ACTION**: F2 [L:respond] step 1 previous TLDR 20261216-0353 had no paired -resp.md at this wake start (one wake old, so claim proceeded per OPS-LANE-TLDR v10)
- [respond] ×5 **ACTION**: F1 step 1/claim previous TLDRs 0902 and 0904 have no -resp file locally or in fresh git e8736a211, gating this wake under do_not_pick_when while a candidate waits [L:respond]
- [respond] ×2 **ACTION**: F2 previous TLDR 20261216-0826 had no -resp file at this wake start [L:respond]
- [respond] ×1: F4 [L:respond] step 3: previous 0210 TLDR had no paired -resp at claim time (one wake unanswered, under the >1 stop threshold), so this wake claimed and the 0210 response is still owed
- [respond] ×1: F2 previous TLDR 20261216-0659 has no -resp file yet (one wake, not over one) [L:respond]
- [respond] ×1: F1 step 1: Context 0821 TLDR had no paired -resp file at claim time, pairing one wake behind [L:respond]
- [respond] ×1: F1 step 1: Context 0825 TLDR had no paired -resp.md at claim time (resp session log present, pairing in progress, one wake behind) [L:respond]
- [respond] ×1: F1 step 1 Context 1123 TLDR still has no -resp file (1130 and earlier answered; 1132 resp pending one wake) [L:respond]
- [respond] ×1: F1 previous Production 0711 TLDR still had no -resp file at claim (one wake unanswered, claim allowed; agent to answer both) [L:respond]
- [respond] ×1: F2 previous 1129 TLDR still has no -resp file at this wake [L:respond]
- [respond] ×1: F1 step 3 redo cause says beats out of order with gaps B069,B070,B074,B077,B080, but the locked transcript table order is B066,B067,B068,B068.1,B071,B076,B073,B075.1,B072,B078,B081,B082,B079 and those gap beats do not exist in it; previous 
- [respond] ×1: F2 step 3 previous TestB 0728 TLDR (PDF-PANEL-IMAGE-U10S2P10-ravi-PROD, queued TLDR-B0728) has no paired -resp yet [L:respond]
- [respond] ×1: F1 step 1: TestB 0810 TLDR still has no paired -resp file while 0815 resp exists, pairing gap skipped one wake [L:respond]
- [respond] ×1: F1 step 2 previous TLDRs 20261216-0854 and 20261216-0902 still have no -resp file at this wake [L:respond]
- [respond] ×1: F1 step 1/claim previous TLDRs 0911 and 0913 have no -resp file locally (0907-resp exists locally, not yet in fresh git fcf755369), gating this wake under do_not_pick_when while a candidate waits [L:respond]

### OPS-LANE-TLDR
- [mint] ×16 **ACTION**: F1 step 1 lane_wake exit 3 NONE claimable for TestB ravi side, review-instead list named above not claimed by worker [L:mint]
- [mint] ×11 **ACTION**: F1 Ravi-side production queue empty this wake while 3 noema-side CLAIMABLE remain — agent to judge mint fault / lane starvation [L:mint]
- [cron] ×11 **ACTION**: F3 step 3 cron-mandated jobcommit id TLDR-B0415 still fails the OPS-LANE-TLDR v10 commit regex, so this wake queues TLDR-0415b [L:cron]
- [mint] ×6 **ACTION**: F1 Ravi-side production queue empty this wake (0 CLAIMABLE, 203 DONE) while 18 noema-side CLAIMABLE production instances remain — agent to judge mint fault / lane starvation [L:mint]
- [mint] ×5 **ACTION**: F1 step 6/claim lane_wake exit 3 NONE claimable; queue holds 25 CLAIMABLE all noema-PROD and 0 ravi-PROD claimable while TestB (ravi) wakes on a 3-min cadence, so ravi-side mint-ahead is empty [L:mint]
- [mint] ×4 **ACTION**: F1 step 1 lane_wake exit 3 NONE claimable while 2 own BLOCKED await agent routing and 3 review-instead ids exist — mint-ahead/lane queue starved for Context/ravi [L:mint]
- [mint] ×4 **ACTION**: F1 production queue still empty (0 CLAIMABLE, counts unchanged since 1220) — agent to judge mint fault / lane starvation vs production complete for graduated types [L:mint]
- [mint] ×3 **ACTION**: F1 step3 lane_wake exit 3 NONE claimable while 6 CLAIMABLE exist all noema-side; ravi Context queue empty, mint-ahead/lane balance fault to route [L:mint]
- [picker] ×3 **ACTION**: F2 lane_wake suggested review-instead PDF-ASSEMBLE-U8-ravi-R5, a test SUBMITTED instance, to the production lane that never picks test instances — routing is agent's [L:picker]
- [mint] ×2 **ACTION**: F1 step 3 lane_wake exit 3 NONE claimable, review-instead PDF-PANEL-IMAGE-U13S6P13-noema-PROD and PDF-PANEL-IMAGE-U13S6P14-noema-PROD [L:mint]
- [mint] ×2 **ACTION**: F1 Ravi-side production queue empty second consecutive wake (0706, 0708) while 4 noema-side CLAIMABLE remain — agent to judge mint fault / lane starvation [L:mint]
- [mint] ×2 **ACTION**: F1 Ravi-side production queue empty this wake (consecutive starved wakes incl. 1017, 1032, 1041, 1044) while 20 noema-side CLAIMABLE production instances remain — agent to judge mint fault / lane starvation [L:mint]
- [picker] ×2 **ACTION**: F2 lane_wake suggested review-instead ASSET-PLAN-U3-ravi-R1, PDF-ASSEMBLE-U8-ravi-R5 and PDF-LEGIBILITY-U9-ravi-R2, test instances, to the production lane — routing is agent's [L:picker]
- [mint] ×2 **ACTION**: F1 step 3 picker found no claimable instance for TestB this wake, leaving the lane idle while review-instead candidates exist [L:mint]
- [mint] ×2 **ACTION**: F1 step 3 picker found no claimable instance for TestB this wake, lane idle while 3 own BLOCKED instances await agent routing and review-instead candidates exist [L:mint]

### PDF-ASSEMBLE
- [mint] ×3 **ACTION**: F1 step 2 lane_wake WARN instance not on FETCH_HEAD (unlanded mint, half 1 no evidence) yet claim proceeded [L:mint]
- [untagged] ×3: sync head aee6f580d5687300ba33d258e31a862bd30cd634, fetch 163 blobs, all five sync-set files present (hq_append.py, clock.py, HQ.json, LESSONS.md, team_post.py); OPS-LANE-TLDR v11 at head (wake body said v10 PREPPED/DISABLED — followed fres
- [untagged] ×2: sync head f94bff68d3a98c0bc818acf81f5efff473d39021 fetch 16, all five sync-set files present (hq_append.py, clock.py, HQ.json, LESSONS.md, team_post.py); OPS-LANE-TLDR v11 at head (wake body said v10 PREPPED/DISABLED — followed fresh v11), 
- [history:killed] ×2 — changed: PDF-ASSEMBLE v10->v11: passed kill_at 2026-12-16T14:36:46+00:00 (20 min)
- [mint] ×1: F2 step 6 panel_map.json/dir not pre-created at mint as type step 1 requires, worker created target dir/file via --emit [L:mint]
- [untagged] ×1: collision first pick PDF-ASSEMBLE-U10-noema-R4 claimed locally by Execute-1149 but remote already CLAIMED Forward-1148 16:50:05Z, guarded claim push refused, local claim discarded, no work on it, re-synced and re-picked; lane_wake claim-com
- [untagged] ×1: BLOCKED step 2 deliverable 7 score_source impossible as minted: score_source_json pretty multiline, pin 8cbde8e82e34dc52335aff7dedb2dc1c1f344779deb459b714138c1ed6bdb2cf hashes multiline form, check hashes single score_source: line (preimage
- [mint] ×1: F1 step 2/5 objective says pdfscore null score but pdfscore.py 12 returned score 66.0 label held≤79, copied verbatim current values not objective [L:mint]
- [mint] ×1: F1 step 2 deliverable 7 score_source exit 1: minted score_source_json is pretty JSON with 14 newlines and pin 8cbde8e8 hashes that multiline form, but the check hashes one extracted score_source: line, so no honest record passes (compact fo
- [history:blocked] ×1: score_source pin minted as pretty multiline JSON; deliverable 7 hashes single score_source line, impossible as minted - remint with compact pin (same pin both sides)
- [history:blocked] ×1: step 2 deliverable 7 score_source: minted score_source_json pretty multiline, pin hashes multiline form, check hashes single score_source: line - no honest record passes; fix at mint/type: pin single-line JSON or check multiline; PDF+record

### PDF-LEGIBILITY
- [picker] ×1: F1 step 4/5 double claim race: TestB-1222 session log step 4 claimed same instance 12:23 and Context-1223 claimed it 12:24, claimed_by overwritten, shared target files raced [L:picker]
- [untagged] ×1: sync head bcce4b9be994012f5ef6f6fb12fcda7254467b0e fetch 44 then resync d07180d1294da0846ecefa68ea408930d3b166f1 fetch 38, all five sync-set files present (hq_append.py, clock.py, HQ.json 2108593 bytes, LESSONS.md, team_post.py); fresh type
- [untagged] ×1: BLOCKED step 2 deliverable 1 checklist check impossible as minted: check cats plans/job_instances/PDF-LEGIBILITY-U10-noema-R1.files/panel_ids.txt which does not exist at sync head 7fc1dd9ca65900388390dae502d1ba70a68f751f (only ravi twin .fi
- [picker] ×1: F1 step 8 claim race: lane_wake CLAIMED for TestB-1222 (kill 2026-12-16T17:33:11Z, claim-commit queued CLAIM-TestB-1222, WARN instance not on FETCH_HEAD) but local instance claimed_by flipped to Context-1223 at 17:24:07Z and then SUBMITTED,
- [mint] ×1: F2 step 7 target render-1.png is the cover page only, panels start page 2, so the committed render carries no panel legibility evidence [L:mint]
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F3 step 10 jobcommit seal-files gate regex \\bsubmitted\\b also matches submitted none (BLOCKED) and its blocked plant is defined but unasserted, refusing a blocked TLDR without instance files (exit 35) [L:engine]
- [mint] ×1: F1 step 10 render_file render-1.png is the cover page only, panels are pages 2-4, so committed render carries no panel legibility evidence (all 4 pages rendered/read in scratch instead) [L:mint]
- [picker] ×1: F2 step 7 lane_wake WARN instance not on FETCH_HEAD (unlanded mint, half 1 no evidence) though claim-commit queued CLAIM-TestB-1225 [L:picker]
- [history:blocked] ×1: step 2 deliverable 1 checklist check reads plans/job_instances/PDF-LEGIBILITY-U10-noema-R1.files/panel_ids.txt missing at sync head 7fc1dd9ca659 (only ravi twin .files minted); checklist+render+note sealed, checks 2-4 exit 0, check 1 exit 2

### PDF-PANEL-IMAGE
- [fm] ×4 **ACTION**: F3 submit record still names lead inbox plans/hq/inbox_ravi/ instead of <instance_id>.files/submit.md, written exactly there as check requires, repeat [L:fm]
- [input] ×3 **ACTION**: F1 step 2 prompt input: pinned prompt verbatim twice both collage-split (gen1 fbc9486e-0b94-4096-b870-cb49e18ad8ff bottom strip of 4 sub-panels plus right inset, gen2 573aee9e-d04e-4603-904e-7ddee4fb4f15 top panel plus 3 bottom sub-panels k
- [fm] ×2 **ACTION**: F2 [L:fm] step 6: deliverable submit record still names lead inbox path instead of <instance_id>.files/submit.md, written exactly there as check requires, migration at next bump
- [input] ×2 **ACTION**: F1 step 2 pinned prompt_file briefs/P6.prompt.txt bans speech balloons yet 2 verbatim generations both drew them (gen1 empty balloons, gen2 balloons with pseudo-text marks); language-cluster/comic-collage wording invites balloons, skill for
- [mint] ×2 **ACTION**: F1 step 6 hq_note check exit 1: lead_inbox fill is ravi so minted deliverable path/check is plans/hq/ravi/PDF-PANEL-IMAGE-U8S2P3-ravi-PROD-submit.md, but target_files names plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U8S2P3-ravi-PROD-submit.md (cor
- [history:blocked] ×2 **ACTION**: step 2 prompt input: 2 verbatim generations both drew speech balloons despite prompt ban (gen1 empty balloons kept as evidence, gen2 pseudo-text); language-cluster/comic-collage wording invites balloons, upstream prompt fix needed, never qu
- [history:blocked] ×2 **ACTION**: step 2 prompt input: 2 verbatim generations both collage-split (gen1 bottom strip+right inset, gen2 top+3 bottom sub-panels kept evidence); skill collage-split seal BLOCKED route prompt upstream
- [untagged] ×11: lane_wake claim-commit path refusal exit 6 again (jobcommit --files path job_instances/... missing plans/ prefix, same bug as 1004 both picks); claim landed via guarded push 4410e2f529e9897e0876ebb5e847264472826b16 readback ok before genera
- [untagged] ×7: sync head 63a1560ce7b2be98b792973d5808f0a48dcd335d fetch 14, all five sync-set files present (hq_append.py, clock.py, HQ.json, LESSONS.md, team_post.py); OPS-LANE-TLDR v11 at head (wake body said v10 PREPPED/DISABLED — followed fresh v11), 
- [untagged] ×5: sync head 2f631085666b6dc44debfd23ebd2dee0a0613d97, fetch 204 blobs, all five sync-set files present (hq_append.py, clock.py, HQ.json, LESSONS.md, team_post.py); OPS-LANE-TLDR is v11 at head (wake body said v10 PREPPED/DISABLED — followed f
- [untagged] ×3: fresh types OPS-LANE-TLDR v11 (body said v10, followed fresh v11) / OPS-LANE-RESPOND v9, lanes.noema.yaml Execute=builder; previous pair 0613 TLDR + 0613-resp accept present at sync head c04b7211164dd1479f5c749bc0f5aa4cacd1e155; queue no lo
- [untagged] ×3: sync head b8bfb0a9773c1af2452b57423833ed4493e2d3b6, changed-files fetch 87 blobs, all five sync-set files present locally (hq_append.py, clock.py, HQ.json, LESSONS.md, team_post.py); OPS-LANE-TLDR is v11 at head (wake body said v10 — follow
- [mint] ×2 — changed: core/jobs/mint_followons.py committed 2026-12-16T09:45:42+00:00: F2 [L:mint] step 3 picker SKIPPED PDF-SEG-CONTEXT-U9S2-ravi-PROD (PDF-SEG-CONTEXT@v12 not graduated v10, post-graduation bump unproven)
- [engine] ×2 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F4 step 16 jobcommit TLDR-P0617 exit 1 no job file (REPORT_ID allows TLDR-<HHMM> only, rowless instance pattern excludes png), queued as TLDR-0617 instead [L:engine]
- [untagged] ×1: F1 step 1/claim: lane_wake exit 4 "STANDARDS: cannot read video.json: [Errno 2] No such file or directory: 'video.json' — STOP, do not run without them"; instance carries no video_json fill and standards_groups transcript,visual, so lane_wa

### PDF-SEG-CONTEXT
- [check] ×13 **ACTION**: F1 commit line queued TLDR-P0450 required by this lane body fails OPS-LANE-TLDR v10 deliverable-1 regex (allows TLDR-<HHMM>, not TLDR-P<HHMM>), repeat [L:check]
- [fm] ×13 **ACTION**: F3 submit record still names lead inbox plans/hq/inbox_ravi/ instead of <instance_id>.files/submit.md, written exactly there as check requires [L:fm]
- [cron] ×13 **ACTION**: F2 step 1 cron-mandated jobcommit id TLDR-B0452 still fails the OPS-LANE-TLDR v10 commit regex, so this wake queues TLDR-0452b [L:cron]
- [cron] ×5 **ACTION**: F1 step 6 context deliverable check exit 1 as minted in this lane (cite root unprovisioned: --root . is not a git repo here, no SZ_GIT_ROOT), passes verbatim once SZ_GIT_ROOT points at the fetched repo mirror; lane provisioning should set i
- [cron] ×5 **ACTION**: F1 step 7 context deliverable check needs SZ_GIT_ROOT provisioned to the repo mirror in this lane (--root . is not a git repo here), passes verbatim once set; lane provisioning should set it so the minted check runs as written [L:cron]
- [cron] ×3 **ACTION**: F2 [L:cron] step commit: cron body PART A step 3 still names jobcommit <instance_id>, contradicting the proven TLDR-<HHMM> route until the engine rowless allowlist lands
- [check] ×3 **ACTION**: F4 [L:check] step 8 deliverable check --root . is not a git repo in polish tree, passed only with SZ_GIT_ROOT=repo mirror set
- [history:escalated] ×2 **ACTION**: producer held twice: PDF-SEG-CONTEXT-U9S3-ravi-PROD
- [engine] ×3 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F1 [L:engine] step commit: jobcommit under the instance id is the proven rowless refusal from Context 2350/0010, so this run commits under TLDR-0020 per that history instead of repeating the failed call
- [fm] ×3 — changed: PDF-SEG-CONTEXT v9->v12: F3 [L:fm] step 2: deliverable submit record still names a lead inbox path (plans/hq/inbox_ravi/...) instead of <instance_id>.files/submit.md, written exactly there as the check requires, migration at next bump
- [picker] ×1 — changed: core/jobs/lane_wake.py committed 2026-12-16T14:46:34+00:00: F1 [L:picker] step 4 lane_wake SKIPPED 5 PDF-SEG-CONTEXT-*-ravi-PROD (U6S1/U8S1/U9S2/U10S1/U11S1) type v12 not graduated v10, this CONF run is the confirmation
- [mint] ×1 — changed: core/jobs/mint_followons.py committed 2026-12-16T09:45:42+00:00: F2 [L:mint] step 4 WARN unreadable instance PDF-SEGMENT-U7-ravi-PROD-R-R.md mapping values are not allowed here
- [fm] ×1: F3 [L:fm] step 7 deliverable submit record still names lead inbox plans/hq/inbox_ravi/... instead of <instance_id>.files/submit.md, written exactly there as check requires
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F2 step 4 picker WARN unreadable PDF-SEG-IMAGE-U6S1-ravi/noema-R4-R duplicate front-matter keys, skipped by picker [L:engine]
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F1 step 12 jobcommit TLDR-0542 refused exit 14 review block missing keys because plans/jobs/ctx/6177.md already carries id TLDR-0542; queued as TLDR-0542b instead [L:engine]

### PDF-SEG-DRAFT
- [cron] ×4 **ACTION**: F1 step 9 cron-mandated jobcommit id TLDR-B0501 still fails the OPS-LANE-TLDR v10 commit regex, so this wake queues TLDR-0501b [L:cron]
- [cron] ×3 **ACTION**: F2 [L:cron] step commit: cron PART A step 3 names jobcommit <instance_id>, proven rowless refusal in prior wakes, so queued under TLDR-0100 instead of repeating the failed call
- [fm] ×15 — changed: PDF-SEG-DRAFT v14->v15: F2 submit record still names lead inbox plans/hq/inbox_ravi/ instead of <instance_id>.files/submit.md, written exactly there as check requires [L:fm]
- [check] ×6 — changed: PDF-SEG-DRAFT v14->v15: F2 commit line queued TLDR-P0447 required by this lane body fails OPS-LANE-TLDR v10 deliverable-1 regex (allows TLDR-<HHMM>, not TLDR-P<HHMM>), repeat [L:check]
- [fm] ×4 — changed: PDF-SEG-DRAFT v14->v15: F2 [L:fm] step 2: deliverable submit record still names a lead inbox path instead of <instance_id>.files/submit.md, written exactly there as the check requires, migration at next bump
- [engine] ×4 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F1 step 10-12 jobcommit REPORT_ID regex allows only TLDR-<HHMM> self-mint while cron and OPS-LANE-TLDR v11 name TLDR-B<HHMM> (repeat of TestB 0616 F3), worker created the standing-report row plans/jobs/ctx/TLDR-B0622.md in jobcommit's own t
- [history:escalated] ×3 — changed: PDF-SEG-DRAFT v14->v15: producer held twice: PDF-SEG-CONTEXT-U9S3-ravi-PROD
- [engine] ×2 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F3 lane_wake printed 12 WARN unreadable-instance lines (duplicate front-matter keys in PDF-SEG-IMAGE-U6S1-noema-R4-R.md and PDF-SEG-IMAGE-U6S1-ravi-R4-R.md) while claiming cleanly [L:engine]
- [mint] ×1 — changed: core/jobs/mint_followons.py committed 2026-12-16T09:45:42+00:00: F1 [L:mint] step 2: objective says PDF-SEG-DRAFT v13 while type_version/injected say v14, ran v14 as pinned
- [cron] ×1: F3 [L:cron] step commit: cron body PART A step 3 names jobcommit <instance_id>, proven rowless refusal (Context 2350/0010/0020), so committed under TLDR-0030 instead of repeating the failed call
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F3 [L:engine] step 6: stale local draft.json/briefs from the phantom Context-0030 run were present in the working tree while absent from remote FETCH_HEAD tree, overwrote with a fresh draft from pack+transcript; first jobcommit TLDR-0100 ca
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F1 step 12 jobcommit TLDR-0602 refused exit 14, id collides with plans/jobs/ctx/6202.md done row carrying a short review block; committed as TLDR-0602c instead [L:engine]
- [untagged] ×1: claim commit 5aa735c49f819524f17926e1831b20cc81168ec7 landed before work per type step 1 (parent 8a4b69bdd2b96ca101b339adc9cc3c3849de6462, head had moved from sync head a804a34bb3c283b0d160fdc6f2aefa23a87e6a11, PATCH force=False on fresh he
- [untagged] ×1: OPS-LANE-RESPOND at head is v8 (cron body said v7; v8 adds commit-path gate refusing resp missing picked/tldr_commit/agent_session/session_log) and its Report trailer still says OPS-LANE-RESPOND@v7
- [mint] ×1: F1 step 3 picker SKIPPED 5 PDF-SEG-CONTEXT production instances (U10S2-R,U11S1,U6S1,U8S1,U9S2) minted at v12, graduated v10, still unproven [L:mint]

### PDF-SEG-IMAGE
- [mint] ×3 **ACTION**: F2 step 3 lane_wake WARN fresh-git claim check instance not on FETCH_HEAD (unlanded mint or no mirror) [L:mint]
- [cron] ×3 **ACTION**: F3 step 10 cron-mandated jobcommit id TLDR-B0407 still fails OPS-LANE-TLDR v10 commit regex (0401 F1, 0405 F2, unfixed), so this wake queues TLDR-0407b [L:cron]
- [history:blocked] ×3 **ACTION**: lettering check cannot pass: transcript_sha minted 64-hex sha256 488d3f029de7db0a78ede58e71da295b69a67f91 but check compares git hash-object blob 488d3f029de7db0a78ede58e71da295b69a67f91; pages.json built, other 3 deliverables pass; fix min
- [mint] ×2 **ACTION**: F1 step 8 lettering check cannot pass: transcript_sha minted as sha256 891091586b0b068682b802edec3de8a8dee53aabd6b800b49771fd1f278d3d3f but check compares git hash-object 488d3f029de7db0a78ede58e71da295b69a67f91 (siblings U13S1/S2/S3/S6 car
- [untagged] ×2: balloons carry no coordinates in pages.json so never-cover-picture is reviewer-judged at assembly, stated in submit note; claim and seal land in one commit this wake (no separate claim commit before work, claimed_at stamp in instance front 
- [untagged] ×2: lane_wake claim-commit path refusal exit 6 again (jobcommit --files path job_instances/... missing plans/ prefix, same bug as 1004, 1031, 1043, 1049 and 1055); claim landed via guarded push 24250c224d8d05b9a5a0264051a385e1acb6b4c9 readback 
- [history:blocked] ×2 — changed: PDF-SEG-IMAGE v10->v11: lettering check axis_labels: draft panels missing axis_labels key (null) vs type-required []
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F1 [L:engine] step 3 redo instance target_files/deliverable paths still name predecessor R1 (pages.json, submit note, hq_note check --instance PDF-SEG-IMAGE-U7S1-ravi-R1) not R1-R, so committing only target_files would repeat the 0330 split
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F1 step 8 seal refused: minted instance front matter carries two merged generations with duplicate keys (lifecycle CLAIMED + CLAIMABLE, claimed_by Context-0502 + '', held_on/objective/claimed_at/reviewer_writer/side/priority/history/kill_at
- [mint] ×1: F1 step 3 mint may_create_paths names plans/job_instances/PDF-SEG-IMAGE-U13S2-ravi-PROD/pages.json (wrong segment) while target_files correctly names the S6 pages.json, and lane_wake warned instance not on FETCH_HEAD (unlanded mint) [L:mint
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F2 step 10 jobcommit refused CLAIMED->DONE skips non-maker stamp: Production-agent review-yes stamped DONE 11:54:54 in shared tree after worker SUBMITTED seal and before worker commit, so instance file excluded from TLDR-1153 commit [L:engi
- [untagged] ×1: sync fetched 932 files (changed-only vs prev tree but base copy lacked them locally) taking ~9 min of wall, no instance touched before claim; lane_wake WARN unreadable instance PDF-SEG-IMAGE-U8S1-ravi-R2 (block mapping parse error) on the r
- [claim] ×1: F1 step 5 seal landing duplicate-claim collision [L:claim]: Execute-0810 claimed 08:18 and Forward-0812 claimed same CLAIMABLE side:noema instance 08:20 (Forward TLDR 20261216-0812), both sealed SUBMITTED 08:25, Forward landed first, push g
- [untagged] ×1: previous Forward 0415 TLDR has no resp in tree at sync head 5c7d0f3b (one wake unanswered, not more than one; 0409 resp landed); claim and seal land in one commit this wake, so the duplicate cross-lane claim seen in 0409 resp (Execute re-cl
- [untagged] ×1: BLOCKED step 2 lettering check axis_labels — draft PDF-SEG-DRAFT-U6S1-ravi-R3 panels P1/P2 have no axis_labels key (jq null) vs type-required [] in pages axis_labels; built pages.json exactly per type (P1-P2 order, panel_images prompt_sha/i

### PDF-SEGMENT
- [cron] ×4 **ACTION**: F1 step 11 cron-mandated jobcommit id TLDR-B0401 still fails OPS-LANE-TLDR v10 commit regex and jobcommit REPORT_ID (0355 F2, unfixed), so this wake queues TLDR-0401b [L:cron]
- [fm] ×3 **ACTION**: F3 [L:fm] step 5 deliverable submit record still names lead inbox plans/hq/inbox_ravi/... instead of <instance_id>.files/submit.md, written exactly there as check requires
- [check] ×3 **ACTION**: F1 [L:check] step 9 OPS-LANE-TLDR v10 deliverable-1 check refuses this lane's queued TLDR-P0402 commit id (regex allows only TLDR-<HHMM>), repeat of 0359 F2, so checks 4/5: instance deliverables 3/3 and TLDR deliverable 2 pass, deliverable 
- [input] ×3 **ACTION**: F1 [L:input] step 4 pdf_segment_check.py exit 1: unit-12 TRANSCRIPT_LOCKED.md changelog bullets lines 32-35 (- B099.2 / - B100.1 / - B102 / - B102.1 objective-fix notes) refused as markdown beat-like lines, so deliverable check 1 cannot pas
- [history:blocked] ×3 **ACTION**: step 4 pdf_segment_check exit 1: unit-12 transcript changelog bullets lines 32-35 (- B099.2 etc) refused as beat-like lines; checker vs pinned transcript conflict, fix is lead-owned (checker scope or TX-AMEND), segments.json written 7 seg/1
- [check] ×2 **ACTION**: F2 [L:check] OPS-LANE-TLDR v10 deliverable-1 regex refuses queued TLDR-P0411 (allows only TLDR-<HHMM>), repeat of 0405/0409 F1; lane_wake also SKIPPED PDF-SEG-CONTEXT-U9S2-ravi-PROD (PDF-SEG-CONTEXT@v12 not graduated v10)
- [history:rejected] ×2 **ACTION**: stale submit note segments 6 != real 7, check1 exit 1
- [mint] ×3 — changed: core/jobs/mint_followons.py committed 2026-12-16T09:45:42+00:00: F2 [L:mint] step 2 picker SKIPPED PDF-SEG-CONTEXT-U9S2-ravi-PROD (PDF-SEG-CONTEXT@v12 not graduated v10, post-graduation bump unproven)
- [picker] ×3 — changed: core/jobs/lane_wake.py committed 2026-12-16T14:46:34+00:00: F1 [L:picker] step 4 lane_wake SKIPPED 4 PDF-SEG-CONTEXT-*-ravi-PROD (U11S1/U6S1/U8S1/U9S2) type v12 not graduated v10
- [untagged] ×1: F1 step claim/standards: lane_wake exit 4 "STANDARDS: cannot read video.json: [Errno 2] No such file or directory: 'video.json' — STOP, do not run without them" after CLAIMED; instance has no video_json fill so lane_wake.py:49 defaults to .
- [untagged] ×1: F1 step 9 checker: pdf_segment_check.py BEAT_ROW ([^|]*\S) captures the trailing pipe on empty-visual-note rows, so B075.1/B078/B082 parse as ending 'kinds. |'/'own. |'/'do. |' and ends_sentence is false despite a period; a first 5-segment 
- [engine] ×1 — changed: core/jobs/jobs.py committed 2026-12-16T17:23:50+00:00: F1 [L:engine] step commit: jobcommit under the instance id is the proven rowless refusal from Context 2350 F2 (instance deliverable paths refused), so this run commits under TLDR-0010 per that history instead of repeating the failed call
- [cron] ×1: F2 [L:cron body] step commit: cron body PART A step 3 still names jobcommit <instance_id>, which contradicts the proven TLDR-<HHMM> route until the engine rowless allowlist lands
- [fm] ×1: F1 [L:fm] step 5: deliverable submit record still names a lead inbox path instead of <instance_id>.files/submit.md, written exactly there as the check requires, migration at next bump
- [cron] ×1: F2 [L:cron] step 13: cron PART A step 3 names jobcommit <instance_id>, proven rowless refusal in prior wakes (0030/0100), so queued under TLDR-0140 instead of repeating the failed call
