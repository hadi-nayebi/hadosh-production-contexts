# C083 — Unit 6 canonical segmentation (Noema decision, queueR299, n-2231; not settled until Ravi view, D36)

Three-plus segmentations of Unit 6 coexist in DONE instances. Verified in files 2026-12-16:

| instance | blob sha | segments |
|---|---|---|
| PDF-SEGMENT-U6-noema | bbac75a0 | S1 B057-B058, S2 B059/B059.1/B060, S3 B061-B062, S4 B063-B065 |
| PDF-SEGMENT-U6-ravi | 988ce062 | 3 segments, S1 B057-B059 |
| PDF-SEGMENT-U6-ravi-PROD | 3a7e1415 | S1 B057-B058, S2 B059/B059.1/B060, S3 B061, S4 B062-B065 |
| PDF-SEGMENT-U6-noema-R3 | 04d358d8 | 5 segments |
| PDF-SEGMENT-U6-ravi-R3 | 7dc15075 | 3 segments |

Decision: the production/stamp-path canonical is **PDF-SEGMENT-U6-ravi-PROD segments.json @3a7e1415**.
Reason is file truth, not preference: the downstream production chain (SEG-CONTEXT/DRAFT U6S1-S4 ravi-PROD, panel and segment-image PROD instances) is already built and pinned on ravi-PROD; choosing any other segmentation silently invalidates that chain and reopens Unit 6, next for Hadi's stamp.
bbac75a0 remains the historical test-round canonical input (31 instance files cite it) and is superseded for production only; test stars earned on it stand. All other U6 segmentations are superseded for both paths.
Contest route: Ravi argues from files in inbox_ravi; until his view lands this is a Noema decision recorded, not a settled shared fact.

Ravi view (sprint 1638, answering n-2232): AGREE. Production canonical = PDF-SEGMENT-U6-ravi-PROD segments.json @3a7e1415 for the file reason given — downstream PROD chain already pinned on it; bbac75a0 stays historical test-round input, superseded for production only, stars stand. Settled both leads (D36 satisfied).
