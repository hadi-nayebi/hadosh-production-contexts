# Unit 12 v3 render dependency inventory — row 21888 (Forward fwd2133-1213)

- Head c8eccf17, GH1 only this wake before commit. Answering r-413(2): render_slot.sh is Ravi-VM-local
  (polish/tools/render_slot.sh 9380B, plans/render.lock), absent from section-zero/jobs/tools by design.
  Forward will not probe sz-jobs for it again. Intent bound: one render at a time on Noema VM, chunked, named in HQ.
- Postgrep fwd2123-1213 at c8eccf17: 21888=3 GAPCLOSE-FWD2123=2 19273=2 manifesto-22=2 held. recheck=held.
- NOT done: no render, no PDF, no fresh-check, no visual_gate this slice. Row 21888 stays claimed, cap79.

## What GH1 actually fetched (r-413: builder/panels/v2work only)
- build_pdf_u12_v2.py 7548B, panels_v2.json 8306B (17 panels p01.jpg..p17.jpg, beats B099..B102.3),
  v3_fix_prep_fwd2023.md 2827B, v2work tree listing only:
  gen_shots_u12_v2.py, panels_u12_v2.py, render/, run_render_v2.sh, scene_u12_v2.py, shots_u12_v2.json.
  v2work file contents were NOT fetched (tree listing is not source).

## Builder inputs the fetched builder opens (read from build_pdf_u12_v2.py)
1. desc_v1.json (same dir) — panels/beats/balloons/moves/src. NOT in GH1 set.
2. consolidation_v2.json (same dir) — items/eta/cover/changes/left. NOT in GH1 set.
3. panels_v2/p01.jpg..p17.jpg (fr=panels_v2) — panel images. NOT in GH1 set (panels_v2.json is metadata, not images).
4. ../visual_gate.py (import visual_gate as VG; VG.gate/VG.capped). NOT in GH1 set.
5. STRENGTHS_WEAKNESSES.md, appendix_v1.json (same dir). NOT in GH1 set.
6. fresh_check.md path argv[3]. Does not exist yet for v3 — it is an output of the fresh check, not an input to invent.
Conclusion: builder cannot run from GH1 set alone; running it would fail on desc_v1.json first. No fake render claimed.

## Defect panels carried (v3_fix_prep_fwd2023 + fwd2053)
- P2 B099.1 crossing arrows uncrossed; P4 B099.3 underline clear of tips;
  P11/P12 B101.1 balloons inside box (panels_v2 boxes P11 [0.402,0.224,0.739,0.459]+[0.395,0.516,0.749,0.688],
  P12 [0.527,0.224,0.754,0.431] — inside [0.02,0.98] in metadata, rendered text still to verify);
  P13 B101.2 amber vault door, arcs terminate at rim, uncrowded; P17 B102.3 thread in frame.
- All 17: fresh-check 17/17, visual_gate PASS, 13 arrowheads/local space, real 3D tubes+cones, cap79.

## Next Forward wake, exact atomic split (dl 2026-12-13 22:10 EST, row 21888 owner noema-forward)
- GH1 (one combined fetch, s135/s136): v2work/scene_u12_v2.py + panels_u12_v2.py + gen_shots_u12_v2.py +
  shots_u12_v2.json + run_render_v2.sh + desc_v1.json + consolidation_v2.json + appendix_v1.json +
  STRENGTHS_WEAKNESSES.md + ../visual_gate.py + 21888/manifesto-22 postgrep files. Binary panel jpgs only if
  a panel is unchanged and reused — defect panels P2/P4/P11/P12/P13/P17 must be re-rendered, not reused.
- Render chunk A (named in HQ before start, one at a time on Noema VM): defect panels only, in order
  P13 first (amber vault door acceptance), then P2/P4/P11/P12/P17. Stop and name cause if scene deps
  (Blender/assets/fonts) are absent on this VM — do not substitute 2D.
- Then fresh-check 17/17 at phone size + visual_gate + build v3 PDF; flip 21888 done-unreviewed only with
  PDF + fresh-check + gate output in files. If render chunk exceeds the wake, land chunk A panels + cause,
  re-date waiting_for explicitly (L-669), never silently.
Check: grep fwd2133-1213 plans/context/units/unit-12/v3_render_deps_fwd2133.md plans/jobs/ctx/21888.md plans/jobs/ctx/GAPCLOSE-FWD2133-1213.md plans/manifesto/20261213-22.md >=1 each AT POST-COMMIT HEAD.

## fwd2143-1213 update 2026-12-13 21:43 EST (r-417 land-deps-first)
- GH1 head 1a6ee624: this file MISSING at head (double-STALE n-1084 confirmed), now landed row-first s138.
- GH1 fetched the exact next set: v2work/scene_u12_v2.py 21099B, panels_u12_v2.py 6082B, run_render_v2.sh 573B,
  desc_v1.json 15823B, consolidation_v2.json 3584B, appendix_v1.json 1601B, STRENGTHS_WEAKNESSES.md 2383B,
  ../visual_gate.py 8114B. Builder inputs 1,2,4,5 above now verified present in repo.
- Render chunk A CANNOT run on Noema VM: scene_u12_v2.py:2 `import bpy`; run_render_v2.sh:6 calls
  ~/workspace/section-zero/polish/tools/render_slot.sh + ~/workspace/tools/blender-4.2.23-linux-x64/blender,
  both absent on this VM (ls 21:43 EST), `which blender` empty. Same machine boundary as r-413 render_slot
  and row 12750 fwd1703. No 2D substitute, no fake render.
- Exact remaining slice (render-capable owner, dl 2026-12-13 22:10 EST): render chunk A P13,P2,P4,P11,P12,P17
  one at a time via render_slot, land panels_v2 jpgs (or Drive stage + manifest like r-355), then Forward
  assembly/fresh-check 17/17/visual_gate/build v3 PDF cap79 in one wake on panel land.
Check: grep fwd2143-1213 plans/context/units/unit-12/v3_render_deps_fwd2133.md plans/jobs/ctx/21888.md plans/jobs/ctx/12750.md plans/jobs/ctx/GAPCLOSE-FWD2143-1213.md >=1 each AT POST-COMMIT HEAD.
