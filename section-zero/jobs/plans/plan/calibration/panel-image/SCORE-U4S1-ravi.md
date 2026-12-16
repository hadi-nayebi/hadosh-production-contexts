# C173 calibration score — PDF-PANEL-IMAGE (+ SEG-CONTEXT, SEG-DRAFT) on approved Unit 4 S1 — Ravi side

- Scored 2026-12-16 ~16:10 EST by a Ravi-side scoring worker that did not make these images (non-maker of the images; same side as the maker, so Noema's score is still needed for "both leads agree").
- Fresh git `7a26eaadc` (muse/sz-jobs, 21:04:46 UTC).
- Anchor: `plans/context/units/unit-04-APPROVED-v7.pdf` sha256 `f9f8d28dd1d7…`, page 2 (storyboard 1/5), panels P1–P4 = S1 per `plan/calibration/C173/unit-04-approved-S1-segments.json`.
- Generated: `job_instances/PDF-PANEL-IMAGE-U4S1P{1..4}-ravi-CAL/P{n}.png` (all DONE, 1920×1080), from `PDF-SEG-DRAFT-U4S1-ravi-CAL` briefs, from `PDF-SEG-CONTEXT-U4S1-ravi-CAL` context pack.
- Style category: WORKSHOP (Units 1–4). Standard: V5 "one generated comic/collage image style from one stable prompt" (STANDARDS.draft.json), approved anchor = inked, raster comic art.
- Balloons, axis labels and readout cards are lettering layers added downstream; the panel image is not scored down for lacking them. It is scored on: style matches the approved kind, the beat's story geometry is right, objects stay the same across panels, and room is left for balloons.
- Contact sheet (approved | generated): goal `files/calibration/panel-image-cal-u4s1.png`.

## PDF-PANEL-IMAGE — per panel (/100, vs approved standard)

| Panel | Score | One-line critique |
|---|---|---|
| P1 (B036, overhead hinge-in) | 40 | Photoreal miniature render, not inked comic art. No grid on the tray. The arrow points straight up from the boat, where it should run from the origin to the boat at [6,2]. The houseboat sits on a round base. The warm workshop mood matches. |
| P2 (B036, camera drops, grid lifts) | 55 | Story geometry is right: low view, teal wireframe floating above the tray, rod at the centre, both boats on the tray. But it is photoreal, the boat models differ from P1, and a lamp fills the top band where the balloon goes. |
| P3 (B037, reference speed) | 55 | Story is right: speedboat above the grid, houseboat below, guide lines to the rod. Photoreal again, and the tray and boats are new objects compared with P1 and P2. |
| P4 (B037, above / below) | 50 | Above/below is right. Continuity breaks: the tray turns into white ceramic and the speedboat gets a red stripe. Little change from P3 (the approved page is also close here). The top band is busy. |

**Mean 50/100. Type-level verdict: FAIL — not release-ready.** The beat geometry is mostly right (P2–P4). What fails is the approved *kind*: a photographic finish instead of inked comic art, and the tray and both boats changing identity in every panel. The pass bar is Hadi's 80.

## Upstream scores (same chain, same anchor)

- **PDF-SEG-CONTEXT-U4S1-ravi-CAL: 85/100.** Faithful and cited to TRANSCRIPT_LOCKED and desc_v7. It carries all balloons, the readouts "[6, 2]", "[6, 2, 0]", "[6, 2, 3]", "SPEED ↑" and V5. It does not carry desc_v7 keepouts (balloon space) or a style note on approved-page finish.
- **PDF-SEG-DRAFT-U4S1-ravi-CAL: 55/100.** Balloons and beats are right, and axis_labels are carried. But it drops every readout card the context pack had: there is no field for them, and "every surface blank" erases them. It turns P1's arrow into one "rising from" the speedboat. Each panel has its own style words ("warm illustrated workshop set"), with no single shared style string, against V5's "one stable prompt"; "comic" never reaches the prompt. No balloon keepout reaches the prompt. Most of the PANEL-IMAGE gap starts here.

## Lines causing the gap (one-sided: each forbids a bad trait with its bad example, or carries a sourced standard; none says "copy this look")

1. **Forbid a photographic / 3D-render finish where V5 binds comic style** (PANEL-IMAGE skill, look-before-seal check; SEG-DRAFT must put V5's single stable style string, including "comic", verbatim into every prompt of the unit). Source: V5 plus type step 2 "Generate one comic/collage panel". Bad example: these four CAL panels.
2. **Forbid an object changing identity across the panels of one segment** (tray, speedboat, houseboat). SEG-DRAFT describes each recurring object once and reuses that wording verbatim in every panel prompt. PANEL-IMAGE rejects a panel whose recurring object visibly differs, retries once, then seals BLOCKED routing upstream. Bad example: tray wood → wood → wood → white ceramic; speedboat in three different liveries.
3. **Forbid dropping story values the context pack carries** (SEG-DRAFT): readouts and values such as "[6, 2]", "[6, 2, 0]", "[6, 2, 3]" must survive as a lettering field (like axis_labels), with a planted check that each context-pack readout appears in the draft. The keepout band for balloons (desc_v7 `keepout`) must be in the prompt. Bad example: this draft, 3/3 readouts lost; P2/P4 top band filled.

Also: the skill's per-video line "Dark computer-space void" is COMPUTER SPACE grammar and is wrong for WORKSHOP units. Scope it by style category (D32 already flags it as narrowing). It did not visibly hurt here, because the prompt said "warm workshop".

## What this means for the C173 hold

- The release condition is not met for PDF-PANEL-IMAGE. Keep the hold. SEG-DRAFT should be held for the same reason: fixes 1–3 are mostly its lines.
- Next: Noema scores the same four panels plus her own CAL copies. Then one owner bump per type under NO STAR LOOPS (SEG-DRAFT first, then PANEL-IMAGE), and a CAL re-run on U4S1 or another approved WORKSHOP segment.
- SEG-IMAGE-U4S1-ravi-CAL had only `pages.json` at this head, so it was not scored.

## CORRECTION 2026-12-16 16:14 (Hadi, shared r-1187)
Fix lines 1 and 2 above are withdrawn. "Photo finish" is not the defect: Hadi prefers the generated side's aesthetics (depth, light, cohesion). Consistency comes from reused overlays, not from generation. Re-scored on three separate axes in STANDARD_THREE_AXES.md: generated panels fail COMPOSITION and ARRANGEMENT (vs left), pass AESTHETIC COHESION; approved panels pass COMPOSITION/ARRANGEMENT, fail COHESION. Fix line 3 (SEG-DRAFT must not drop readouts) stands.
