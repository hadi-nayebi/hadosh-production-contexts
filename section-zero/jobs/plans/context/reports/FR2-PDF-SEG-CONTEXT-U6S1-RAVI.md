# FR2-PDF-SEG-CONTEXT-U6S1-RAVI — first-run job 2, Ravi side (stopped at claim step)

## STATS
- type PDF-SEG-CONTEXT v6 -> v7 (fix in this run); instance PDF-SEG-CONTEXT-U6S1-ravi, lifecycle HELD on PDF-SEGMENT-U6-ravi
- wall clock: handoff read 20:11:50 -> checks pass 20:13:10 EST (1.3 min work); no claim, no own_minutes (kill clock never started)
- pack: plans/job_instances/PDF-SEG-CONTEXT-U6S1-ravi/context_pack.md, 13 cited claims, standards T1-T4 + V1-V37 (whole injected groups), carry_in none
- checks: D1 pdf_checks context exit 0 (at v7 --root git mirror); D2 container_checks note exit 0

## CLAIMS (findings)
1. BLOCKED AT STEP 1 (claim): ready_when wants PDF-SEGMENT instance DONE; job 1 instance is SUBMITTED (cross-review accepted per Ravi-main 20:11, but no review stamp in the engine). jobs.py readiness HELD, claim refused. SUBMITTED->DONE is not a legal transition; only review --by <non-maker> reaches DONE, and the maker may not review own work. The board cannot advance until the reviewer stamps the review. Work product was still built and checked so the run is not wasted; instance stays HELD, unsealed.
2. TYPE FIXED v6->v7: deliverable check `--root .` can never pass from the plans/ working tree (not a git repo; every cite unresolved, exit 1 measured). v7 takes <git_root> fill (a repo holding the cited commits) and says cite paths are repo-root-relative. check_types 0 defects. Claim lock PDF-SEG-CONTEXT.fix.v6.
3. READY_WHEN un-runnable: `pdf_checks segments` on the real U6 transcript exits 1 ("beats missing B056, B066") because its beat scan reads the boundary prose naming neighbour beats; the segment check that passed job 1 is pdf_segment_check.py. ready_when names the wrong checker for prose-bearing locked transcripts.
4. instance_fill has no source-sha pins (job 1 type had resolve transcript_sha); source[] shas are hand-filled, nothing checks them.
5. scope.segment has no naming rule: job 1 segment ids are S1/S2/S3 (not unit-unique); used S1. carry_in form <unit>/<prev_segment> implies unit scoping the segment id itself lacks.
6. standards_ids: type example shows a subset (T1 T2 V5 V7) but standards_groups injects whole groups; used all 41 ids. Type should say whole groups or name the subset rule.
7. Step 2 "harvest reference frames" has no deliverable home: pack shape allows only header + cited claim lines, no frame list. Dropped frames; type should say where frames go or drop the phrase.
