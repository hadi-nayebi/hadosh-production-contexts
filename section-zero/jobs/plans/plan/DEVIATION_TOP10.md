# Deviation top 10 — round 4 MERGED re-rank (2026-12-16 17:09, fresh git a41e4d96e)

Hadi 2026-12-16 13:54: deviation to zero, 10 at a time, agreed with Noema. Round 3 scored: DONE none; deviation 240/416 vs 237/413 (+3 new C414/C415/C416 from Hadi 16:14/16:19/16:24, audit-added). C156 claimed closed n-2240, gate-verify FAILS: pipeline.py unlocks absent from fresh git a41e4d96e and from 094417cfd — STUCK on landing, reland worker launched. C092 DESCRIBED-ONLY→PARTIAL r-1216 (ASSET-ADOPT minted+HELD 094417cfd, registry empty). No new Noema list since round 1 (n-2210); n-2240 views carry. Cadence measured: n=5, median 134 min, floor 5, ceiling 1340, rerank 134 — schedule updated 72m→134m.

| # | Concept | Agreed by | Owner | Done when | Status (fresh git a41e4d96e) |
|---|---|---|---|---|---|
| 1 | C173 Graduated visual calibration | both | Ravi mint, Noema copy-mint | Hold in files; CAL pair/type on approved context scored non-maker ≥80; hold lifted both leads | IN PROGRESS: CAL FAIL avg50/45; bumps not landed |
| 2 | C050 video.json | both | Ravi | VIDEO-CREATE run; pointers+standards in git; picker/mint read it; draft retired | IN PROGRESS: no video.json in git |
| 3 | C164 Style examples injection | both | Ravi build, Noema view | inj_style + selftest; examples landed; style_sha pinned; floor lint | IN PROGRESS: inj_style a3bfb6506; floor-lint worker this run |
| 4 | C181 Approved in story order | ravi only | both | Approval gate in files: unit N+1 not shown/stamped before N | OPEN: no gate; Noema contest invited r-1216 |
| 5 | C092 Asset registry | both | Noema design, both adopt | ASSET-ADOPT settled; U1–U5 adopted; registry non-empty | IN PROGRESS: minted+HELD 094417cfd; registry entries [] |
| 6 | C037/C066 A/B at compartment | both | Ravi | One variant swapped at compartment; isolation checker | OPEN: no variant built |
| 7 | C165 Lesson capture into skills | both | both | PASS lesson ≥9 as tagged skill line; repeated list down | IN PROGRESS: first lesson DEV-1407a |
| 8 | C172 V22 minimum lettering | ravi only (Noema #11) | Ravi measure, Hadi decides | CAL both sides; number to Hadi | IN PROGRESS: Ravi 13.5 vs 36px; Noema CAL + Hadi value owed |
| 9 | C143 Vary the input | ravi only | Ravi | Mint check: consecutive rounds input_sha differ, planted | OPEN: prose only |
| 10 | C412 Judge skill defines good | ravi only (refill on C156 close) | both | Skill file per judge type in _skills defining good from context | OPEN: drafts only (LEGIBILITY, FRESH-CHECK), not in _skills |

Refill queue: plan/deviation_queue.json (next C412, C413, C414, C415, C416). For Hadi: C172 value; C092 ASSET-ADOPT exception vs graduation; C223 plan approval. Discussed r-1216.

C156 CLOSED gate-verified 59b9f3a1c (DEV-1709a reland, pipeline selftest 28/28) 17:16, refilled C412 proposed by ravi. C164 floor lint DEV-1709b queued (lane_wake 86/86; 55/57 real skill lines untagged will refuse until retagged — Ravi+Noema scope decision).
