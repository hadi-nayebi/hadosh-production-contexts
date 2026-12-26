# REV-ASM-LOUD-FADE-PRESENCE — review (Dec 25, 2026, ~02:35 EST)

Reviews ASM-LOUDNESS-GATE, U1-FADE-STEM, KIT-PRESENCE-UNIFY. No Blender, no lock; scratch in review-scratch/rev-alfp.

## Verdicts
| Job | Verdict | Why |
|---|---|---|
| ASM-LOUDNESS-GATE | right way | BS.1770-4 / EBU R128 integrated, LRA, true peak via ffmpeg ebur128 on sample-accurate atrim spans; per-unit integrated step across the join gated at 1 LU (R128 ±1 LU tolerance practice), FLAG (not FAIL) when the shipped Cut 16 already has the step, so Hadi judges and music is never altered to pass. Target −14.5 ±0.5 LUFS and TP ≤ −1 dBTP are flags only (streaming practice). Self-test 9/9 PASS (−20 dBFS 997 Hz stereo sine = −20.0 LUFS, 3 dB drop = −3.0 LU → FAIL, same-as-shipped → FLAG). |
| U1-FADE-STEM | right way | Fade applied to the music stem (film-bed) only, raised cosine to exactly 0 from 134.733 s (Unit 3 score entry, verified by REV-U1-ASSEMBLE-FINISH from audio); voice stem (film-voice) added back untouched; output equals the published film mix sample-for-sample before 134.733 s. Asserts: voice sample-identical, music unchanged before start, music last sample 0, voice unattenuated in tail (residual 3e-8); each assert caught its broken case (old whole-mix fade, 0.5 s early, non-zero end, ducked voice). Full-length real tail check in memory: voice tail rms 0.0920 untouched, music tail rms 0.0068 → 0.0044. |
| KIT-PRESENCE-UNIFY | right way | exits.py and labels.py now key presence only through asset_place.add_presence → key_presence (CONSTANT keys, CONSTANT extrapolation, Object.hide_render, never hide_viewport, never absence by scale) — Blender 4.3 manual, Visibility: Show in Renders is animatable; REV-U1-SCALEHIDE. Merge per event keeps earlier events. selftest_presence 16/16 PASS (lint refuses old copies; old exit_shrink caught renderable at scale 0, frames 214–216). |

## The "return exits disappear one frame earlier" flag — correct, no visible change
exit_return keys location/scale on flight frames start..start+16; the final flight frame (start+16) is the 3% dot at the origin and stays SHOWN. hide_render turns on at start+17, the frame where scale is already exactly 0 (old code left the object renderable at scale 0 forever). Measured with kit/motion: f114 0.454, f115 0.257, f116 0.030 shown, f117 0.0 hidden. Same picture as before; only the invisible scale-0 object stops being renderable. Same for exit_shrink (hidden on the frame scale hits 0) and label grow (hidden only on the 1e-5 hold frame). exit_dissolve timing unchanged (hidden start+frames+1).

## Reruns (this review)
- kit/selftest_loudness.py 9/9 PASS (9.7 s); kit/selftest_presence.py 16/16 PASS; kit/selftest_checks.py 12/12 PASS (6.6 s).
- Partial assembly `--last 200 --u2-frames 150`: FRAMES OK, Unit 1 kit audio sample-exact, JOIN IDENTITY OK (200 + 152 frames bit-identical), FADE self-check OK with all 4 broken cases caught, full-length tail check OK, loudness U1 −14.4 LUFS TP −2.1, U2 −14.7 (step −0.30 LU, shipped −0.10), ASSEMBLE OK PARTIAL.
- Change made (allowed one-liner): selftest_presence.py default old-copy dir is now kit/selftest_fixtures/pre-presence (was /tmp/kpu). Backup: review-scratch/rev-alfp/selftest_presence.pre-review.py.

## Flags (not shortcuts)
1. Assembly runtime: partial run took 7 min 12 s beside the render (decode/framemd5/ebur128 at nice 15). The final (1,356 + 2,748 frames) will take longer than the earlier 3–6 min estimate; time it after the render frees the CPU.
2. Partial mode loudness is NOT GATED when the Unit 2 span after removing the fade tail is under 3 s (here 3.0 s minus rounding); use --u2-frames ≥ 200 to exercise the gate in partial. Final mode gates.
3. --u2-frames 150 produced 152 frames (stream-copy stops on GOP); known, final uses the whole Unit 2 and asserts 2,748.
4. Blender-side kit/selftest.py and selftest_labels.py were not run (no slot); run at Unit 2's first admitted session as the build job says.
