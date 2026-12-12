# ALT-ADD-B020 — LOCAL PREP ready-to-land (2026-12-11 22:33 EST)

Zero GitHub calls in this job. Nothing landed on `muse/sz-next` (ONE WRITER):
the staging writer lands the three prepared files below in one git-data commit,
then validator + identity. OLD stays default; runtime added = 0 s (default-only).

## Prepared files (local, mirrored to landing paths)
Prep root: `~/workspace/section-zero/polish/work/alt-prep-b020/`
- `system/scenes/section-zero/alt-b020.json` — sha256 a7e051709d70194b97416dae92b98a0cc062342c98fb90f8295a9444e64c16d0, JSON valid
- `assets/audio/voice/alt/B020-b_ravi.wav` — sha256 e1608453e368b705177cc4195df8a5e2299a40df65db52cd0ecfc9b71f7e28aa
  (lands at `system/scenes/assets/audio/voice/alt/B020-b_ravi.wav`)
- `assets/alt/captions/B020-b.png` — sha256 52b72426e5b94a42ccec2d65109c42b98ec750064182986aacb4a390de00ad65
  (lands at `system/scenes/assets/alt/captions/B020-b.png`, 1280x720, header "B020 · ARC-2 · version B")

## Variants spec (in alt-b020.json)
- Group `alt-b020`, fork_beat B020 (fork 114.612), rejoin_beat B021 (rejoin 123.578)
  — read from local alt-wt fragments b016-020.json / b021-025.json; writer re-reads
  head and re-pins fork/rejoin to B020.start / B021.start before landing.
- Option `a` "A · now": inline, default, beats [B020] — OLD verbatim:
  "We want to build a map of meaning for all words. What could we add to represent the galleon’s size and era independently?"
- Option `b` "B · “what else could we add”": picture own, length 7.5, beats/nodes
  0..7.5 contiguous, audio [0.25, 7.302] gain 0.891, voices {hadi: null, ravi: alt-b020-b-voice}.
  Narration NEW verbatim: "We want to build a map of meaning for all words. What else could we add to represent the galleon’s size and era independently?"
- Root landing edits: add `"section-zero/alt-b020.json#/variants"` to root
  `variants.$include` and `"section-zero/alt-b020.json#/assets"` to root `assets.$include`.

## Ravi TTS take + pace recount (measured)
- `/opt/hatch/bin/tts speak --text-stdin --format wav --speed 120`, NEW verbatim,
  draft Ravi voice only, never fal/clone, never time-stretched.
  (Speed 100 first: speech span 8.104 s = 4.20 syl/s, below band — rejected.)
- Syllable recount NEW = 34 (12 + 22; meaning 2, represent 3, galleon’s 3, era 2,
  independently 5). Speech span at −35 dBFS level scan = 6.702 s
  (sentence gap 2.53–2.90 s inside span) → 34/6.702 = **5.07 syl/s, band 4.8–5.4 ✓**,
  inside target 6.3–7.1 s and beat dur 8.97 s. OLD pace 33/7.1 = 4.65 syl/s (below band).
- File: 48 kHz mono 24-bit, 0.2 s lead + speech + 0.15 s tail = 7.052 s,
  speech RMS −19.8 dBFS, peak −2.0 dBFS. Clone swap later = `B020-b_hadi.wav`,
  only if Hadi approves the wording.

## Landing checklist for the single sz-next writer
1. Re-read ref/head; copy the 3 files to the landing paths above; root $include edits.
2. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors;
   `tools/music_fill.py ROOT --check` current.
3. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
4. Create `ALT-SELECT-alt-b020` (status waiting-hadi) if none exists.
5. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B020&alt=alt-b020:b&full=1

src: jobs/ctx/5416.md; jobs/ctx/5144.md TX-B020 verdict/review; context/B020.md ## TX;
playbooks/ALT.md; hadi-chat 2026-12-11 21:10 TX + 21:29 ALT-ADD.
