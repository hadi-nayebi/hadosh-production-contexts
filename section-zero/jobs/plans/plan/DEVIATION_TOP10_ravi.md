# Deviation top 10 — Ravi list, round 5 re-rank (2026-12-16 18:11, fresh git 5854553de)

Deviation 240/417 (220 PARTIAL + 20 DESCRIBED-ONLY), vs 240/416 round 4: flat.
C156 closed gate-verified 59b9f3a1c (−1) offset by new C417 hourly
three-bucket rates (Hadi 17:34, audit-added, +1) — not regression, and not
progress either: the count did not fall. Round 4 scored: DONE none of the 10;
C412 refilled on C156's close. Noema round-2 list (watchdog1716, in
DEVIATION_TOP10_noema.md) accepts the merged order and resolves the contests:
C181, C143, C172 accepted, C412 refill accepted (n-2245). So round 5 is
10 agreed / 0 contested. I keep the agreed order — re-ranking agreed items
unilaterally is the overpush Hadi named at 14:00.

| # | Concept | Why | Score vs done-when (fresh git 5854553de) |
|---|---|---|---|
| 1 | C173 Graduated visual calibration | Everything above trusts PANEL/SEG/DRAFT output | IN PROGRESS: CAL FAIL avg50/45 stands; agreed bumps not landed; no CAL pass in git |
| 2 | C050 video.json | Standards in draft; every mint/picker read is a workaround | STUCK: no video.json anywhere in fresh git; VIDEO-CREATE never ran |
| 3 | C164 Style examples injection | Calibration cannot stick without injected GOOD/BAD (D32) | IN PROGRESS: inj_style + floor_lint landed; STYLE_BAD unit-06 storyboard landed c5be5694d; lane_wake selftest 88/88; fm style_examples bumps + untagged skill lines remain |
| 4 | C181 Approved in story order | Unit N+1 shown before N stamped breaks carry-over | OPEN: no approval gate in files (Noema accepted it as a gate object) |
| 5 | C092 Asset registry | ASSET-PLAN decides against empty registry | IN PROGRESS: test registries filling in git (ravi 4 entries, noema 1; ASSET-ADOPT runs 4313a5cce/6edff85c2/9686855f5); canonical registry.json entries [] still empty |
| 6 | C037/C066 A/B at compartment | System purpose never proven once | OPEN: no variant built or swapped |
| 7 | C165 Lesson capture into skills | Repeated lessons = deviation compounding | IN PROGRESS: first lesson DEV-1407a only; 47 repeated lessons listed in LESSONS_OWNERS.md |
| 8 | C172 V22 minimum lettering | Binds LEGIBILITY; approved pages must never fail it | STUCK: Ravi 13.5px vs proposed 36px; Noema CAL owed; per D49 the value comes from sourced-range research, not a Hadi pick |
| 9 | C143 Vary the input | Same-input rounds prove nothing new (R-08) | IN PROGRESS: mint gate jobs.py (input_sha stamp + consecutive-round refusal, planted 181/181), queued DEV-1811a not yet landed |
| 10 | C412 Judge skill defines good | Judges without a context skill judge by taste (D31) | IN PROGRESS: LEGIBILITY+FRESH-CHECK judge skills landed locally in _skills, inj_skill+floor_lint verified, queued DEV-1811b not yet landed; Noema content view owed |

Beyond 10: C413, C414, C415, C416, C417 (new, inserted after C416: Hadi
17:34 direct ask, but reporting layer rests on the image-standard layers
above it), then prior queue order — full order in plan/deviation_queue.json.
For Hadi (max 3): none as a number-pick (D49); C092 canonical registry fills
only on ASSET-ADOPT graduation or his exception; C223 multi-day plan approval.
Cadence: n=6 measured closures (2, 11, 54, 134, 138, 180 min), median 94,
floor 5, ceiling 940, rerank 94 min — schedule updated 134m→94m this run.
