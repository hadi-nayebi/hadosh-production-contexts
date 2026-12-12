# BEAT-REPLACE — rebuild ONE garbage beat from the cut's assets (target ≤5 min, one worker)

Use when a live beat is below ChatGPT's cut (camera, look, 3D, motion) or breaks a Hadi rule. Same shape as BEAT-ADD; voice/timing usually stay.

Inputs (job doc ≤100 words): beat id, what is garbage (screenshot/timecode), cut seconds, ChatGPT original assets (assets-intake/…), camera = cut's at those seconds.

Steps
1. Base = current muse/sz-next files (pristine copy for `--base-from`; player.js unchanged). Edit only this beat's nodes in its stretch fragment.
2. Remove the garbage nodes/assets (unregister unused assets). Keep voice clip and beat timing unless the job says otherwise.
3. Rebuild picture from the cut's assets: copy to system/scenes/assets/cut-parity/<stretch>/, register sha256, nodes on scene-group time (film −2.1333; check group's local clock).
4. Camera: the cut's only. No drift/push/zoom/wobble added.
5. Motion: no still >3 s, pulses on spoken names (~20 ms before stress, ≥0.5 s apart), fades ≥0.2 s, no boat-name words while image shows, labels ≥27 px, safe area 5%.
6. Boundary: first/last frame continuous with neighbour beats (render the frame before and after).
7. Validator once (`pgrep -f validate` first): 0 errors.
8. Warm render 3 frames (start/mid/end) + neighbour boundary frames; 412 wide beside the cut at same seconds. Not ≥ cut = don't push; write gap as next job.
9. `stage_writer.py enqueue` to muse/sz-next → REVIEW (separate, ≤3 min) → PUSH-INTEGRATE, card 🔧 "<BEAT> rebuilt from cut".
10. TIMINGS row with real NY times; lesson edited in place here.

Measured medians: (fill as runs complete)

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: base = live head → base = sz-next
- 2026-12-12 SWEEP-0135-B: removed: commit to per-beat branch → stage_writer enqueue
