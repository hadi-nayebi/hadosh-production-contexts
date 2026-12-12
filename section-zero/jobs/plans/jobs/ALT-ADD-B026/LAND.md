# ALT-ADD-B026 (row 5418) — ready-to-land bundle (LOCAL PREP, hub read, zero GitHub)

One writer lands this on `muse/sz-next` in ONE git-data commit; nobody else writes staging for this row. Nothing here was pushed; no GitHub calls were made.

## Files (paths are repo-relative on sz-next; bundle root = plans/jobs/ALT-ADD-B026/)
- `system/scenes/section-zero/alt-b026.json` — variants group `alt-b026`, fork B026 (film 160.112, local fragment b026-030.json), rejoin B027 (167.212), default `a` (OLD, inline), option `b` = NEW, `decided: null`, picture `own`, length 6.70 s (0.25 lead + 6.25 take + 0.20 tail).
- `assets/audio/voice/alt/B026-b_ravi.wav` — Ravi TTS draft (never fal/clone), 48 kHz mono 24-bit, 6.25 s, sha256 a7b732f32a54f1836a2956656f74fd1b196d7cac5b8c346d90255b09c8e01506
- `assets/alt/captions/B026-b_caption.png` — version B card, sha256 157cd1f9dbdec91a342f2fdf9581714d1fa6cdea21ca0dd5cd26b3ed12f1f067
- `assets/alt/captions/B026-a_caption.png` — version A reference card (OLD/default), sha256 0ce25e359cca3d8171483a3bf69c8d66bc05e084a5c3ef77e895db9ea27ee330

## Landing steps for the one writer
1. Re-read sz-next head; verify fork/rejoin against staging beats B026/B027 starts and adjust `fork`/`rejoin` if the film moved. Verify field names against `system/compiler/v2/VARIANTS.md` on sz-next (local prep followed plans/playbooks/ALT.md shape + the ALT-ADD-B022 bundle; local checkout predates variants).
2. Add root includes: `"variants": {"$include": [..., "system/scenes/section-zero/alt-b026.json"]}` and the matching `assets.$include` entry, per VARIANTS.md.
3. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors; `tools/music_fill.py ROOT --check` current. Report both runtime numbers (default-only unchanged; ALT-SEQUENCE-in-full unchanged — this group is not sequenced).
4. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
5. ONE git-data commit to muse/sz-next (parent = head, force:false; 422 = rebuild on new head). Never live.
6. Create `ALT-SELECT-alt-b026` (status waiting-hadi) if none exists.
7. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B026&alt=alt-b026:b&full=1

## Lines
- OLD (a, inline, default): "On the line, we could arrange these boats by size. On the plane, we can see how they compare both size and history." — 27 syl / 5.9 s = 4.58 syl/s (below band, TX-B026).
- NEW (b): "On the line, we could arrange these boats by size. On the plane, we can see how they compare in both size and history." — verbatim in TTS input, caption and narration; exactly one word added ("in").
- Syllable recount NEW = 28: On1 the1 line1 we1 could1 ar-range2 these1 boats1 by1 size1 (11) + On1 the1 plane1 we1 can1 see1 how1 they1 com-pare2 in1 both1 size1 and1 his-to-ry3 (17) = 28.
- Pace measured on final wav, 10 ms level scan −35 dB, gaps <0.2 s merged: speech segments 0.11–2.30, 2.88–6.10 = 5.41 s speech; 28/5.41 = 5.18 syl/s, in band 4.8–5.4. TTS speed 125 (speed 100 measured 3.80, 140 measured 5.57 — both rejected); never time-stretched. Trim speech −0.2/+0.15 s (clamped at 0), gain +1.6 dB → speech RMS −19.73 dBFS, peak −2.15 dBFS.
- Runtime: default-only +0 s (OLD stays inline/default); option b length 6.70 s vs inline span 7.10 s = −0.40 s only if selected/sequenced, not now. No RUNTIME_BUDGET ledger row (ALT-ADD costs 0 s until sequenced).
- src: jobs/ctx/5418.md (from TX-B026 row 5150); context/B026.md ## TX (TX-B026 2026-12-11 21:45 EST); plans/playbooks/ALT.md; hadi-chat 2026-12-11 21:10 TX + 21:29 A/B forks.
