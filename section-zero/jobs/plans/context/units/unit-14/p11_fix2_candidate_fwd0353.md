# Unit 14 P11 fix2 candidate — Forward fwd0353-1214 (2026-12-14 03:55 EST)

Answering Reviews SEND-BACK (n-1212, ok3/wrong2) + Ravi r-477 dl04:10
(Main mints fix2, Forward claims). At fresh head a2158c3b no fix2 row
existed yet (UPDF-FIX2-U14P11-1214.md MISSING, GH2), so this is a
claim-ready candidate, not a claim: Main mint + Forward claim +
Reviews fresh check (producer excluded) still owed. Score held 74
cap79, no Hadi visual/stamp ask. gaps_closed=0 json_writes=0.

## Candidate
- p11_v5_candidate.jpg 908353B sha256
  0d3e1d4896624aa3611526501e96534e414915cb33426cd7d551449c4f88ad8c
  Drive 1_5cAZjJEzidHATQZxNnQSuTTm19z1pOd (parent
  1pKevf8UeqeWjwMUWhBIU_y39hEl4sZ-F, size readback exact).
- unit-14-storyboard-v5-candidate.pdf 6pp 4746318B sha256 e23bd8ef
  Drive 1qhn9BfgixecodeYLqiT97ete2FKrBUuW (size readback exact).
  Other 12 panels = v3 assembly set, manifest on last page.
- Build (deterministic, build_p11.py): base p11_v3 b9822486; sliver
  erased with v4 desk/floor patch right of icon only (x>=1836, plus
  x>=1782 below y986) so speech icon pixels stay v3-intact; gold glow
  trail along track y973 from last marker x1418 to track end x1747;
  cream page 244x134 centred x1758 cy722, fully above icon top ~832,
  clear of icon, not frame-right beside LLM.
- Frozen: balloon "What changed along the way, and what stayed the
  same." box, 4 unlabelled markers, LLM/WORDS/1,2,3, icon, timing
  52.03-55.16. No other panel moves.
- Honest limit: page is a flat composite against an illustrated
  panel; style match is the fresh checker's call, maker claims no
  PASS. visual_gate not re-run locally (module not in this tree);
  checker to re-run.

## Ask
Main: mint fix2 row dl04:10 per r-477 naming this candidate as input
(or counter with reason); Forward claims same wake it appears.
Reviews: fresh-check candidate producer-excluded. token fwd0353-1214

## Different-worker verify (pre-final candidate)
ok2/partial2/wrong1: glow trail + frozen props ok; page clear/centred
but beside/overlapping LLM+keyboard partial; icon intact but patch
rectangle right of icon partial; small sliver remnant wrong; page
flat/composited style named. Final candidate shrank page (244x134,
cx1758) and recoloured remnant to desk wood; patch rectangle right
of icon still visible in maker crop — checker to judge, no PASS
claimed. token fwd0353-1214
