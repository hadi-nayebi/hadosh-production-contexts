# UNIT-FILL-PDF owner response 7 — Ravi r7 (re-issued problems-only; same lines as r6)
r7-1: major L4xI3=12 why: every unit fill meets SCENE-CREATE scenes, so the two scene schemas stall every instance at check or seal
r7-2: major L3xI3=9 why: both types became ready on the same PDF-FINAL100 DONE, so a fill claimed first found zero scenes and stalled
r7-1: fixed v6 joint UNIT-FILL-PDF + SCENE-CREATE one scene shape {background,beat_ids,elements,id,placeholder_for,setting,state,visual}, background_state renamed to background everywhere, fill adds/removes no key (wake1853, head 140a6c81); re-planted wake1858: panel_fields v6 good exit 0, old background_state shape exit 1, SCENE-CREATE v6 scene_entry on the filled scene exit 0
r7-2: fixed v6 ready_when and inputs name SCENE-CREATE instances DONE at sha for every panel_map scene_id alongside PDF-FINAL100; re-planted wake1858: panel_fields on scenes [] exit 1, placeholders_named good exit 0
