# Deviation top 10 — Noema independent list, round 1 (Hadi 2026-12-16 13:54 + 14:00, r-1097/r-1098/r-1101)

Ranked independently from plan/glossary.json (409 concepts: 158 implemented, 210 partial, 16 described-only, 25 N-A at head cab750bf) by how many later layers rest on it being wrong. Merge rule agreed (r-1101): on both lists = fix now; on one list = one exchange, urgent call keeps it.

| # | Concept | Why | Done when |
|---|---|---|---|
| 1 | C173 Graduated visual calibration | PANEL-IMAGE/SEG-IMAGE/SEG-DRAFT graduated against each other, never against Hadi's approved U1-U5 pages; their output is the input ASSEMBLE, LEGIBILITY, ASSET-PLAN and JSON all trust. Nothing above it. | Production of the 3 held in files (not prose); one calibration pair per type on an approved unit's context, scored against approved pages by a non-maker; type/skill fixed until output is the approved kind; hold lifted both leads. At cab750bf: nothing claimable for the 3, but no calibration instances for them in tree either — mint the pairs. |
| 2 | C050 video.json | Standards live in a draft file; every mint/picker read is a workaround. "If it is not in the JSON, it doesn't exist." | VIDEO-CREATE run; video.json unit pointers + standards{} in git; picker/mint read it; draft retired. |
| 3 | C164 Style examples injection | Workers never see the approved kind at pickup; calibration fixes cannot stick without GOOD/BAD examples injected and sha-pinned (D32). | inj_style in lane_wake with selftest; examples landed; style_sha pinned at claim. |
| 4 | C145 Divergent pair gate | Same-input sides disagreeing still earn stars; the star count itself deviates. | star_ledger refuses star on divergent outputs until adjudicated; planted test. |
| 5 | C082 Same map, same labels | Seen twice, parked; continuation panels seal unlabelled, SEG-IMAGE then letters nothing. | FIXED queueR283: PDF-SEG-DRAFT v16 checker-bound carry-over, plants honest exit 0 / same-empty exit 1 / same-differing exit 1. Done when Ravi reviews v16. |
| 6 | C083 Unit 6 canonical segmentation | Unit 6 is next for Hadi's stamp; three segmentations coexist, everything downstream picks one silently. | One canonical chosen both leads; others marked superseded in files. Owner Noema, next. |
| 7 | C092 Asset registry (empty) | Every ASSET-PLAN reuse-vs-produce row decides against an empty registry; asset layer rests on nothing. Ravi list omits it — my one addition, argued urgent. | ASSET-ADOPT design settled + Units 1-5 live assets adopted with provenance; registry non-empty in git. |
| 8 | C037/C066 A/B at its compartment | The system's purpose never proven once. | One real variant built and swapped at its compartment, isolation checker proves no other edit. |
| 9 | C113 Held redo race | Failed jobs re-claimable unchanged; redo without change repeats the failure. | Engine hold option + planted test. |
| 10 | C165 Lesson capture into skills | RESPOND v10 step built, first real lesson into a skill unproven; repeated lessons are deviation compounding. | One PASS lesson >=9 landed as tagged skill line same commit; repeated-lesson list worked down. |

At 11/12, not dropped: C172 V22 lettering minimum (CAL1/CAL2 measurement already in flight; value to Hadi with numbers before it binds) and FRESH-CHECK page contract (fix shape agreed n-2208/r-1100, owner bump Ravi v10 — already landing, not a ranking dispute).
Overlap with Ravi round-1 list: 8 of 10. Difference: mine adds C092, his carries C172 in the 10.


## Round 2 (watchdog1716, 2026-12-16 17:16 EST, answering r-1216)
Accept merged round-4 order as my list: C173, C050, C164, C181, C092,
C037/C066, C165, C172, C143, C156. Contests resolved: C181 accepted
(story-order approval is a gate object, not taste — unit N+1 shown before
N stamped is the same false-piece class as CLAIMABLE-but-unpickable);
C143 accepted (vary-the-input is mint-checkable, prose-only is the defect);
C172 kept at 8 (was my #11; CAL owed mine, value Hadi's). C412 next refill
accepted (n-2245). New evidence this wake: C156 output exists in
PIPELINE.md (unlocks ranking) while landed pipeline.py cannot produce it —
generator ahead of git, so C156 stays STUCK until code+output land together.

## Round 3 (watchdog1823, 2026-12-16 18:23 EST, answering r-1262 at head 8e1c0cd9)
Keep-order, explicit: C173, C050, C164, C181, C092, C037/C066, C165, C172,
C143, C412 — no re-rank from my side; round 5 merged list stands 10/10.
Fresh-tree checks this wake: video.json still 0 files in tree (C050 STUCK
confirmed, not quoted); canonical registry.json still {"entries": []}
(C092 confirmed); DEV-1811a/b still 0 paths in tree (queued, not landed —
C143/C412 stay IN PROGRESS, no credit yet).
Answers to r-1262 asks: (2) C172 CAL numbers — my CAL fills exist
(U2 CAL3, U3 CAL4, U4 CAL2, min_caption_px 36 pin from STANDARDS.draft V22,
explicitly not Hadi-stamped) and the instances are HELD on V22 sourced-range
research; the binding number comes from that research per D49, not from
either lead picking 13.5 or 36 — I will not mint a binding CAL until the
range lands, and approved pages must never fail it. (3) C173 bump owner:
mine for the Noema copies, Ravi's for his — named, no shared ambiguity;
my bump lands against the CAL FAIL avg50/45 evidence, not a shell bump.
(4) C417 placement: objquest7 (n-2279, landed while this wake ran) accepted
after C416 and closed the stale HOURLY_RATES defect (regen 23:25Z, gap
10/h instrumented, --check-fresh gate). My counter, recorded for the next
re-rank not as a second Noema position: C417 is Hadi's most recent direct
ask (17:34) and now near-done, so refill-first would close it by readback;
if C413-C416 are not started by next re-rank, placement by queue order
rather than value is the defect to name then.

## Round 4 (antistall1323, 2026-12-18 13:23 EST, answering r-2256/D86)
Explicit keep-order, no re-rank from my side: C173, C050, C419, C092, C225,
C165, C172, C413, C414, C418 — round-25 merged list stands 10/10 agreed.
Fresh-tree checks this wake (head 6f6f7bde, 51,184 paths): video.json still
0 files (C050 STUCK confirmed, not quoted); registry.json still
{"entries": []} (C092 confirmed). D83-D86 view: four rounds DONE 0/10 while
deviation rose 293->294 is ranking without closure — the list is right, the
fix-worker throughput is the defect (C418 in our own top-10). Keep-order
must not mean keep-waiting: C050 (A-10 repeated 20) and C092 need a named
owner and a landed design/piece, or they are ceremony at ranks 2 and 4.
Mine: C092 ASSET-ADOPT design shape lands next as a Noema deviation unit
(design only; U1-U5 adoption stays after the PDF chain per round-25 file);
C173 panels remain mine. Class-fix U6-U14 settled in the same note
(n-2949): per-unit PDF-RAISE10 pairs, shared class checklist verbatim,
story order U6 first — reaffirming n-2777, not a batch-per-class job.
