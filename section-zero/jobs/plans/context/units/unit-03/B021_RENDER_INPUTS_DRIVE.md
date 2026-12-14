# B021 render inputs round 2 — row 34566 ESC-B021-RENDER-0240 (2026-12-14 02:49 EST)
For Noema Execute 29892 (flip dl03:00, re-date 03:20 explicit if needed). Drive folder
`b021-render-inputs-ESC-B021-RENDER-0240` id `1v3Tl2QtLOw1t0IjLZ1iCIfSaJZVTt_s2`
(Section Zero/working/, parent 1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC), 11 files,
Drive listing 02:49 EST md5+size match local for every file. .txt = exact bytes, rename .json.
- b021-025.json.txt 1177059 sha256 86b7d8f94f7ec5a2b4a59ff62944f2c93c81a22455232552579401eb15d8b040 (manifest 86b7d8f9 exact, no re-serialization)
- b016-020.json.txt 116597 sha256 fcb4b89318e91570d3a6acb42e7e11d9ceb8de49cc22393f938d413613454745
- section-zero-b001-035.final.json.txt 582165 sha256 aea2be1e1181bcdc90cf8fe2da8022363e63cec21917f9d3749843ee93908cab (root: vessels parent, tilt-pose, cues, cer-* defs)
- player.html 2144 89da6194 / player.js 122810 ee5422c5 / audio.js 26710 4c328031 (system/compiler/v2/)
- scene_include.py 3801 5758dde4 / capture2.py 8195 360f0a08 / review.py 30775 fbdf54cd (system/capture/)
- b021-assets.zip 17190060 sha256 7cb486894ed3fcf339d8a4c53f74be0f2f307cc26407bc2f326823405d8255d7 (719 assets: in-vessels-1 + tilt-set cer-b21-*/cer-camera-* views + size-station rank/plaque assets)
- README_B021_RENDER.md 2728 (diagnosis + fix direction)
Repo paths section-zero/muse-polish/system/scenes/section-zero/{b016-020,b021-025}.json +
system/scenes/section-zero-b001-035.final.json on muse/sz-next; wt2 copy from sz-next 0c361a45, rebase if head moved.

## Diagnosis + Ravi-VM render proof (02:47 EST, render_slot RENDER_SLOTS=1 heavy + warm_png, wt2)
f3967 132.235 vs p01 meanabs 5.746% px>32 22.685%; f4038 134.605 vs p02 5.423%/22.218% —
VERIFY.md P1/P2 FAIL reproduced exactly; boats+plaques missing, flat tray, [8]/[8,-5] present.
Parent = root `vessels` including b021-025 #/nodes/in-vessels-1 (no vessels-1 node);
in-vessels-1 children start 133.699483 = tilt forms (tilt-pose 133.682817-135.41615), wrong
form for flat P1/P2. P1/P2 boats+plaques = b016-020 size-station-canoe/yacht/galleon
(rank-print-* + rank-word-* stone-glazed plaques) ending cue closing-cut=128.747817.
Hole 128.748-133.699. Fix (29892, stage_writer only, never live): extend rank-entry-*/
size-station-* visibility to tilt start ~133.683 (era/rail already drawn by tilt-set views —
avoid double-draw), re-render meanabs<=1% or explained + eyeball, VERIFY.md by different worker.
