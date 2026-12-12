---
id: JOB-tilt-canoe
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: yes
  sourced_items: ?
  minutes: ?
start: "10:06"
end: "?"
branch: ?
---

# JOB-tilt-canoe — 2026-12-11 ~10:06 EST, 5-min cap
Context: JOB-music-motion-b001-035.md §3–4, JOB-CONTEXT-ChatGPT-established.md (B021 sticker→3D, no ghost; B026–030 ceramic objects). Local integrated only; GitHub read-only probe; no HQ/live writes.

## OBSERVE
- B021 tilt: b021-025 `tilt-set` 8 children type=views interpolate=blend, 69 views each (8..76), tracks.pose={use:tilt-pose}. Root tilt-pose 28 linear keys 125.867(0.4)→127.6(68.0). Fractional pose ⇒ player cross-fades neighbouring stills = ghost/double-exposure by construction. Tag-galleon already rides (music-motion §3).
- Canoe: b026-030 node canoe asset=canoe-hull box[0,0,132,53]; root src assets/opening/muse-derived/b026-030/canoe-hull.webp sha256 301433a7…

## EXECUTE (attempt, local)
1. TILT SNAP: `integrated/tilt-canoe/section-zero-b001-035.tilt-snap.json` — root copy, tilt-pose densified to 53 keys @30fps, values snapped to integers, interpolation "hold". Integer pose ⇒ blend weight 0 at every frame key ⇒ no cross-fade ghost in JSON terms. Max pose error vs original linear = 0.5 view; step 0–3 views/frame (early tilt fastest). JSON parses OK. NOT applied to integrated root: step/judder + luma must be A/B'd in player frames 125.9–127.6 vs current blend before adoption; if judder visible, real fix remains shared camera warp/denser stills (Ravi).
2. CANOE DIMS PROBED (GitHub live branch, get_file_contents): canoe-hull.webp native **132×53**, 10668 B, sha256 matches root 301433a7… ⇒ exactly 1× display box, no retina headroom. Neighbour kayak.png native 378×87 = its box 378×87, also 1×. Tilt-end ceramic cer-camera-canoe-76.webp native 132×87 (same width). Prior 561×221 `twod/assets/two-numbers/canoe-ceramic.png` (MATERIAL_PROGRESSION.md) is NOT in repo (search_code total 0), different pose/registration unproven ⇒ **no swap made**; swapping it into box 132×53 would be a fake exact fix.

## VERIFY
- Tilt: JSON-OK, integer-pose/hold verified by construction; player ghost/judder/luma NOT verified — no PASS.
- Canoe: native dims exact-evidence above; low-res claim confirmed as 1× (not <1×), same as kayak neighbour. Swap needs hi-res same-pose source from Ravi/ChatGPT package or re-render; then same box, update sha256.
## CONDENSE
Ghost is blend-fraction, snap removes it at judder risk — player A/B decides. Canoe 132×53 native confirmed; no exact hi-res asset in repo to swap.
