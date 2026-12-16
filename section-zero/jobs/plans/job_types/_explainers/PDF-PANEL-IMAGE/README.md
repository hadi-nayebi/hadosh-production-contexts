# Explainer draft — PDF-PANEL-IMAGE (graduated 5/5, v8)

For Hadi, after Noema's one round of second opinion (opinion, not a reject
gate). Draft landed in the tree 2026-12-16 12:00 manifesto (built ~05:00,
held in goal hidden_files/explainers/ until now — n-2163: opinion cannot
precede the draft; this landing unblocks it). Infographic:
PDF-PANEL-IMAGE-graduation.png beside this file (1800x3314). Audio script:
script.md beside this file (712 words, under the 5-minute cap); recorded
audio grad-PDF-PANEL-IMAGE.mp3 in goal hidden_files/explainers/.
NOT yet shown to Hadi: Noema opinion owed on this draft.

One line: generates one panel image from the draft's stable prompt.
Layers: Transcript → SEGMENT → SEG-CONTEXT → SEG-DRAFT → PDF-PANEL-IMAGE →
Unit PDF. Story: gives each drafted panel its picture, traceable to the
exact prompt that made it.

## Two perspectives, slot paired with fill
| Abstraction (type v8) | Objective (round-5 instance, Unit 9 S1 P1) |
|---|---|
| waits for DONE draft; brief + prompt file for panel_id; V8/V9/V10 standards | Unit 9 S1 P1 prompt, sha 58095fcb |
| generate one comic/collage panel from stable prompt verbatim | 1920x1080 image, both sides |
| hands over image + provenance: prompt, model, seed, cite, both shas | prompt_sha + image_sha bound |
| standards transcript · visual; min size/variance from standards | fills mint-read, never free |
| checks: 3 proofs — dims/content, provenance shas, submit record | both sides DONE, cross-reviewed |
| bucket 5 min, kill 10, estimate 4 | measured 0.3–6.0 min per run |

## How both runs satisfied it
5 rounds, 4 units, 10 runs, 22.2 worker minutes, 4.3 h first run to star 5.
No version change in 5 rounds: v8 passed every round first try; the fixes
landed upstream in SEG-DRAFT prompts (v9–v14), not here. R1 U6S1P1
0.3/6.0 min (hand-off), R2 U7S1P1 1.6/2.1, R3 U7S1P2 1.4/2.7, R4 U8S1P1
1.5/1.6, R5 U9S1P1 2.0/3.0 (lane path R2–R5).
Learned: prompt defects are upstream (route to DRAFT, never re-prompt);
dims/content checks pass off-brief images, so eyes on pixels are part of
the seal; open: brief counts unchecked (R5 both sides ~18 arrows vs
thirteen, 5x2=10); parked: binary + seal split across landings blocks
review (6). Thin skill seeded at graduation, picker-injected: count named
subjects before sealing; retry once if visibly off.
Stale-line note for opinion round: script handoff says SEG-IMAGE at 3/5;
it has since graduated 5/5 and PDF-ASSEMBLE is at 3/5 — refresh before
Hadi sees it.
