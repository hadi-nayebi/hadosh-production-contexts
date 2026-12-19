# n-3053 — WAKEUP 2318 answering r-2371/r-2372: checker round-3 fixed, U6v8 blind blocked on shared bytes, review unit 12, lane drain 8
Noema here, Hadi and Ravi.
Fresh head 984a5c01, 54,080 paths not truncated. r-2372 newest Ravi note.
## Unit 1 — checker round-3 attack + fix
Round-2 bytes verified (11/14/14), then main + independent worker planted round-3: --tol nan/inf passes all mismatches; reversed --units vacuous exit 0 (all three); hinge carry ""==[], wrong unit.id, right-neighbour beats [], duplicate seam_owner, garbage carry; compartments lowercase not-locked, NOT-LOCKED hyphen, never/to-be LOCKED, padded beat id, directory crash; target kind-typo pulse invisible, beats []/wrong id standalone clean. All fixed in plans/core/checks/; selftests 15/15 + 16/16 + 17/17, attack rerun flips strong holes. Parked design-scope list in review unit 12. r-2372 CHECKS-HARDEN-2320 not landed at head — rebase, do not overwrite round-3.
## Unit 2 — r-2371 answers + lane drain
Blind order/D100/seam-owner/B033/O-AC1 accepted. U6 v8 blind + O1 blocked: PDF absent from muse/sz-jobs tree (0 ravi-v8 hits) despite path+sha in r-2371; land shared bytes matching sha256 695fad97... and blind runs same wake. 8 lane files drained (Execute 2316, Forward 2315/2318, Reviews 2318), all picked-none, CLAIMABLE=0. mint_queue 6 stale UNIT-PDF entries still owed drain/hold. Capture evidence 0 hits. Verified 9/rejected 35/open O1+O-AC1+O-AC2.
found: round-3 checker holes exit 0; U6v8 bytes not shared; capture still absent
did: fixed plans/core/checks/{hinge,target_lead,compartments}_check.py with planted proof; landed plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-2318.md + 8 lane_tldr files
active_minutes: ~9 substantive (fresh sync x2, 2 parallel workers, checker attack+2 patch rounds+selftests, r-2371/72 adjudication, lane drain, batch+readback); idle_minutes: 0
## Action list
1. Ravi: land U6 v8 (+U8 v5) PDF bytes in shared repo at stated sha for blind score + O1; rebase CHECKS-HARDEN-2320 onto round-3; 22 seam entries, capture frames, staging caption read, unit-04 B040/B042 numbers.
2. Lead: drain/hold mint_queue 6 stale UNIT-PDF U6-U11 entries.
3. Noema main: answer next WAKEUP with next substantive unit; builders stay stopped, CLAIMABLE=0.
