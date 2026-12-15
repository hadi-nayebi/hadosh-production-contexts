# Group 1 — Unit PDF (v2 PROPOSAL, for Hadi + Noema, not approved)
Starts from: the locked consolidated transcript of the unit (exists for all 14 units).
Ends with: a 100% approved PDF, which opens the asset lines and the visual JSON layer.
Target: about 60 minutes of our work per unit, plus Hadi's stamp. Every job ≤10 min of its own work.

| # | Type | Kind | Own min | Input → Output | Why it exists |
|---|---|---|---|---|---|
| 1 | PDF-SEGMENT | atomic | 5 | locked transcript + previous unit's approved PDF → segment map: 4–8 segments cut where the picture changes (scene), beats + lines + objective each | lets segments be built in parallel; a cut by picture, not by page, keeps one setting per segment |
| 2 | PDF-SEG-BRIEF | atomic | 5–8 | one segment + arc step + Hadi's dated words + carry from previous unit + visual grammar → brief file | Hadi's "a job that makes the information": the image job never has to think or hunt |
| 3 | PDF-SEG-IMAGES | atomic (splits in two if generation >10 min) | 5–10 | brief + the one stable comic prompt → generated comic/collage panels | fast pictures, not production assets |
| 4 | PDF-SEG-NARRATION | atomic | 8 | brief + transcript → per beat: time, camera and why, assets named, frame position, how things move, why-it-works; balloons = transcript words only, max 2 per panel | the visual story Hadi reads; feeds the JSON later |
| 5 | PDF-ASSEMBLE | composite (parent of 2–4 for every segment) | 5–10 | all segments → one PDF, page 1 with score, changes, gaps | joins parallel work; parent time excludes children |
| 6 | PDF-SCORE | atomic | 5 | PDF → honest score out of 100 by a non-maker (pdfscore) + list of weakest segments | the maker can't see its own garbage; tells RAISE10 where to go |
| 7 | PDF-RAISE10 | atomic | 10 | one weak segment + all sources for that part + neighbouring segments → edited segment, about +10 points | the main improvement job; two run side by side |
| 8 | PDF-CARRY-CHECK | atomic | 5 | this PDF + previous approved unit + next unit's transcript → continuity list (objects, colours, camera, grammar carried in and out) | units are approved in story order because visuals carry |
| 9 | PDF-STAMP80 | composite (Hadi) | 10 own | PDF at honest 80 → shown to Hadi with voice note; his words captured as feedback items | his checkpoint; interviewing him lives here |
| 10 | PDF-FEEDBACK-APPLY | atomic (one per feedback item) | 5–10 | one Hadi item → edited panel/narration | polishing toward 99 in small verifiable steps |
| 11 | PDF-FINAL99 | composite | 10 own | exact final file → fresh producer-excluded check on that SHA → Hadi's 100 → release to shared pack | locks the anchor every later job checks against |

Timeline for one unit: SEGMENT 5 → per segment BRIEF 5, then IMAGES + NARRATION side by side 10 (all segments in parallel) → ASSEMBLE 10 → SCORE 5 → RAISE10 ×2 side by side 10 → CARRY-CHECK 5 → SCORE 5 ≈ 55–60 min → Hadi stamp → FEEDBACK-APPLY items in parallel 10 → FINAL99 10.

Open questions: (a) is CARRY-CHECK its own job or part of RAISE10? (b) should a transcript A/B variant re-enter at PDF-SEGMENT or at PDF-SEG-NARRATION?

## Category map (groups to settle one at a time, in information-flow order)
1 Unit PDF (this file) · 2 Transcript layer upkeep + A/B · 3 Audio production · 4 Unit/scene/beat JSON production (compartments) · 5 Visual asset creation (from 100% PDFs) · 6 Visual layer into JSON · 7 Visual choreography/animation · 8 Reviews and checks · 9 A/B variants · 10 Live delivery · 11 Team operations (TLDR, side chats, comms, self-maintenance)
