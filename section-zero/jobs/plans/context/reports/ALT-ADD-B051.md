# ALT-ADD-B051 — LOCAL PREP ready-to-land (2026-12-11 22:38 EST)

Hub read first (plans/CONTEXT_HUB.md local). Zero GitHub/gh.py calls in this job.
Nothing landed on `muse/sz-next` (ONE WRITER): the staging writer lands the three
prepared files below in one git-data commit, then validator + identity.
OLD stays default; runtime added = 0 s (default-only, ALT not sequenced).

## Prepared files (local, mirrored to landing paths)
Prep root: `~/workspace/section-zero/polish/work/alt-prep-b051/`
- `system/scenes/section-zero/alt-b051.json` — sha256 7c83cb48b666ecfa95e74bddb060d5bccb2357c991ed73557917471449f6dfa9, JSON valid
- `assets/audio/voice/alt/B051-b_ravi.wav` — sha256 d9e69034c078ea00433f1065191a06c201ee6eec93c38e5c94a20c2c20fe78a5
  (lands at `system/scenes/assets/audio/voice/alt/B051-b_ravi.wav`; raw speed-128 take kept at prep root `B051-b_raw128.wav`)
- `assets/alt/captions/B051-b.png` — sha256 412a0dae3bebadc406c65dae64904266c6c4262a96792c93e5a9e0b906676d1d
  (lands at `system/scenes/assets/alt/captions/B051-b.png`, 1280x720, header "B051 · ARC-5 · version B", card text == NEW verbatim, viewed)

## Variants spec (in alt-b051.json)
- Group `alt-b051`, fork_beat B051 (fork 334.247), rejoin_beat B052 (rejoin 341.298)
  — read from local alt-wt fragment b051-055.json (B051 334.247–341.298, B052 start
  341.298, OLD clip fork+0.25); writer re-reads head and re-pins fork/rejoin to
  B051.start / B052.start before landing.
- Option `a` "A · now": inline, default, beats [B051] — OLD verbatim:
  "Those three properties help us tell boats apart. So where in these directions is the part they all have in common?"
- Option `b` "B · “but where … is what”": picture own, length 7.051 (= beat window
  rejoin−fork, picking B shifts nothing after rejoin), beats/nodes 0..7.051
  contiguous [black, caption], audio [0.25, 5.718] gain 0.891,
  voices {hadi: null, ravi: alt-b051-b-voice}. Narration NEW verbatim:
  "Those three properties help us tell boats apart. But where in these directions is what they all have in common?"
  Caption 111 chars / 7.051 s = 15.7 CPS.
- Root landing edits: add `"section-zero/alt-b051.json#/variants"` to root
  `variants.$include` and `"section-zero/alt-b051.json#/assets"` to root `assets.$include`.
- UI (Hadi 22:23): small A/B circles in corner/control row, never covering video,
  5→1 countdown on default A, no pop-up cards; circles reappear briefly at rejoin.

## Ravi TTS take + pace recount (measured)
- `/opt/hatch/bin/tts speak --text-stdin --format wav --speed 128`, NEW verbatim,
  draft Ravi voice only, never fal/clone, never time-stretched.
  (Speed 112 first: speech span 5.906 s = 4.40 syl/s, below band — rejected.)
- Syllable recount NEW = 26 (11 + 15; properties 3, apart 2, directions 3, common 2).
  Final file speech span at −35 dBFS silencedetect = 0.276–5.318 = 5.043 s
  (sentence pause 2.638–2.964 inside span) → 26/5.043 = **5.16 syl/s, band 4.8–5.4 ✓**,
  target ≈5.1 s. OLD recount 27 syl, placeholder speech 0.241–6.159 = 5.918 s
  → 4.56 syl/s (below band; TX row said 4.58 at 5.9 s).
- File: 48 kHz mono 24-bit, 0.2 s lead pad + speech + 0.15 s tail = 5.468 s,
  peak −2.0 dBFS, mean −22.9 dBFS whole file (incl. pauses/lead/tail; peak cap
  binds before ~−19.5 speech-RMS target — writer checks level vs OLD at landing,
  do not re-limit). Clone swap later = `B051-b_hadi.wav`, only if Hadi approves wording.
- Words == NEW rests on verbatim TTS input + narration/caption text; no ASR/ear
  check this job — owed at landing/SELECT listening.

## Landing checklist for the single sz-next writer
1. Re-read ref/head; copy the 3 files to the landing paths above; root $include edits;
   confirm field spelling vs `system/compiler/v2/VARIANTS.md` + alt-b040.json.
2. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors (report both
   runtime numbers); `tools/music_fill.py ROOT --check` current.
3. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
4. Create `ALT-SELECT-alt-b051` (status waiting-hadi) if none exists.
5. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B051&alt=alt-b051:b&full=1

src: jobs/ctx/5255.md ALT-ADD-B051 (from TX-B051 row 5175); context/B051.md ## TX +
CONCEPTS C051-055-1; playbooks/ALT.md; hadi-chat 2026-12-11 21:10 TX + 21:29 ALT-ADD
+ 22:23 A/B circles.
