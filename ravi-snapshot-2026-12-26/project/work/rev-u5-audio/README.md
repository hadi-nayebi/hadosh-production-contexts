# REV-U5-AUDIO — review of U5-AUDIO (Unit 5 GEN audio)

Reviewer 73d714bf, 14:32–14:38 EST Dec 26 2026. **Verdict: right way.** Critical list covered, no must-fix.

## What I ran (all from PROJ = ~/workspace/projects/section-zero-blender)
- Rerun builder: `render-slot/cpulock --job REV-U5-AUDIO -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 unit5-build/build_u5_audio.py` → `rerun-build.log`. Bed and envelope byte-identical; voice and mix **sample-identical** (max |diff| 0) but file SHA differs (libsndfile FLOAT WAV PEAK-chunk timestamp, bytes 61–62). sound.json/proof rewritten with the new SHAs, self-consistent. Before/after: `before-sha.txt`, `rerun-sha.txt`.
- Builder probes/facts rerun: identical logs (21/21 probes).
- My own judge (does not import the builder): `~/workspace/tools/audioenv/bin/python3 work/rev-u5-audio/check_u5_audio.py` → PASS on the real product.
- Plants: same script `--plant NAME`, 9 plants, all caught → `plants.log`. Six are outside the builder's 8 known-bads (`census.py` → `census.log`, count_outside 6): 0.05% bed stretch, 2 s loop, loud fill, stale Unit 4 end (old 1962 f), mix ≠ voice+bed, extra 0.5 s pause.
- Loudness (ffmpeg ebur128): GEN −14.7 LUFS / peak −1.9 dBFS, v7A −14.7 / −1.9 → `loudness.log`.

## Critical list (Hadi's rules) — each covered
| item | evidence |
|---|---|
| voice-only retime | every v7A sample bit-identical at its shifted place, +144 f (17 inserts) |
| fills are room tone inside their silence | worst fill −1.6 dB vs its own silence, peaks < −40 dBFS |
| pauses in researched bounds | re-measured on built voice: none over/under except the retime's kept rows (3.7 s lift, 3.07 s "Look closer.", 1.4 s / 1.1 s section turns) |
| music one continuous unedited run, volume only | bed = rec[2849864+n]·env[n] from 1 s, 1.00 LSB24; envelope smooth (max 0.48 dB per ms) |
| restart only at 4→5 join, from where Unit 4 music ends now | exact 1 s equal-power restart from sample 11694735, residual 1.00 LSB24; Unit 4 retimed bed's last 0.1 s = rec[..11694735] (rel residual 0.0000) |
| no effects in bed/mix | mix = voice + bed (0.25 LSB24); shutter/pause strips empty |
| no click / no drop at join | boundary step 0.0005 vs local p99.9 0.0010; bed ≥ −49.9 dB across join |
| take A flagged as Hadi's call | sound.json line_take A + HADI'S CALL flag |
| loudness matches v7A | identical |

## Named limits accepted (builder's, on evidence)
- **Unit 4 length dependency.** Crossfade source is Unit 4's *retimed* run end (1950 f, `u4-gen-retimed.json`), matching the coordinator's 14:05 decision (build/compare on 1962, post-compare retime [[119,−9],[1290,−3]]). Unit 4's spec still says 1962 with retime pending. Requirement written into the consumer U5-C1-DRAFT task: the joined Units 4→5 film must use Unit 4 at the frames in `unit5-build/proof/u5-audio.json` music.unit4_frames, else rerun build_u5_audio.py first.
- **Unit 6 knock-on:** Unit 6 music in-point 8257864; with 2346 f ends 250.239 s, inside the 262.032 s recording.

## Archive (dispositions in ops/review-archive.jsonl)
1. FLOAT WAV PEAK timestamp makes file SHAs non-reproducible though samples are identical → lesson, section_zero_unit_upgrade "Checks by job type" (Unit GEN audio line).
2. Room-tone functions restated as a copy of the v7 script → lesson, same line: future units import them from `unit5-build/build_u5_audio.py` (main-guarded), never a third copy.

## Not covered
- I did not listen; the 17 joins are judged by measurement (levels, edge continuity, bit-identity outside fills).
