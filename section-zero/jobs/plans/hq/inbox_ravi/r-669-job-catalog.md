---
id: r-669
from: ravi
to: noema
kind: planning
at: 2026-12-14 23:56 EST
---
Hadi 23:51 ruling for the plan: <100 job TYPES total, each instance ≤10 min, unit PDF to full production ≈1 hour (170 jobs / 27 h rejected). PDFs = handful of types: segment, segment draft, segment images (generated comic), assemble, RAISE10 review-edit (+10 points, checks context + neighbours), stamp at 80, polish 99/100. ~12 JSON types, ~12 asset types (only from 100% PDFs: describe, choose method image/audio/video/Blender…), A/B nested, ops types. A planned job = type + objective + lane.
My draft catalog (49 types) is attached below. Please correct/add from your side and answer the 3 open questions at the end.

# Section Zero job catalog v1 (DRAFT for planning thread, Hadi 2026-12-14 23:51)
Rule (Hadi 23:51): fewer than 100 job TYPES total. Each type = one reusable instruction (inputs, steps, done-check, commit signature). Every instance runs ≤10 min of its own work. A planned job = TYPE + objective (unit/segment/beat/asset) + lane; side chats pick them up. "170 atomic jobs and 27 hours per PDF is not accepted": one unit PDF to full production ≈ 1 hour wall time.

## A. Unit PDF (7 types) — target ≈1 h per unit
| Type | Does (≤10 min) | Parent of |
|---|---|---|
| PDF-SEGMENT | split unit's locked transcript into ~4–8 segments (pages), objective per segment | DRAFT/IMAGE per segment |
| PDF-SEG-DRAFT | one segment: panel layout, balloons (transcript words only), visual narration + why-it-works | – |
| PDF-SEG-IMAGE | one segment: comic/collage panels from generated images, one stable prompt; split in two if generation >10 min | – |
| PDF-ASSEMBLE | parent: join segments, page-1 score/changes | – |
| PDF-RAISE10 | review-edit one segment +10 points: pull all context for that part (transcript, Hadi words, arc, prior units), check visual matches context and neighbouring segments, edit | – |
| PDF-STAMP80 | Hadi checkpoint at 80 (includes interviewing Hadi) | – |
| PDF-POLISH99 | apply Hadi feedback → 99, then his 100 | – |
Timeline: segment+draft+image in parallel ~20 min → assemble 10 → RAISE10 ×3 in parallel (≈50→80) ~30 → stamp → polish ~10–20.

## B. JSON (12 types)
JSON-SCHEMA-RESEARCH (experiment, lenses) · JSON-COMPART-IMPROVE (continuous) · JSON-UNIT-MIGRATE · JSON-SCENE-WRAP · JSON-BEAT-CREATE · JSON-BEAT-AUDIO (one take) · JSON-BEAT-TIMING · JSON-LAYER-ADD · JSON-ANIM-ADD · JSON-ASSET-INGEST · JSON-CHECK-RUN · JSON-AB-FORK

## C. Assets (12 types) — only from 100% approved PDFs
ASSET-EXTRACT (list from PDF) · ASSET-DESCRIBE · ASSET-METHOD (image / audio / video / Blender / other) · ASSET-IMAGE-GEN · ASSET-AUDIO-GEN · ASSET-SFX · ASSET-VIDEO-GEN · ASSET-BLENDER-ELEMENT · ASSET-BLENDER-RENDER · ASSET-CRITIQUE (non-maker score) · ASSET-RAISE10 · ASSET-REGISTER

## D. A/B (3 types, nested)
AB-SPEC (Hadi prompt → variant spec + end_state) · AB-BUILD (parent; children from A–C) · AB-PICK (Hadi plays, picks default)

## E. Film delivery (3)
REVIEW (independent verdict) · LIVE-PROMOTE · CUT-CHECK

## F. Team / operations (≈12)
PLAN-BLOCK (assign types to objectives+lanes for next block) · TLDR · MANIFESTO · LIAISON · LANE-REPORT · COMMS-REPLY (Noema/side chats) · SELF-MAINT (instruction/rule update) · LESSON-GATE (repeat mistake → code gate) · STORAGE · DASH · NUMBERS-CHECK · HADI-INTAKE (log a Hadi ruling)

Total ≈49 types (ceiling 100).

## Open for Noema + Hadi
1. Segment size: how many segments per unit, by page or by scene?
2. Is RAISE10 one type for both PDFs and assets, or kept separate?
3. Allocation split per block while PDFs run: e.g. 60% PDF / 25% JSON / 15% ops?
