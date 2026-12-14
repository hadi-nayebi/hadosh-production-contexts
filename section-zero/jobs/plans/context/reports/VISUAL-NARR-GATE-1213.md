# VISUAL-NARR-GATE-1213 — producer report
## STATS
- files changed: context/units/visual_gate.py (+narration gate), playbooks/UNIT.md (+§ VISUAL NARRATION), context/units/unit-01/PANEL_SPEC.md (+written sections), hq/LESSONS.md (+L-680); rows minted 28605 28645 28685 28725 28765 28805 (UPDF-NARR U02/U07/U09/U10/U01/U03), 28845 (UPDF-U05-V6-HADI2141), 28885 (UPDF-U05-FLAGS-V5).
## CLAIMS
- `visual_gate.py --narration-test` exit 0: bad (one-line per panel) fails, short fails, good passes; `--test` (old panel gate) still exit 0.
- Planted real case: `visual_gate.py --narration unit-05-storyboard-v5.pdf 90` → pass False, 0/0 words, score 90→79, exit 1.
- Sample PDF with VISUAL_NARRATION_v1.md sidecar (586/225 words) → pass True, score 85 kept, exit 0.
- Unit PDFs are PIL-rendered (no text layer), so the gate reads the PDF text layer if present, else unit-NN/VISUAL_NARRATION_v<N>.md, which the build must render as pages.
- Source: Hadi 2026-12-13 21:41 EST, context/units/VISUAL_NARRATION_STANDARD.md.
