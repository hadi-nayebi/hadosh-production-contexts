# SLOT-CAMERA-U06 (row 57495) — producer report

2026-12-14 21:06 EST, dispatcher worker attempt 3. No GitHub calls, never live.

## STATS
- Before (attempt 2): SLOT_YAW=-36 SLOT_MX=2.1 SLOT_MS=1.2 (env only, defaults still attempt 1), reviewer 7.5/10, side:front ~0.30, base y~986, right margin ~167 px.
- After (attempt 3, baked defaults slot_v2.py lines 507-511): SLOT_YAW=-42 SLOT_MX=2.10 SLOT_MY=0.65 SLOT_MZ=-0.40 SLOT_MS=1.15 SLOT_LENS=80 level.
- Probe 1920: machine x 1182..1748 y 106..957, right margin 172 px, arrows x max 852, gap 330 px, front vertical tilt 0.00/0.00 deg.
- Renders: draft 960x540 24spp elements/CAMERA/attempt3/frame_1_rest.png; final 1920x1080 64spp elements/CAMERA/frame_3_cam3.png + frame_3_cam3_390.png, via render_slot.sh.
- Independent reviewer reviewer-cam3-32c3351f: 8/10 (elements/CAMERA/CRITIQUE.md).

## CLAIMS
- Done-check met: tilt diff 0 deg <= 1.5; x_min 1182 >= arrows 852+20, machine in right third; reviewer score 8 >= 8. Row flipped done-unreviewed.
- Image: chrome cabinet right third, front turned toward colour arrow fan left, right side face clearly visible (side:front ~0.45), verticals parallel, slight top lid, red-knob lever on side, contact shadow under plinth; 390 px read instant.
- Parallel SLOT-STICKER-U06 (57575) edits in slot_v2.py preserved untouched; only placement lines 507-511 changed by this row.
- Optional polish only (reviewer): raise ~20 px more or extend floor grid under plinth; do not add yaw (right reel clipping). Probe f19 knob x_max 1904 during lever pull — integration/anim watch item, rest frame is the check.
