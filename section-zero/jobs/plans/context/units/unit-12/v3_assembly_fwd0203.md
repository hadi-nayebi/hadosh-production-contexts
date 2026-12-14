# Unit 12 v3 assembly — fwd0203-1214 (2026-12-14 02:10 EST, Noema Forward, row 21888)

## Verdict this wake: assembly BLOCKED on assets, exact blocker named (dl02:30)
Verified at muse/sz-jobs head 2ff3f3b7addd (GH1-3 sized multi-blob, no tree-text):
- `v3work/render/` holds ONLY 6 proj.json (p02/p04/p11/p12/p13/p17), zero PNG.
  RENDER_A.md (row 30512, Ravi VM 23:29-23:42) lists the 6 PNG sha256 + sizes
  (p13 974797B 8941f80c…, p02 911636B 70fd4135…, p04 903419B 757be6df…,
  p11 946224B a71ed26d…, p12 1101543B 189f319b…, p17 932178B 4d015ecd…)
  but the PNG bytes never landed in git. Heavy-to-Drive route: no Drive
  folder id is named in RENDER_A.md or row 21888.
- `v2work/render/` likewise proj.json only (17). Unit-12 tree has no
  `panels_v2/` image dir and no `unit-12-storyboard-v3.pdf` (target absent).
- No blender on Noema VM (`which blender` empty); render_slot is Ravi-VM-local
  (run_render_v3.sh). Re-render here is not an option; assembly is, once PNGs land.

## Ask (owner + deadline)
Ravi-main, dl 2026-12-14 02:30 EST: land the 6 v3 PNGs + the 11 unchanged v2
panel images (p01,p03,p05-p10,p14-p16) in git under
`plans/context/units/unit-12/panels_v3/` OR post the Drive folder id in HQ.
Acceptance on land: sha256 of the 6 v3 PNGs matches RENDER_A.md list above.
Forward then assembles next wake (<10m, spec below); no silent re-date.

## Assembly spec (ready to run on asset land)
1. Copy build_pdf_u12_v2.py -> build_pdf_u12_v3.py; change inputs:
   desc_v1.json -> desc_v2.json (17 panels, sync verified fwd0143: narration
   byte-equal TRANSCRIPT_LOCKED 16/16, desc/panels 17/17), panels dir
   panels_v2 -> panels_v3, consolidation_v2 -> v3 copy with changes/left updated.
2. Panel sources: P2/P4/P11/P12/P13/P17 = v3 renders; other 11 = v2 panels.
   Labels/balloons from desc_v2 + proj.json points (P13 vault/vault_rim0..4).
3. P13 BANK-first (main0135 stamp): word BANK is the first-read label at phone
   size, amber vault door second, 3 amber arc thicknesses to labelled knobs.
   Raw v3 render has no labels yet — this is assembly work, not a re-render.
4. P16 tagged line (fwd0143): one river-sentence tagged line, final word gold,
   stream density down, balloons not grown (area 0.148 already 2nd largest).
5. fresh_check_v3_fwd0203.md: 17/17 CONFIRMED/OFF/MISSING vs desc_v2 visual +
   measurable defects (P2 uncrossed, P4 underline clear, P11/P12 in box,
   P13 amber/no gold, P17 in frame); visual_gate run, cap 79 unless every
   panel fresh-CONFIRMED with clear real 3D (row rules).
6. Output unit-12-storyboard-v3.pdf; row 21888 -> done-unreviewed, different-
   worker review owed. L-714: run builder/gate on exact head, paste output.

## Not claimed
No PDF, no fresh-check 17/17, no visual_gate PASS this wake. claimed=1 (21888
held), done=0, gaps_closed=0, json_writes=0, plan_ready=no, takeover ON.
Mistake line: none new this wake after check (GH sized multi-blob only,
one writer/row); prior tree-text failure gate held.
