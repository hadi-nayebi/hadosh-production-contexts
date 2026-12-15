# UPDF-U07-CONSOL-V7-2243 · row 64927 · CTXREV-2243-1214 · 2026-12-14 EST

## STATS
- Score v6 -> v7: 78.6 -> raw 79.3, capped 79 unstamped (cap79 true, no 80 stamp claimed, Hadi look owed)
- Arithmetic (python sum(weight*done), weights sum 100): frames 15x0.6=9.0 · words 10x1.0=10.0 · fresh_check 14x0.95=13.3 · description 15x0.9=13.5 · clock 10x0.6=6.0 · comic 15x0.9=13.5 · collage 10x0.9=9.0 · noema 5x0.0=0.0 · transcript 5x1.0=5.0 · approval 1x0.0=0.0 · raw=79.3 · total=score=min(79.3,79)=79
- Only done change v6->v7: fresh_check 0.9 -> 0.95. All other items held (frames Blender-not-player, clock no locked take, noema absent, approval 0).
- Checker outputs verbatim:
  - `python3 plans/context/consolidation_check.py plans/context/units/unit-07` exit 1:
    ```
    STALE: keepout: desc_v7.json 20/20 panels missing keepout (balloon placement unmeasured)
    consolidation_check: 1 defect(s), version v7
    ```
    Keepout defect is row 64974's job; desc_v7 not touched here.
  - `python3 plans/context/transcript_check.py plans/context/units/unit-07` exit 0:
    ```
    transcript_check unit-07: 26 sentences, 20 panels desc_v7.json, 0 defects (TRANSCRIPT_LOCKED.md)
    ```

## CLAIMS
- Created plans/context/units/unit-07/consolidation_v7.json (version v7, items/weights from consolidation_v6.json, changes + left + gate naming Hadi look owed).
- Evidence files: unit-07-storyboard-v7.pdf sha256 006c40bf7a39423c37f3e5f699c9b022704b62667ba4144c6c7735e7a5ccf580 (17pp) · desc_v7.json sha256 93ab79d7e7851d01c9ca4db1ba8f0d6b4c57c44aa38c261b54ece43c325f1ef2 (20 panels) · fresh_check_v7.md sha256 1a57fec84b48d7436bdafd6e12a0c15397f0044d6ecb1bfff6bdd84bacf0d9cf (20 CONFIRMED/0 OFF, producer-excluded, row62162) · VISUAL_NARRATION_v4.md sha256 b082a0f24a0aa82f9194e9de575c42b1bd79b9a68694947f0d2965682a84184f (exists) · REF.md line 1 cells ok76/mismatch2 of 78.
- No Noema cross-check file exists in unit-07 dir (checked); noema held 0.0.
- fresh_check held below 1.0: flat house props read as markers not 3D (P7 ~7.5/10 cheapness note in fresh_check_v7.md) + desc_v7 keepout missing.
- Not touched: desc_v7, REF, scene JSON/assets/live, LESSONS, CTX_RUN. Not committed (parent commits once).
