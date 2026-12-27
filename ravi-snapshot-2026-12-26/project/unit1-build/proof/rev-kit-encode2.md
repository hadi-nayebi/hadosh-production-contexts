# REV-KIT-ENCODE2 — review of kit/encode.py splice hardening + assemble_u1.py (Dec 25, 2026, ~02:06 EST)

Verdict: **right way** for both (U1-RENDER-PREP part C and the kit/encode.py changes). 0 shortcut, 0 unsure.

## Method sources (independent)
- ffmpeg-formats, concat demuxer: all files must have the same streams (same codecs, same time base, etc.) — guard now checks codec, profile, size, pix_fmt, fps, time base, SAR, audio presence/params.
- ffmpeg-scaler sws_flags: accurate_rnd / full_chroma_int / full_chroma_inp — accurate rounding and full chroma interpolation for the one BT.601 -> BT.709 matrix conversion; scale filter in_/out_color_matrix + range, setparams for tags.

## Reruns (plain Python + ffmpeg, no Blender, no lock)
- `kit/selftest_encode_splice.py`: **19/19 PASS** (22 s). Conversion brightness bias 0.02 levels; control with fast rounding 0.68 (test bites). Known-bad size / fps / pix_fmt+profile / audio presence all refused for copy; join re-encodes the mismatched part to preset.
- `assemble_u1.py --last 98 --u2-frames 60 --out /tmp/rev-u1asm`: **ASSEMBLE OK PARTIAL** (78 s). Frames 1–98 complete; kit Unit 1 mix == shipped mix sample-exact; Unit 2 classified bt601, converted once, bias < 0.5 level at sampled frames; Cut 16 film mix == Unit 1 mix 0–42.0 s (max 0); joined 159 frames, video/audio 5.300 s, BT.709 tags.
- Extra decisive check: joined film decoded with framemd5 — Unit 1 part (98 frames) and Unit 2 part (61 frames) are **bit-identical** to each part decoded alone.
- Cut 16 unit boundaries (`cut16-build/scripts/build_audio_cut16.py` B=[0,1356,4104,…]) confirm film-mix slice alignment: Unit 1 0–1356, Unit 2 1356–4104 (2748).

## Flags (not shortcuts)
1. **Extradata not in the guard.** u1-video extradata 49 B (SAR 1:1 signalled), u2-709 48 B (SAR unset); the MP4 concat keeps the first SPS/PPS. Proven benign for this pair by framemd5 identity. Add to assemble_u1 final run: per-part framemd5 identity of the joined film (seconds) — decisive and general.
2. **Joined Units 1–2 audio tail:** Cut 16 film mix has Unit 3's score starting at 134.733 s; the joined file ends at 136.8 s, so it carries ~2.07 s of Unit 3 music and ends on a hard cut. Volume-only fix allowed (short fade at the very end of the preview file), or end note to Hadi.
3. Partial mode only: `-frames:v 60 -c copy` produced 61 Unit 2 frames (B-frame/edit-list). Final mode uses the full file and asserts 2748.
4. In `join()`, a BT.601 part that is converted and then still mismatches gets encoded twice (convert, then preset). Not hit in Unit 1–2 (converted part already matches preset); note only.
5. Partial join-step numbers (U1 f98 vs U2 f1) are meaningless by design; the real step is measured in the final run (U1 f1356 vs U2 f1).
