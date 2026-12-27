# W5 · Unit 3 · Ravi v2 · photo moment on "keep"

## Picture
- P (blades fully closed = cream flash peak, = plane.py `peak`, = exposure.py peak) = orig frame 2976. "keep" = 2990 (u3.json, B033). **Δ = +14 frames.**
- Shifted all keys: B033 (viewfinder corners + "01" counter, via parent) 2956/2971/2976/2977 → 2970/2985/2990/2991; Flash 2970/2971/2982/2983 → 2984/2985/2996/2997; Shutter blade + .001 2972/2976/2981 → 2986/2990/2995; B033 | Photograph ON 2982/2994 → 2996/3008; OFF 3055/3067 unchanged (hold 3008–3055 = 47 f).
- Nothing else animates in 2944–3000 (0 channels), so the packed photo (capture = P−4, sha b4ac83bd…) is still the correct last clear pre-shutter frame at the new capture frame 2986; texture untouched, only `capture_frame` prop updated 2972→2986.
- 15 of 1614 fcurves changed, all on the 5 W5 objects. apply.py idempotent (2nd run D=0, identical).
- Render range (orig frames): 2956–3008.

## Sound
- The shutter is **baked into the score**: `unit1-final/work/snd/03/u3-score.wav` ("Music and effects" channel in mix.py). No separate shutter file anywhere (repo, project, Audio, strips: voice only). context-audit.md: no SFX except the camera shutter.
- Onset in score: sample **4,758,513** (score idx frame 2974.07); ~0.3 s noise burst.
- Cut 13/15 (score starts at Unit 3 frame 1): shutter at Unit 3 frame 2975.07 = in sync with the flash (Cut 15 film frames 7080–7087).
- **Cut 16 and v1 broke it**: the score was moved to start 62 frames early (score_offset 62×1600), so the shutter sounds at Unit 3 frame ≈2913 (Cut 16 film ≈7018), 2.07 s before the flash. In v1 (pauses −20 f before here) it sounds at v1 frame 2913 vs flash at v1 2956 (43 f early).
- items/W5/shutter.wav = score samples 4,758,033 … 4,773,872 (onset−480, 15,840 samples, 24-bit stereo, 5 ms fades). Contains the music bed underneath (bed RMS ~0.004 vs shutter ~0.02).
- Offsets, Unit 3 time with score at frame 1 (sample 0 = frame 1): original file start 4,758,033 (onset 4,758,513, frame 2975.07). **New: +14×1600 = +22,400 → file start 4,780,433 (onset 4,780,913, orig frame 2989.07)**, then apply the same pause remap as voice (v1 net −20 before → v1/v2 sample onset 4,748,913 if pauses unchanged).
- Decision needed: the original shutter stays inside the untouched music run (at Unit 3 ≈2913 with Cut 16's offset). Adding shutter.wav at "keep" gives two shutters unless the bed is ducked (volume only) for ~0.32 s at that spot — Hadi's music rule allows volume only, so this is his call.
