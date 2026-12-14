# ATOM-B036-GHOST-CHIPS-END-R row 13175
maturity: raw
## STATS
staging_head: 091ef26864215ccab7436ec7add018cb170ee91b (stage state.json, local)
b036_blob: e571d244d6d61a63f355c4b25a64007b9948a9a2 = stage rem system/scenes/section-zero/b036-040.json (work/6822-root)
root_blob: de81bf6b3e3fabc74d43170416a91f3f6dbae385 = stage rem system/scenes/section-zero-b001-035.final.json
chips: 12 prims[76-87] tracks.opacity = [[256.41585, 0]] each (all 12 identical)
prim28: b036-b035 opacity [[256.41585, 1], [256.93585, 0, "smooth"]] unchanged
b036_film: start 266.02915, voice 266.127492 (clip voice-b036 at 0.098342), end 271.76615; timing.src [264.05115, 269.78815]
old_literal: film 264.149492 was B036 voice in work/12530/root (B036 start 264.05115); current film shifted +1.978 s, so 264.149 now falls in B035.1
frame_clip: work/13175/b036-voice-current.mp4 sha256 1d3f17e97b12664334991250bc0e4b0e4e41bf9075de348051ec79ddf69d9b8c
voice_frame: work/13175/cur_2.png (640x360) sha256 6f5cbffb9a0a7f3377360d225460e8b80322bda87c18854ca1080a3832ec0e3f
sheet: work/13175/sheet-current.png sha256 f1523ff467186170df192a0bbf754cc8cfa6850291fe5b1fe729ce8ccde9db52
validators: validate_compartments 0 errors / 15 warnings (195 beats, duration 1202.63869); validate_scene --no-smooth 24 errors / 50 warnings, all 24 = missing alt-u01-2/alt-u01-3 assets, 0 naming B036/chip
deep_link: ?t=B036
enqueue: none (frame-check only, no re-stage); no GitHub; never live
## CLAIMS
Frame obtained at B036 voice start on the current staging picture: review.py --cold --time 266.027492 266.427492 --fps 10 --scale 0.5 --no-audio --no-overlay, 4 frames (voice-0.1, voice, voice+0.1, voice+0.2), rendered from scratch copy work/13175/root (hardlink copy of work/6822-root) with only variants stripped in the root scene and the single b048-bracket node removed from b046-050.json; b036-040.json blob in the scratch copy is still e571d244, no B036 bytes changed. Reason for the scratch copy: the unmodified current tree fails browser load with "unresolved cue 0" warm and cold (pre-existing variant/b048-bracket issue, same as plans/context/reports/ATOM-B042-1-V-R.md), while node scene_load.js on the unmodified tree is OK (duration 1202.63869, 30 pulses). A second render from work/41331/root at its B036 voice (264.797492) produced a byte-identical mp4 (same sha256 above).
Eyeballed sheet-current.png + cur_2.png full size: frame 1 (voice-0.1) shows the B035 name chips on the tray (coracle, kayak, canoe, longship, trireme, carrack, galleon, runabout, speedboat, houseboat, yacht, hovercraft); frame 2 (voice start 266.127492) shows no name chips at all — only the tray, Longer history / More recent designs / Size ink and the grid lines; frames 3-4 (voice+0.1/+0.2) likewise chip-free. Ghost chips are ended at B036 voice start, matching the landed dc3118cc opacity change (row 12530) still present in current staging.
