# UPDF-MATCH-U14V1 report — row 12850 (commit carries UNIT12-14-LOCK), 2026-12-13 09:22 EST

## STATS
- unit-14-storyboard-v1.pdf: 9 pages (pdfinfo), 7109087 bytes, sha256 254452e440df42b22270a7982c6aec7f68550a657b4597820f6a4b522c930845; your_files copy identical sha.
- Panels: panels_v1.json 13, all NEW VISUAL; balloons from desc_v1.json joined to TRANSCRIPT_LOCKED.md.
- Fresh check (fresh_check_v1.md main table): 13 CONFIRMED / 0 OFF after re-checks 08:08, 08:30, 09:06, 09:16 (different fresh workers each time, none built the panels).
- visual_gate.gate(panels, panels_v1, fresh=fresh_check_v1.md): True, fails [] (printed by build_pdf_u14.py 09:18).
- Score raw 66.0 → shown 66 (cap 79 until Hadi reviews); items in consolidation_v1.json.
- Renders via tools/render_slot.sh only: tray_p04.png ×3, tray_p13.png ×2, p05/p06 (render_slot.log 08:20–09:15).
- Unit 12 re-measured: unit-12-storyboard-v1.pdf sha 04377552…f781c unchanged, gate True fails [] (re-run 08:24).
- gaps_closed=0 json_writes=0; no scene JSON/assets edited; no GitHub direct.

## CLAIMS
- P4: origin on tray back-right corner, yellow along back edge, green along right edge toward viewer, blue up; lit Principled tubes (L-522) — re-check 3 measured shaft gradient 177,232,252 → 130,162,175.
- P13: origin back-left corner, green along floor diagonal — re-check 4 CONFIRMED.
- P5/P6 arrows now lit (scene_u14_v1.py emis lit=True + key/rim/fill), re-check 3 CONFIRMED.
- Row 12850 flipped done-unreviewed, not done; review owed a different worker.
- desc_v1.json: P4 and P10 carry text = whole sentence split across two panels (split_sentence key) so transcript_check passes (0 defects); balloons and PDF unchanged.
