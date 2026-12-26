# Section Zero Blender film

Goal ID: goal_67cd7f9be315
Goal slug: section-zero-blender-film

## Description
Section Zero / “Direction” is a 14-unit Hadosh Academy explainer film now being made Blender-only, with ChatGPT/Codex having built Units 1–6. After a reset, Ravi is rejoining the project to review or continue the units as Hadi directs.

## Current state (Ravi's notes, refreshed Dec 25, 2026 02:13 EST)
- Hadi rejected the Dec 24 Units 3–6 finals after watching joined Units 1–6. Method since Dec 25 00:06: one unit at a time, rebuilt professionally scene-from-code (declarative spec → `kit/build_unit.py`, library .blend assets, sparse keys, Constant hide_render), Unit 1 first as the pattern.
- Atomic fix (Hadi's yes 01:55): spec edit <5 min → auto regenerate (~1 min) → every-frame compare against footage actually reused → render only changed frames.
- Unit 1: `unit1-final/Atelier-Ravi-GEN.blend` code-complete; re-list 126/126, gate and compare PASS. Full Cycles render started 01:43; 183/1356 frames at 02:09, ~9.1 s/frame, finish ~05:07 (estimate). Then `assemble_u1.py` → Unit-01-GEN.mp4 + joined Units-01-02-GEN.mp4 (Cut 16 Unit 2), for Hadi to watch and lock.
- Unit 2: next. Rebuild jobs registered (U2-*); dump/benchmark/build wait for the Blender slot after the Unit 1 render; native full-Cycles render, no splicing into old footage. Payoff test: reach render start clearly faster than Unit 1's ~97 min.
- Units 3–6: held at their checkpoints until their turn.
- Waiting on locks: Cut 17 publish, speed test, Unit 7 (all after Hadi locks Units 1–6 having watched them).
- Ops: register `hidden_files/ops/jobs.json` (write via jobsdb.py); dashboard every 20 min working (DASH-V2, drift check + gaps since Dec 22); daily sync ~21:30.
