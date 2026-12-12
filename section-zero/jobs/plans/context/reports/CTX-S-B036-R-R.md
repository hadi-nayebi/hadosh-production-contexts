# CTX-S-B036-R-R — B036 style redo (start 00:28, end 00:31 EST)
Added 1 NEW measured STYLE fact (style.window_blur_measured) and closed the open gap CTX-DOC-B036-040 (does the cut blur the window over 242–245 s?).
Measurement: cut window crop x400–1080 y20–300, Laplacian variance 6.51 (242.0) → 15.00 (243.75), plateau 13.6–15.2 to 245.0. No progressive blur in the cut; sharpness rises as camera motion blur ends, then fixed (code σ5.8).
Pre-job grep for lapvar/Laplacian/6.51/15.00 in B036.md: 0 hits. No STORY/VISUAL/STATE/EVENTS row restated.
STATS new_items=1 sourced_items=1 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Window Laplacian var 6.51 at cut 242.0 — src: review-cut-2e35928.mp4 frame 242.0, work/5651/winblur.py
2. 8.10 at 243.0, 13.28 at 243.5 — src: frames 243.0/243.5
3. Peak 15.00 at 243.75, then 14.17/15.20/13.64 at 244.0/244.5/245.0 (plateau) — src: those frames
4. Code window blur is fixed: `canvas=cv2.GaussianBlur(canvas,(0,0),5.8)` — src: assets-intake/glaze/scene/scene.py:87
5. Hadi walkthrough step 1 "window gets blurrier" therefore conflicts with the cut → PLAN builds a progressive ramp (Hadi wins) — src: hadi-chat 2026-12-11 13:52; B036.md STATE window row
