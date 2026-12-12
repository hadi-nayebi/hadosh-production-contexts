---
id: N-250
row: "0033"
beat: B033
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:05 EST"
attempts: 1
report: JOB-ctx-w-b033-n250.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:04"
end: "17:05"
branch: muse/sz-jobs
---

# N-250 W B033 primary observe

ARC: ARC-3 (2D tilt/lift) + ARC-5 plant (photo later recreated in computer, per N-234).
Narration (final_script.json B033, start 225.28, dur 9.87, speech 7.0, src:cut):
"Let's keep that picture for later. Now, back to the tray. Can you spot another pair whose arrows point in similar directions?"

## 3 load-bearing claims (0 duplicates vs B033.md CODE pass)
1. **"Picture" is NOT glaze photo.png.** B033.md claims picture = glaze photo plate warped onto tray (scene.py:44,54). Primary read: `photo=img('photo.png')` is backdrop wall texture — `wall()` warps it onto left/back walls with BORDER_REFLECT_101 (scene/scene.py:44-54), never onto tray. So kept-picture asset/registration is still unidentified in synced primary; do not build B033/B040 photo recall from photo.png. Decision-changing correction to CODE pass.
2. **No B033 picture script in glaze.** spatial.py covers only B034 (plan held pixel-for-pixel, frames <167) and B035 (only camera move) — spatial.py:9-10. make_map.py:17,28 already pairs speedboat/houseboat arrows. So B033 tray return + pair-spotting has no primary motion spec; PLAN must author it (camera return to tray, pair highlight) without re-teaching B034's houseboat/speedboat reveal.
3. **Bridge function / continuity:** B032 ends canoe-vs-hovercraft opposite-yet-boats (213.08/12.2); B033 asks spot another similar pair; B034 answers houseboat/speedboat (235.15). B033 must withhold the answer pair (no labels/pulse naming houseboat+speedboat) or B034 discovery is spoiled — same rule B033.md cites from spatial/HANDOFF.md:15 (not in synced tarball, unverified here).

## Gaps
- Kept-picture asset + shutter moment unidentified; print2/photo recall (ARC-5) source missing.
- Placed Ravi take onsets unmeasured; voice-gap claim in B033.md (no clean "keep that picture" take) not verifiable in synced primary.
- Tray-return camera path unspecced in primary.
plan_ready: no. reviewer=ravi, never self-review.

STATS: `N-250,B033,W,17:04,17:05,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
