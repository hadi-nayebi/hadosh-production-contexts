# ALT-ADD-B034 — ready-to-land bundle (LOCAL PREP, zero GitHub)

One writer lands this on `muse/sz-next` in ONE git-data commit; nobody else writes staging for this row.

## Files (paths are repo-relative on sz-next)
- `system/scenes/section-zero/alt-b034.json` — variants group `alt-b034`, fork B034 (film 235.15), rejoin B035 (242.45), default `a` (OLD, inline), option `b` = NEW, `decided: null`, picture `own`, length 7.48 s (0.25 lead + 7.03 take + 0.20 tail).
- `assets/audio/voice/alt/B034-b_ravi.wav` — Ravi TTS draft (never fal/clone), 48 kHz mono 24-bit, sha256 a95726b19f8ee4cb77fecca50f56f4aef37c5e7b5cbcb7222b5ad515d8aa287e
- `assets/alt/captions/B034-b_caption.png` — version B card, sha256 92dad0cc9d85de302521a42a334dea17bbea76790b7036d3324925833af16a7a
- `assets/alt/captions/B034-a_caption.png` — version A reference card (OLD/default), sha256 8264fcb80951332d97ca693894ca37f13b1dc96e75a0501e5cb19a367fe1914f

## Landing steps for the one writer
1. Re-read sz-next head; verify fork/rejoin times against the live root (B034 start / B035 start) and adjust `fork`/`rejoin` in alt-b034.json if the film moved. Verify field names against `system/compiler/v2/VARIANTS.md` on sz-next (local prep followed plans/playbooks/ALT.md shape; local checkout predates variants).
2. Add root includes: `"variants": {"$include": [..., "system/scenes/section-zero/alt-b034.json"]}` and the matching `assets.$include` entry, per VARIANTS.md.
3. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors; `tools/music_fill.py ROOT --check` current.
4. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
5. ONE git-data commit to muse/sz-next (parent = head, force:false; 422 = rebuild on new head). Never live.
6. Create `ALT-SELECT-alt-b034` (status waiting-hadi) if none exists.
7. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B034&alt=alt-b034:b&full=1

## Lines
- OLD (a, inline, default): "Look at houseboat and speedboat. Their arrows point almost the same way. Which one would you expect to move faster?" — final_script 27 syl / 6.4 s = 4.22 syl/s (below band); recount 26 syl (see below) = 4.06 syl/s, below band either way.
- NEW (b): "Look at houseboat and speedboat: their arrows point almost the same way. Which would you expect to move faster?" — verbatim in TTS input, caption and narration.
- Syllable recount NEW = 25: Look1 at1 house-boat2 and1 speed-boat2 (7) + their1 ar-rows2 point1 al-most2 the1 same1 way1 (9) + Which1 would1 you1 ex-pect2 to1 move1 fast-er2 (9) = 25. OLD recount = 26 (NEW + one1); final_script says 27, +1 unexplained, flagged not hidden.
- Pace measured on final wav, 10 ms level scan −35 dB, gaps ≤0.15 s bridged: speech segments 0.06–0.33, 0.53–1.76, 2.03–2.74, 2.90–3.07, 3.29–4.19, 4.89–6.31, 6.51–6.88 = 5.07 s speech; 25/5.07 = 4.93 syl/s, in band 4.8–5.4. TTS speed 100 (speed 103 measured 4.82, low edge, rejected); never time-stretched. Trim speech −0.2/+0.15 s (clamped at 0), gain +0.2 dB (peak-limited) → speech RMS −20.0 dBFS, peak −2.0 dBFS.
- Runtime: default-only +0 s (OLD stays inline/default); option b length 7.48 s vs inline span 7.30 s = +0.18 s only if selected/sequenced, not now. Speech freed vs OLD 6.4→5.07 s, but TTS pauses (0.70 s before "Which") eat the prediction hold; writer/Hadi may trim that pause at ALT-SELECT.
