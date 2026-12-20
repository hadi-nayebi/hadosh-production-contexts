# Verdict U6-SCENE-SR2 — FAIL

- verdict_id: U6-SCENE-SR2
- subject: SCENE · unit: U6
- reviewer: independent non-maker re-verdict worker (session 14c8b7bb-4806-411a-a0e4-40be6b424eed); built, captured, gated or fixed none of these beats; spawned by main 05:19 under R-PASS-CITES-FAIL (muse/sz-jobs a7105854)
- reviewed_at: 2026-12-20 05:30 EST
- supersedes (as latest verdict): U6-SCENE-SR PASS 21:47 (UNCITED: waives — "structural note")
- staging: muse/sz-next c1dd85579c0 (fresh fetch 05:22 EST); Rulings applied: R-CONTINUITY / R-ARROWS-BLENDER / R-NO-DESTROY (Hadi 2026-12-20 04:24–04:28, plans/_hadi_feedback/HADI-U5-OBJECT-CONTINUITY-20261220-0424.md), R-SYSTEM (Hadi 01:51: whole-panel plates / baked frames do not count), R-BLENDER-FACTORY (Hadi 05:13). No waiver is applied.
- capture frames checked (sha256 recomputed; opened and looked at):
  - see per-beat verdicts listed below

## Verdict: FAIL

## Findings (current state)
- All 10 U6 beats FAIL (U6-B057-R2 … U6-B065-R2): the unit's main character (13-arrow cluster) is per-panel plates/flipbooks, doubled at every pose change (B057, B059.1, B060 proven on fresh frames), and swaps source at the U5→U6 seam.

## Required fixes (owner)
- U6 rebuild owner (to be assigned by main; U5 single-object owner's frozen cluster `~/workspace/scratch/u5-fix/obj/u05_cluster.py` is the source): render every U6 arrow shot from the same frozen U5/U6 Blender arrow family on one continuous camera (re-pose = camera/orbit or a scripted per-arrow move of the same object, never a dissolve between plates); tags as separate camera-facing sprites re-projected per frame; slot machine stays its own asset; recapture incl. defect windows at ≥8 fps; fresh non-maker review citing this verdict with fixed_findings.
