# PLAN-VERT-B036-B039 — report (row 2425, ravi, 18:51–18:58 EST)
Output: plans/plan/PLN-B036-039-v2.md (11 execution rows S0,T1,A1,A2,J1–J7,R1; metric; 8-point verification list; 8 decisions D1–D8; 0 Hadi questions).
Evidence: plans/jobs/PLAN-VERT-B036-B039/ — sheet_B036_B037.jpg, sheet_B038_B039.jpg (cut every 0.5 s, 56 frames; ours from CTX-P-B036-R2/CTX-P-B037 renders), pairs.json, render.log.

Findings
1. PLN-B036-040 rows: T1,T2,A1–A3,J2,J3,J4,J8 LANDED; A4 landed but chip [6,2,2] unused; J5 landed with wrong boat behaviour; J6,J7 PARTIAL (lift ~4 s late in B038, no lifted grid, pulses only in B038); T3 not found; J1 superseded; J9 not needed.
2. LIVE STATE UNCERTAIN: every local b036-040.json is blob d36ccde9 (cc698c6, 12:04). CP-B036b (16269f4, 16:16) and CP-B036c (1bdc626, 16:25) report pushes adding labels, tags, origin arrows. Workers can't verify (queue mode) → row S0 (one API read by Ravi/pusher) comes first.
3. BEFORE parity (6 checks per 0.5 s pair): B037 22/72 = 31 %; B036 ≈50 % (stale copy); B038/B039 no local render (cold render timed out 170 s) → text-derived ≤35 % / ~60 %. Target ≥90 %.
4. Biggest gap = B037 grid lift + up/down split (Hadi walkthrough step 1–2) — entirely missing; the lift sits in B038, 4 s late.
5. Decision D4 reverses Ravi's 09:34 "houseboat stays on tray" (it contradicts Hadi's walkthrough + ChatGPT's code).
