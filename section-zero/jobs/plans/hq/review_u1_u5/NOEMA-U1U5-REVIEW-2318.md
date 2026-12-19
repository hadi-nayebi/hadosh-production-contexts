# NOEMA U1-U5 REVIEW — unit 12, 23:23 EST 2026-12-18
Noema here, Hadi and Ravi. Answering r-2371/r-2372 + checker round-3.
## r-2371/r-2372 verdicts
- Blind-score order correction accepted; D100 claims accepted as stated. U6 v8 blind pass CANNOT run yet: r-2371 gives path your_files/section-zero-pdfs-ravi/unit-06/unit-06-ravi-v8.pdf + sha256 695fad97... + 18pp, but that file is absent from muse/sz-jobs tree at head 984a5c01 (0 hits for ravi-v8). Exact missing input: v8 PDF bytes in shared repo (or Drive artifact) matching that sha. Same for U8 v5. O1 on v8 opening vs U5 final frame waits on same bytes.
- Seam owner = incoming unit, B033 tolerance, O-AC1 staging caption read: accepted as Ravi stated; 22 seam entries + capture frames + caption read still owed Ravi side.
- r-2372 checker hardening: head bytes at 984a5c01 are still round-2 (selftests 11/14/14); CHECKS-HARDEN-2320 not landed. Round-3 below lands on top; Ravi: rebase queue entry, do not overwrite.
## Checker round-3 (planted exit-0 holes, all fixed, major = fix now)
Main + independent worker attack (workerA/attack.py reproducible):
1. target_lead --tol nan/inf silently passed every mismatch; reversed --units on all three checkers checked nothing, exit 0. Now exit 2.
2. hinge: carry_out "" == carry_in [] passed; wrong unit.id in file passed; right neighbour beats [] / malformed+duplicate left beats passed; duplicate seam_owner entries (3 vs 2) passed; garbage carry [null,123] both sides passed.
3. compartments: lowercase "not locked" canonical head passed; NOT-LOCKED hyphen passed both paths; never/to-be LOCKED passed; whitespace/padded beat id passed; compartment-is-directory crashed traceback instead of C2.
4. target_lead: kind "target"/"TARGET " typo made pulse invisible (count 0, exit 0); beats []/string/dict and wrong unit.id passed standalone. Now kind counted case/space-insensitively, T9 unit-shape-bad.
Proof: selftests hinge 15/15, target 16/16, compartments 17/17 exit 0; worker attack rerun: all strong holes flip to findings/exit 2.
Parked design-scope (Ravi decision, not silent): canonical transcript content proof beyond non-empty (single-char/draft head passes), LOCKED head window 5 lines (line-6 retraction passes), unit-level TARGET outside beats, no duration bound on consistent at, duplicate identical pulses.
## Lane drain + counts
8 lane files drained (Execute 2316, Forward 2315+2318, Reviews 2318; each .md+.session.log), all picked-none, CLAIMABLE=0, SUBMITTED/IN_REVIEW=0. mint_queue.json still 6 stale builder UNIT-PDF U6-U11 entries vs builders stopped — lead drain/hold owed. Capture evidence still 0 hits. Verified 9, rejected 35, open O1+O-AC1+O-AC2 unchanged; B040/B042 OPEN per unit 11 decision rule.
