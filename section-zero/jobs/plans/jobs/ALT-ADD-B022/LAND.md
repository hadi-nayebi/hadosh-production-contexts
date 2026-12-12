# ALT-ADD-B022 — ready-to-land bundle (LOCAL PREP, hub zero, one writer)

Prepared 2026-12-11 ~22:32 EST. Nothing pushed; no GitHub calls made.
The single staging writer lands this on `muse/sz-next` (never live).

## Files (paths mirror the staging repo root)
- `system/scenes/section-zero/alt-b022.json` — variants group `alt-b022`:
  fork B022, rejoin B023, default `a` (OLD, inline), option `b` = NEW.
- `assets/audio/voice/alt/B022-b_ravi.wav` — Ravi TTS, verbatim NEW line.
  sha256 98096be77a3d1249cbd37ab6d1ec9559c06b66138d0e46ad7016fda622316948
- `assets/alt/captions/B022-b.png` — caption card, header "version B".
  sha256 22c02e4b424fd71dd1b7648ac9334e7e51a04d47114d44493a46fcd5f0bac141
- `raw100.wav` / `raw112.wav` / `raw116.wav` — speed probes, do NOT land.

## Measured (level-scan −35 dB, 10 ms windows)
- Recount: NEW = 30 syllables (job said 28; galleon 3 + history 3).
  Speed 116 take = 30/5.50 = 5.45 syl/s (above band); speed 112 chosen.
- Landed take (speed 112, trimmed speech −0.2/+0.15 s, 48 kHz mono 24-bit):
  file 6.40 s, speech 0.20–6.33 = 6.13 s, pace 30/6.13 = 4.89 syl/s
  (band 4.8–5.4), speech RMS −19.88 dBFS, peak −2.00 dBFS. Not time-stretched.
- Option length 6.85 s = 0.25 lead + 6.40 take + 0.20 tail; audio [0.25, 6.65].
- OLD pace for the record: job/final_script 32 syl / 7.4 s = 4.32 syl/s
  (below band); with the same recount convention OLD = 34 syl.

## Lander checklist (playbooks/ALT.md steps 4–7)
1. Re-read staging head; confirm fork/rejoin = staging beats B022/B023 starts
   (bundle uses local fragment values 131.512 / 139.245 — update if moved).
   Confirm `skel-black` asset exists on staging (alt-b040 uses it).
2. Add root includes: `"variants": {"$include": [..., alt-b022]}` + `assets.$include`
   (same shape as alt-b040's root wiring).
3. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors;
   `tools/music_fill.py ROOT --check` current. Runtime: ALT adds 0 s
   (default-only unchanged; no ALT-SEQUENCE).
4. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
5. ONE git-data commit to `muse/sz-next` (parent = re-read head, force:false;
   422 = rebuild on new head). Never live.
6. Create `ALT-SELECT-alt-b022` (status waiting-hadi) if none exists.
7. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B022&alt=alt-b022:b&full=1
