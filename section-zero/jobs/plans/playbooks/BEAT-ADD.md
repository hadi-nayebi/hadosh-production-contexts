# BEAT-ADD — add ONE beat to the live film (target ≤5 min, one worker)

Hadi 2026-12-11 10:31: "a beat is just an audio, a few assets and a few new fields in the JSON." ONE beat per job.

Inputs (from the beat's job doc, ≤100 words): beat id, line text (final_script.json), cut seconds (PLN-CUTPARITY.md map), the ChatGPT original assets to use (assets-intake/…), camera = the cut's camera at those seconds (cut's moves only; none added).

Steps
1. Base = current muse/sz-next files (pristine copy for `--base-from`; player.js unchanged). Fragment = the stretch file (e.g. b036-040.json); add only this beat's entries.
2. Voice: Ravi placeholder take `<BEAT>_ravi.wav` from muse/sz-voice-ravi-full (named for one-for-one clone swap), placed right after the previous beat's voice (gap 0.45–0.6 s). Register with sha256.
3. Picture: use the cut's assets for this beat (from assets-intake or cut-parity/ dirs). Copy into system/scenes/assets/cut-parity/<stretch>/, register sha256. Nodes/keys on scene-group time (film −2.1333; check the group's own local clock). Camera: the cut's at these seconds only.
4. Motion: no still >3 s (asset motion only), pulses on spoken object names (peak ~20 ms before stressed syllable, ≥0.5 s apart), fades ≥0.2 s, no boat-name words while that boat's image shows, labels ≥27 px (34 new), safe area 5%. Load `plans/knowledge/MOTION.md`: entries decelerate, exits accelerate, on-screen moves ease in-out; multi-key moves use `{"interp":"spline"}` (0 interior stops); duration scales ~√distance (0.15–1.0 s, camera 0.8–2.0 s); peak screen speed ≤6 px/frame; camera moves are the cut's only.
5. Root: extend duration/playUntil to this beat's end; run `tools/music_fill.py --write` then `--check` (score outro closes on downbeat; no temp fades).
6. Validator once (`pgrep -f validate` first): 0 errors.
7. Warm render 3 frames (start, middle, end of beat) via `RENDER_LANE=fast RENDER_FRAMES=3 tools/render_slot.sh … warm_png.py`; look at 412 wide, side by side with the cut frame at the same cut seconds. Below the cut = do not push; write the gap as the next job.
8. `stage_writer.py enqueue` to muse/sz-next; hand to REVIEW (separate worker, ≤3 min: frames + validator + diff) → PUSH-INTEGRATE onto live with card 🎬 "<BEAT> added".
9. Log TIMINGS row (real NY times). Lesson → edit this file in place.

Measured medians: (fill as runs complete)

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: 'beats reach LIVE every ~5 min' (live moves only after Ravi's check) → deleted
- 2026-12-12 SWEEP-0135-B: removed: base = live head → base = sz-next
- 2026-12-12 SWEEP-0135-B: removed: commit to per-beat branch → stage_writer enqueue
