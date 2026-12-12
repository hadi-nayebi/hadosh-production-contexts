# SKEL-FIX-B040 — B040 skeleton bands fixed on muse/sz-next (dacffb7)

2026-12-11 22:06–22:09 EST. Base sz-next b03b1e1 (head re-checked before commit, unchanged; EXEC-B039-PARITY row 5252 still marked running since 21:39, no commit landed — it must rebase on dacffb7). Never live.

## Measured before → after (SKEL-REALCHECK method: silencedetect −35 dB/0.2 s, pace = 10 syl ÷ net speech)
| check | before | after | band |
|---|---|---|---|
| pace | 7.02 | 4.91 syl/s | 4.8–5.4 PASS |
| gap B039→B040 | 1.675 | 0.780 s | ≤0.8 PASS |
| trailing silence | 0.55 | 0.000 s | ≤0.5 PASS |
| leading silence | 0.225 | 0.000 s | ≤0.35 PASS |
| wav | 2.200 s, −20.2 LUFS | 2.036 s, −20.1 LUFS, peak −2.0 | — |

Fix: new Ravi TTS take of the same words ("Let's keep a picture of this pattern, too.", final_script B040), speed 124, trimmed/normalised like J0084 pace mode (48 kHz/24-bit mono, head/tail 0.05 s), never time-stretched; sha256 0fb85974…. JSON timing: B040 beat/voice/caption/black start −0.670 s (beat 278.237–281.557, voice 278.487–280.523); B039 end 278.907→278.237 in b036-040.json (one number, beat contiguity — cross-fragment, flagged in commit). Validator: SUMMARY 0 errors, 124 beats.
Side effect: gap B040→B041 1.000→1.284 s (slower take + earlier onset); owed by SKEL-FIX-B041 (row 5301), which must shift B041 start earlier the same way. Batch b040-045 still FAILs overall (B041–B045 fails remain); B040 itself PASSes.
PROPOSED (ARC-4): shutter flash should re-anchor to "picture" in the new take (~0.7 s into the line) when LAYER-B040 lands, not to the old clone timing — src: context/B040.md OPEN clock row.

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=3 duplicates=0 playbook_defects=1 json_writes=2 plan_ready=yes
CLAIMS:
1. Pace 7.02→4.91, trailing 0.55→0.000, leading 0.225→0.000 — src: silencedetect −35 dB/0.2 s on old/new B040_ravi.wav, 2026-12-11 22:08 EST.
2. Gap B039→B040 1.675→0.780 s — src: B039 voice end 277.707 (b036-040.json audio_runs) to B040 onset 278.487 (b040-045.json voice-b040 + measured lead 0).
3. Commit dacffb7 on muse/sz-next, parent b03b1e1, ref updated non-force — src: GitHub git-data API readback 22:09 EST.
4. Validator 0 errors with edited fragments + new wav — src: tools/validate_scene.py --no-smooth on root final.json, 22:08 EST.
5. Gap B040→B041 worsened 1.000→1.284 s, owed by row 5301 — src: B041 onset 281.807 − B040 speech end 280.523.
