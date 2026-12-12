# ALT-ADD-B024 — ready-to-land bundle (LOCAL PREP, zero GitHub)

One writer lands this on `muse/sz-next` in ONE git-data commit; nobody else writes staging for this row.

## Files (paths are repo-relative on sz-next)
- `system/scenes/section-zero/alt-b024.json` — variants group `alt-b024`, fork B024 (film 146.745), rejoin B025 (152.645), default `a` (OLD, inline), option `b` = NEW, `decided: null`, picture `own`, length 7.53 s (0.25 lead + 7.08 take + 0.20 tail).
- `assets/audio/voice/alt/B024-b_ravi.wav` — Ravi TTS draft (never fal/clone), 48 kHz mono 24-bit, sha256 5f1a3a6ca1c68aef6fa0ee66f3dcd017f66b29fa7c9e7fc933af811dc14d2fc2
- `assets/alt/captions/B024-b_caption.png` — version B card, sha256 d29e7ca29efd3ffd9dc247fe545bc6d21a38589e02a8fc11d37b7f9cbd934302
- `assets/alt/captions/B024-a_caption.png` — version A reference card (OLD/default), sha256 4d44b65a99b97449b723930759f257c89165b46f54fb40aa55a1bfc8892b9650

## Landing steps for the one writer
1. Re-read sz-next head; verify fork/rejoin times against the live root (B024 start / B025 start) and adjust `fork`/`rejoin` in alt-b024.json if the film moved. Verify field names against `system/compiler/v2/VARIANTS.md` on sz-next (local prep followed plans/playbooks/ALT.md shape; local checkout predates variants).
2. Add root includes: `"variants": {"$include": [..., "system/scenes/section-zero/alt-b024.json"]}` and the matching `assets.$include` entry, per VARIANTS.md.
3. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors; `tools/music_fill.py ROOT --check` current.
4. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
5. ONE git-data commit to muse/sz-next (parent = head, force:false; 422 = rebuild on new head). Never live.
6. Create `ALT-SELECT-alt-b024` (status waiting-hadi) if none exists.
7. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B024&alt=alt-b024:b&full=1

## Lines
- OLD (a, inline, default): "What about a yacht? Picture one with a modern design, about as big as the galleon. Where would it go?" — 26 syl / 6.2 s = 4.19 syl/s (below band, TX-B024).
- NEW (b): "What about a yacht? Picture one with a modern design, about as big as the galleon. Where would it go on the plane?" — verbatim in TTS input, caption and narration.
- Syllable recount NEW = 29: What1 a-bout2 a1 yacht1 (5) + Pic-ture2 one1 with1 a1 mod-ern2 de-sign2 a-bout2 as1 big1 as1 the1 gal-leon2 (17) + Where1 would1 it1 go1 on1 the1 plane1 (7) = 29. (galleon counted 2, as final_script OLD 26.)
- Pace measured on final wav, 10 ms level scan −35 dB: speech segments 0.09–0.99, 1.38–3.86, 4.02–5.01, 5.57–6.96 = 5.76 s speech; 29/5.76 = 5.04 syl/s, in band 4.8–5.4. TTS speed 97 (speed 100 measured 5.45, rejected); never time-stretched. Trim speech −0.2/+0.15 s (clamped at 0), gain +1.47 dB → speech RMS −19.5 dBFS target, peak −2.0 dBFS.
- Runtime: default-only +0 s (OLD stays inline/default); option b length 7.53 s vs inline span 5.90 s = +1.63 s only if selected/sequenced, not now.

Correction 22:40 EST: alt-b024.json rewritten to the landed alt-b040 schema (variants as object keyed by group id, beats written.narration/visual.layers/audio.voice, nodes box/time, audio time/voices.previous, asset ids alt-b024-b-voice / alt-b024-b-cap). No second jobcommit (ONE enqueue already made); writer reads this local bundle.
