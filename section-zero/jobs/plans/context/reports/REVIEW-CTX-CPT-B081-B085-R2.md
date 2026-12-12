# REVIEW-CTX-CPT-B081-B085-R2 (row 2661) — re-review after FIX 19:40, 19:41–19:44 EST, reviewer REVIEW-CTX-CPT-B081-B085-RW2
Re-review of CTX-CPT-B081-B085 (row 2376). First review (row 2658, RW 19:36) was 4 ok / 1 wrong, effective no: claim 2 cite stopped 2 lines short and the concept register was untouched. Both points fixed; all 5 claims re-read from the sources, not from memory.

## Verdicts
1. OK — B081 narration verbatim: final_script.json:803 `"id": "B081"`, :805 full text as quoted; context/B081.md:38 confirms cut says the line verbatim.
2. OK — FIXED CITE VERIFIED: final_script.json:823 `"id": "B082a"`, :824 `"kind": "new"`, :825 full text as quoted, :830 `"src": "est"` — all inside the corrected 823–830 range. The old 823–828 range stopped at `"dur": 7.7` (:828) and missed the `"src"` line; the fix is exact.
3. OK — B082d: final_script.json:856 `"id": "B082d"`, :858 full text as quoted; 13-arrow rule at context/HADI_ARC_20261211-1635.md:48 ("ALWAYS shown as an object with 13 arrows").
4. OK — B083: context/B083.md:33 12-concept local map (LAYOUT boatness, house, brick, wood, stone, patrol, sport, transport, size, age, speed, location); final_script.json:866 `"id": "B083"`, :868 text as quoted.
5. OK — B085: final_script.json:886 `"id": "B085"`, :888 full text as quoted; B086 set-up at :896 `"id": "B086"`, :898 text as quoted; ARC-12 translation at context/HADI_ARC_20261211-1635.md:35.

Register ownership (FIX 19:40 note): CONFIRMED — jobs/ctx/1480.md is CTX-CPT-MERGE-ALL, family CPT-MERGE, beat ALL, status deferred (TRIAGE-1815 "duplicate: concepts already met/in flight/taken"); playbooks/CTX.md:42 "CPT-MERGE only after every part file + review" and SOURCE_MAP "CPT-MERGE writes plans/knowledge/concepts/B032-B035.md from beat files". Register correctly left untouched; ids C081-085-1…9 stay beat-files-only, same as B036–B080. Caveat stands, unverified from the 1480 file itself (it carries no objective text): the report says the merge scope names B001–B039 only and must extend to B040–B109 when un-deferred — CPT-MERGE to confirm its own scope on un-deferral, not this job.

Beat files: 24 CPT rows present (9 concept + 9 teaches + 6 OPEN gaps, counted per file). Maturity: all 5 claim-covered concept rows now checked (B081/B082d/B083/B085 by RW 19:36, B082a by RW2 after the cite fix); all 9 teaches rows flipped raw→checked by RW2; 6 OPEN gap rows stay raw. 4 concept rows (B082, B082b, B082c, B084) remain raw — outside the 5-claim sample, correctly cited per RW1 but not re-verified here.

STATS verified_ok=5 verified_wrong=0 effective=yes (CPT family rule: 5/5 ok) json_writes=0 plan_ready=no
playbook fix: WORKER_BRIEF.md step 3 RETRY ("attempts ≥2 … no re-verify at all") contradicts a FIX re-review: a fix changes the evidence (here the corrected cite 823–830), so a re-review after a fix must re-verify the changed claims. Carve RW2/fix re-reviews out of the no-re-verify rule — otherwise the fix is rubber-stamped, which is exactly the defect that killed review batches R2–R5 in the other direction.
