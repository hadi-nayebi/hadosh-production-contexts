# LIVE-PROMO-PREP-V2 — live candidate v2 (row 14270, Ravi lane, 2026-12-13)

Candidate v2 = live head `d93aa84622` (muse/section-zero-polish, subtree tree `2aa79c23`, 278.907 s) **plus only** the
verified voice rows inside B001–B035.1. Live's own B036–B039 fragment is kept and shifted by the canonical
`plans/context/time_insert.py` (no hand edits to scene JSON). NOT pushed, no branch created.

- Local tree: `work/live-promo-v2/cand2/` — git tree sha **`5376f3e908a9035373dc14ae8b926b9b2f55fba1`**
  (computed with `work/live-promo/treesha.py`, which reproduces live's `2aa79c23` exactly).
- Length **292.788 s** (4:52.79) = 278.907 + 6.0038 + 2.27735 + 5.6.
- Rebuild from live bytes: `work/live-promo-v2/run_v2.sh` (copy live → `build_v2.py` → `music_fill.py --write` →
  validator). Scripts copied to `plans/context/reports/live-promo-v2/`.
- Files changed vs live (11): fragments b011-015, b016-020, b021-025, b026-030, b031-035, b036-040, root
  `section-zero-b001-035.final.json`; takes B015_anything-twice.wav, voice-19.wav, B035_ravi.wav (replaced, byte-equal to
  staging) and B035.1_ravi.wav (new).

## What is in / out

| row | in v2 | what |
|---|---|---|
| 8954 TX-B015-ARITH | yes | locked B015 narration + Ravi take (11.95 s), hold +6.0038 s at 83.412, B015 end 89.4158, pulse-8 B015 firing 78.022→78.4671 (new EIGHT onset) |
| 10092 TX-B019-PROPERTY | yes | "…by one property…" + Ravi take, hold +2.27735 s at 120.6158, B019 end 122.89315, voice-19 asset ravi-b019 (hadi null) |
| 9221 TX-B035-BRIDGE | yes | new B035 take + new beat B035.1 "So speed needs its own direction, perpendicular to both. Can you find it?" (5.6 s) |
| 6150 B020 gap retime | **no** | separate fix inside B020, not a dependency of 8954/10092 → v2 B021+ is +0.465 s vs staging |
| B028–B029 pulses (6035/6124) | no | not verified |
| B030/B031 ±0.08 nudge, B001–B005 staging work, easing change, staging compiler/tools | no | out of scope |
| staging B036–B039 (parity work + locked takes) | **no** | below the cut; live's B036–B039 kept, shifted +13.88135 s |
| row 8954's folding-rule fade +6.0038 | **no (by design)** | see "deviation" below |

### Deviation from the rows' literal values (why, with evidence)
1. **Insert method.** Staging shifted every key after T; live's canonical `time_insert.py` inserts a **hold in the film
   clock** (`film.clock` gains `[83.412→81.2787],[89.4158→81.2787]`, …), so every later frame is the pre-insert frame
   shifted. Row 8954's folding-rule fade move (+6.0038 on film-local keys) is correct only for staging's method: on v2 it
   made the brass rule hang over B016 (first identity pass: B016 @ live 87.595 differed, 5,438 px, max Δ147). Live's fade
   is at teaching-local 80.953 = global 84.52, i.e. after T, so on v2 it already lands at 90.52 s — after the new voice
   end 86.99 s, which is exactly row 8954's intent. Edit dropped; `build_v2.py` documents it.
2. **B035.1 hold point.** An exact hold at B035's end (258.916) would freeze live's B036 camera drop mid-move
   (`spaces/b036` keys start 2.04 s before B035 ends) and the speedboat slide (time_insert refuses: moving-across-T /
   frozen-mid-move). `build_v2.py` walks back (dry-run only) to the first instant nothing moves: **255.97115** (live
   247.69005). B035's picture holds there 5.6 s; voice-035 is left in place (the one allowed `audio-spans-T` flag), the
   B035.1 beat window is 258.91615–264.51615, voice-035-1 at 259.11615 (= start + 0.2, as staging). Live's drop + tail
   then play exactly as live into B036.
3. `integration.playUntil` (a number on live = live's B039 end 278.907) followed the inserts → 292.78815
   (time_insert doesn't own integration fields; set in `build_v2.py`).

## Per-beat table (live → v2)
| beat | live window s | v2 window s | shift s |
|---|---|---|---|
| B001 | 0–5.267 | 0–5.267 | +0.0000 |
| B002 | 5.267–9.367 | 5.267–9.367 | +0.0000 |
| B003 | 9.367–14.1 | 9.367–14.1 | +0.0000 |
| B004 | 14.1–16.267 | 14.1–16.267 | +0.0000 |
| B005 | 16.267–20.3 | 16.267–20.3 | +0.0000 |
| B006 | 20.3–23.9 | 20.3–23.9 | +0.0000 |
| B007 | 23.9–33.478 | 23.9–33.478 | +0.0000 |
| B008 | 33.478–38.578 | 33.478–38.578 | +0.0000 |
| B009 | 38.578–46.112 | 38.578–46.112 | +0.0000 |
| B010 | 46.112–50.812 | 46.112–50.812 | +0.0000 |
| B011 | 50.812–54.278 | 50.812–54.278 | +0.0000 |
| B012 | 54.278–59.512 | 54.278–59.512 | +0.0000 |
| B013 | 59.512–66.812 | 59.512–66.812 | +0.0000 |
| B014 | 66.812–74.945 | 66.812–74.945 | +0.0000 |
| B015 | 74.945–83.412 | 74.945–89.4158 | +0.0000 |
| B016 | 83.412–91.778 | 89.4158–97.7818 | +6.0038 |
| B017 | 91.778–98.878 | 97.7818–104.8818 | +6.0038 |
| B018 | 98.878–106.845 | 104.8818–112.8488 | +6.0038 |
| B019 | 106.845–114.612 | 112.8488–122.89315 | +6.0038 |
| B020 | 114.612–123.578 | 122.89315–131.85915 | +8.2812 |
| B021 | 123.578–131.512 | 131.85915–139.79315 | +8.2811 |
| B022 | 131.512–139.245 | 139.79315–147.52615 | +8.2811 |
| B023 | 139.245–146.745 | 147.52615–155.02615 | +8.2811 |
| B024 | 146.745–152.645 | 155.02615–160.92615 | +8.2811 |
| B025 | 152.645–160.112 | 160.92615–168.39315 | +8.2811 |
| B026 | 160.112–167.212 | 168.39315–175.49315 | +8.2811 |
| B027 | 167.212–179.545 | 175.49315–187.82615 | +8.2812 |
| B028 | 179.545–186.612 | 187.82615–194.89315 | +8.2812 |
| B029 | 186.612–195.945 | 194.89315–204.22615 | +8.2811 |
| B030 | 195.945–206.368 | 204.22615–214.64915 | +8.2811 |
| B031 | 206.368–209.135 | 214.64915–217.41615 | +8.2811 |
| B032 | 209.135–220.368 | 217.41615–228.64915 | +8.2811 |
| B033 | 220.368–230.235 | 228.64915–238.51615 | +8.2811 |
| B034 | 230.235–237.535 | 238.51615–245.81615 | +8.2811 |
| B035 | 237.535–250.635 | 245.81615–258.91615 | +8.2811 |
| B035.1 | —–— | 258.91615–264.51615 | new |
| B036 | 250.635–258.122 | 264.51615–272.00315 | +13.8811 |
| B037 | 258.122–264.205 | 272.00315–278.08615 | +13.8811 |
| B038 | 264.205–273.217 | 278.08615–287.09815 | +13.8811 |
| B039 | 273.217–278.907 | 287.09815–292.78815 | +13.8811 |

## Music
`tools/music_fill.py --write` (live's own tool) on the v2 root, then `--check`: **edits current**.
- Segments: bars 1–59 from 0.03 s → **join at 208.2846 s** (bar 59 → 35, loop seam 0.599, 1-beat crossfade) →
  ending bars 69–74 at **271.8199 s** (seam 0.761, 2-beat crossfade), closing downbeat 292.998 s vs film end 292.788 s.
- Live was: join 248.33345 (bar 68→49, seam 0.789), ending at 275.11185 (seam 0.109).
- The 208.28 join seam (0.599) is weaker than live's 0.789 — it is the clip's segment s3; ear check needed.

## Validator (`validate_scene.py ROOT --no-smooth`, live's tool)
Live 0 errors / 24 warnings → v2 **0 errors / 23 warnings** (0 new errors). Warning delta: − "voice-19 hadi_held used by
no mode" (row 10092 sets voices.hadi null); "integration.playUntil not a beat end" fixed by following the inserts;
"mixed mode falls back" 27 → 29 clips (B019 and B035.1 have no Hadi take). Output: `live-promo-v2/val_v2.txt`.

## ASR + pace (ONE method)
faster-whisper small.en on the placed files, normalized word match. Pace = vowel-group syllable count of the narration
÷ speech-only seconds, speech = file length − silences found by ffmpeg `silencedetect=noise=-35dB:d=0.05` (the rows'
own silence setting). Band 4.8–5.4.

| beat | take | ASR | syl | speech s | pace | band |
|---|---|---|---|---|---|---|
| B015 | placeholder-ravi/B015_anything-twice.wav | exact | 52 | 9.90 | 5.25 | in |
| B019 | placeholder-ravi/voice-19.wav | exact | 36 | 7.09 | 5.08 | in |
| B035 | placeholder-ravi/B035_ravi.wav | exact | 40 | 7.46 | 5.36 | in |
| B035.1 | placeholder-ravi/B035.1_ravi.wav | exact | 19 | 3.13 | **6.07** | **above** |

B035.1 is fast by this method (it measured 4.86 with d=0.25 in v1 — the gap between the methods is the short pauses).
It needs a slower re-take before the clone swap; never time-stretch.

## Identity render
120 full-size 1280×720 PNG pairs, rendered through render_slot (warm lane) by `tools/review_serve.py` job kind `pngt`,
each tree with ITS OWN player (live's player for live, cand2's — identical files — for v2). 3 samples per beat (start
+0.3, middle, end −0.3) for all 39 live beats at live time t vs v2 time t + shift(t), plus 3 samples inside the B035.1
hold vs live's frame at the hold point 247.69005. Rows/results: `live-promo-v2/ident_rows.json`, `ident/result.json`.

- **115 / 120 byte-identical** (PNG sha256 equal), including every sample of B001–B024, B026–B039 and the changed-voice
  beats B015/B019/B035 (their picture is unchanged by design).
- 5 differ by rounding only: B025 two samples 5 px, max Δ 1/255; the 3 hold samples 15 px, max Δ 2/255 (they are
  identical to each other — the picture is truly frozen — and differ from live's 247.69005 frame by the 6-decimal clock
  rounding 245.556667 vs 245.55672 film-local, a 53 µs sub-frame offset).
- First pass (before dropping row 8954's fade move) had B016 @ live 87.595 differing by 5,438 px (brass rule over B016);
  fixed in `build_v2.py`, second pass clean.

## Renderer — root cause and fix
Not one cause — four, measured 08:10–09:35 EST (load 15–19 on a 1.5-CPU cell most of the time):

1. **One warm server for both lanes (main cause of the fast-lane kills).** Every review.py job, fast and heavy, queued on
   one page behind one lock, and render_slot's 120 s fast-lane cap counts that wait. Proof (faulthandler dump, 13:25 UTC):
   a 2-frame fast job sat 65 s in `socket.readinto` before the server started it, then scene load 39 s → killed/near cap.
2. **Abandoned jobs kept running.** When render_slot killed a client, the server still rendered the dead job to the end
   and blocked the next one (cascade of `KILLED after 120s`, render_slot.log 07:11, 08:09, 08:39).
3. **Heavy-lane browser renders starve.** Cold Chromium at nice 19 gets ~1/66 of a CPU against nice-0 PDF/panel/grep
   work, and warm-server jobs waited in the heavy FIFO behind unchunked Blender holds of 5–12 min (my 2-frame heavy
   probe: 377 s for a slot + 132 s wall; identity tickets queued 9+ min). Also seen: a unit-07 Blender running OUTSIDE
   render_slot at nice 0 (`render_u07_v2.sh`, L-513 breach).
4. **The warm page drew with the wrong player.** The server always loaded `pipeline/wt`'s compiler/v2/player.js
   (differs from live's), so every warm review clip showed wt's compiler, not the job's film. Plus each job re-loaded
   the whole scene even when unchanged (39–124 s per load, frames only 0.4–1.1 s each).
5. Found while fixing: ~20 worktree mirrors (`work/*/tools/render_services.sh`, full old copies) look for the string
   `review.py serve`; not finding it they started a legacy server over the port file (09:19 EST) — clips rendered in
   that window used wt's player and were thrown away.

**Fix (tools, all local; full copies in `live-promo-v2/tools/`, plus diffs against the old copies still in `work/alt-wt/tools/`):**
- `tools/review_serve.py` (new): the warm server, same client protocol. Page loads `<job tree>/compiler/v2/player.html`
  via /fs (reloads only when that player changes); unchanged scene = film reused; every frame checks the client socket
  and drops the job at EOF; new job kind `pngt` (full-size PNGs at arbitrary scene times, for identity across
  non-frame-aligned shifts). Command line keeps the literal `review.py serve` for the old mirror copies.
- `tools/render_services.sh`: starts/keeps TWO warm servers — heavy (`/tmp/muse-review-server.json`) and fast
  (`/tmp/muse-review-fast.json`).
- `tools/render_slot.sh`: fast lane exports the fast server's port file; heavy-lane warm-server jobs (review.py
  without `--cold`, warm_png, ident_client) go to a new **warm** lane (own lock + FIFO, nice 5, no kill, OVER-HOLD
  logged), no longer behind Blender; heavy-lane cold browser renders run at nice 5 (Blender stays 19).
- `tools/warm_png.py`: no cold fallback when the server says `player: per job`.

**Evidence (all through render_slot):**
- Before: 2-frame fast probe 13:22 UTC → `KILLED after 120s`, nothing drawn; heavy probe 13:24 → 377 s slot wait + 132 s.
- After: fast 2-frame 13:31:09 UTC `fix2a.mp4` 110.7 s wall (first load of a fresh page, 106 s), next 2-frame
  13:31:17 **7.1 s wall** ("scene unchanged: reused loaded film", 2 frames 1.5 s); cancel test 13:32:06 server log
  `CANCELLED client gone after 2/30 frames`; cold 2-frame in fast lane 13:34 = 109 s (Chromium does start at nice 0);
  identity renders 120+120 full-size PNGs through the warm lane (608 s / 374 s holds) with the job's own player.
- Remaining risk: the FIRST job on a freshly started server needs a full page load (72–124 s under load) — close to the
  120 s fast cap after a VM restart (one kill seen 09:11 EST right after the VM restart). The worktree mirrors still
  carry old render_slot.sh copies (they don't get the warm/fast-server lanes) — they should become the 2-line wrappers
  their header promises.

## Review clip
`~/workspace/your_files/section-zero/live-candidate-v2-0953.mp4` — 58.1 s, 640×360, 15 fps, with picture, captions +
header (review overlay), JSON audio mix (mean −18.1 dB, peak −0.8 dB). Rendered from cand2 with cand2's own player via
the warm lane (4 holds: 102 s, 74 s, 96 s, 320 s). Segments (v2 scene time):
1. 74.4–89.9 B015 new take (+6.00 s hold; picture holds on the number line while "the arithmetic relationship…" plays).
2. 112.4–123.4 B019 new take (+2.28 s hold).
3. 204.3–214.3 music join at 208.28 s (bar 59 → 35, seam 0.60).
4. 245.3–267.0 B035 new take, the 5.6 s hold, B035.1, into live's B036 shifted +13.88 s.
Note for the ear check: during the hold the speedboat does not move while B035 says "Slide the speedboat across the
tray" (live's slide happens earlier, inside B034/B035's start, unchanged).

## Open points for Ravi before pushing
- Ear/phone check of the four changed lines, the B035 hold + B035.1, and the 208.28 s music join (clip).
- MIXED mode plays Ravi TTS for B015, B019, B035, B035.1 among Hadi clone lines; "placeholder takes never ship" vs the
  02:32 iterated-part rule is an open decision; Hadi clone takes of these wordings are owed (one-for-one swap).
- B035.1 "…perpendicular to both. Can you find it?" flows into live's (pre-lock) B036 "You guessed it again. We need a
  third number… perpendicular to the last two." — "perpendicular" repeats within 6 s.
- B035.1 pace 6.07 by the stated method (above band).
- Row 6150 (B020 −0.465 s gap) excluded; all included rows are still effective:no pending ear/phone.

## Addendum 2026-12-13 10:11 EST — B035.1 slower re-take (v2b)
- Why: B035.1 take measured 6.07 syl/s by this report's one method (above 4.8-5.4); never time-stretch.
- New take: same route as row 9221 (`/opt/hatch/bin/tts speak --speed`, Ravi voice; row 9221 used speed 112), speed 102,
  trimmed/levelled with row 9221's chain (-50 dB edge trim, -20.1 LUFS, limiter, 50 ms head/tail): 5.167 s, peak -2.0 dBFS,
  sha256 1835fe243f2c843fb85e951d8aeafc05b1655a42ae72276ed806a65e8b9db3f2. Takes tried (same method): speed 96 4.75,
  92 5.05 (5.71 s, too long for window), 88 5.08 (5.50 s), 100 5.71/5.12, 98 5.64, 104 6.22, 108 5.80, 102 5.11 chosen.
- Pace (vowel-group syl / speech-only, silencedetect -35 dB d=0.05): **5.11** (19 syl / 3.72 s). ASR faster-whisper
  small.en: **exact** (on the file and again on the rendered clip audio). Scripts: `live-promo-v2/b351/`.
- Window unchanged (B035.1 5.6 s; clip start +0.20 s): clip end 263.560858 -> 264.282775 in v2 (0.33 s before voice-b036),
  so no time_insert. Edit = clip end + asset sha/note (`b351/edit_stage.py`), take file replaced.
- Staging: stage_writer queue `1797174223908-LIVE-PROMO-PREP-V2` (b031-035.json + B035.1_ravi.wav, based on mirror blobs
  equal to state rem 9077d64a / 9f9ff5d2); staging-mirror validator 61 err/47 warn before and after (0 new). Landing not yet seen.
- Candidate: `build_v2.py` applies the same edit; `run_v2.sh` rerun -> tree **6bfe39d88824fbd6c4ef6f2b6866bcb31ffd6ebc**
  (treesha.py; live reproduces 2aa79c23), length 292.788 s unchanged, music_fill --check current (join 208.2846, ending 271.82),
  validator 0 errors / 23 warnings.
- Clip: s4 (245.3-267.0) re-rendered through render_slot (warm lane), others unchanged ->
  ~/workspace/your_files/section-zero/live-candidate-v2b-1011.mp4 (58.15 s).
- Still open: ear/phone check; "perpendicular" repeats within ~6 s (B035.1 then live pre-lock B036); live B036 take measures
  5.45 by the same method (live, not in scope); MIXED-mode Ravi lines among clone lines; Hadi voice decision.
