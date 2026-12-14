# LAYER-B062-4 producer report (row 3250, 2026-12-14 09:23 EST)
STATS: new_items=3 sourced_items=3 gaps_closed=0 json_writes=1
CLAIMS:
1. Staging enqueue 1797258229658-LAYER-B062-4, 1 file system/scenes/section-zero/b061-065.json, base blob ad1a47bff68086037b61d4551eb30cd883632f49 (staging rem) -> e6dab9be0c99e7f7165cd1ee94f2956325d11014; spool != base, --base-from work/3250-pristine.
2. Three scale pulses 1->1.10->1 (attack 0.15s, release 0.20s), peaks beat-local 0.45 houseboat label, 2.93 boatness label, 5.73 step group (origin [0.642,0.398]) on stressed di-REC-tion; src-window keys = timing.src[0] 470.999855 + beat-local; gaps 2.48s/2.80s >= 0.5s. Onsets from placed B062_ravi.wav waveform: /h/ clip 0.22, BOAT /b/ 2.70, REC 5.50, voice at beat-local 0.25. No pulse on "step" (draw-on beat-local 1.50-2.76 is its event).
3. validate_compartments.py 0 errors/0 warnings; validate_scene.py --no-smooth 2 errors/48 warnings identical to pristine (pre-existing missing alt-u01-3-b001-ravi.wav). Render work/3250-out/b062.mp4 390x218 4fps 29 frames, peak-adjacent frames non-black.
