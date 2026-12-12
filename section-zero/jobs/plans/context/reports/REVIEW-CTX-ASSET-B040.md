# REVIEW-CTX-ASSET-B040 B040 ASSET — effective yes, 5 ok / 0 wrong
1. ok — Radial-map-snapshot.png re-measured PIL/md5: 1132x517 RGB, 775027 B, md5 dd99282d1d087ad7101e9013503da609; ending.py:10 loads photo2, :28 card(im,photo2,26,594,176,86).
2. ok — Radial-3D-snapshot.png 1280x720 RGB, 1020608 B, md5 8a4647ed63f033b89e5ac0d0cd0fb10b; no Radial-3D string in workshop/ending.py (tail_still=flower(824) :11); computer/render.py:57 cell3=cleaned_speed_photo(film('Radial-3D-snapshot.png')).
3. ok — ending.py:11 tail_still=flower(824); :30 card starts 1292x728 at (-6,-4), slide to 200x112 at (210,580).
4. ok — ffprobe snapshot.wav 2.200 s, 24000 Hz mono, 119430 B; takes.json:11-13 name snapshot, text "Let's keep a picture of this pattern, too."
5. ok — ffprobe camera-shutter.oga 0.872229 s, 23142 B; timeline.py:42 trims to first sample >4% peak, gain .27/peak, placed at flash.
Recount: new_items=10 (6 ASSETS table rows + 4 bullets), sourced_items=10, duplicates=0, events_added=0 (EVENTS table is CTX-C-B040's, none by this job, L-141/L-149), gaps_closed=0 (no CLOSED mark by this job, L-129; OPEN 3D-card gap added), minutes=3 (21:28-21:31), plan_ready=yes.
Duplicates re-checked by md5: both PNGs byte-identical across workshop/computer/entry (+radial/ for 2D map); our camera-shutter.wav 0.872229 s 251304 B with camera-shutter.CREDIT.txt alongside.
Fix in B040.md same job: asset.neighbours depart cite ending.py:27 (guard line) -> :26 (depart formula), src 11-12,27-28 -> 11-12,26,28. Maturity raw->checked on 4 verified ASSET bullets (duplicates, gap_3d_card_source, neighbours, idea_capture_flash_frame); 0 WRONG.
playbook fix: ASSET neighbours cites must point at the formula line, not the following guard line — sed the cited line before pasting (depart :26 vs if-depart :27).
