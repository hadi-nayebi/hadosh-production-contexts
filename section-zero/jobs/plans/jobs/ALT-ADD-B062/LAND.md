# ALT-ADD-B062 (row 5264) — ready-to-land bundle (LOCAL PREP, hub read, zero GitHub)

One writer lands this on `muse/sz-next` in ONE git-data commit; nobody else writes staging for this row. Nothing here was pushed; no GitHub calls were made.

## Files (paths are repo-relative on sz-next; bundle root = plans/jobs/ALT-ADD-B062/)
- `system/scenes/section-zero/alt-b062.json` — variants group `alt-b062`, fork B062 (406.333), rejoin B063 (414.233), default `a` (OLD, inline), option `b` = NEW, `decided: null`, picture `own`, length 7.13 s (0.25 lead + 6.68 take + 0.20 tail; inline span 7.90 s). sha256 b52ac6fdcf9fb9e7ccbeeac8b97e87f963f6c1f67700f4861a99433ff256c672
- `assets/audio/voice/alt/B062-b_ravi.wav` — Ravi TTS draft (never fal/clone), 48 kHz mono 24-bit, 6.680 s, sha256 97aff5abaeb647acb250113689000564c7a9dcd5e631c4f0501f6d70e601c498 (raw take beside bundle root: B062-b_ravi_raw108.wav, provenance only, do not land)
- `assets/alt/captions/B062-b_caption.png` — version B card, sha256 c20619a85ec269080da7a6e6fc7775b5363640f62f83f677b121811f1e63dfc4
- `assets/alt/captions/B062-a_caption.png` — version A reference card (OLD/default), sha256 a654e047ca1625142baf0b66dcbcb12ef00eb875b69924301ad55db678911c0d

## Landing steps for the one writer
1. Re-read sz-next head; verify fork/rejoin against staging beats B062/B063 starts and adjust `fork`/`rejoin` if the film moved (prep values from plans/observe/cut_times.json [62,406.333,414.233] + context/B063.md ## CLOCK, which refutes PLN planned 430.69/438.6; context/B062.md ## CLOCK conflict Δ24.4 s unresolved locally). Verify field names against `system/compiler/v2/VARIANTS.md` on sz-next (prep followed plans/playbooks/ALT.md shape + ALT-ADD-B026/B028 bundles; local checkout predates variants).
2. Add root includes: `"variants": {"$include": [..., "system/scenes/section-zero/alt-b062.json"]}` and the matching `assets.$include` entry, per VARIANTS.md.
3. `tools/validate_scene.py ROOT --no-smooth` → SUMMARY 0 errors; `tools/music_fill.py ROOT --check` current. Report both runtime numbers (default-only unchanged +0 s; ALT-SEQUENCE-in-full unchanged — this group is not sequenced, no RUNTIME_BUDGET ledger row).
4. Identity: default frames before vs after equal at fork−1, fork+1, rejoin+1, 300 s.
5. ONE git-data commit to muse/sz-next (parent = head, force:false; 422 = rebuild on new head). Never live.
6. Create `ALT-SELECT-alt-b062` (status waiting-hadi) if none exists.
7. Ear/ASR check take words == NEW; loudness: speech RMS −22.09 dBFS (peak cap −2.00 binds before ≈−19.5 target) — raise clip gain if the check wants it, do not re-limit/re-stretch.
8. Staging link: https://hadi-nayebi.github.io/section-zero/?branch=muse/sz-next&t=B062&alt=alt-b062:b&full=1

## Lines
- OLD (a, inline, default): "Look at the houseboat. That little step from the tip of boatness sets it apart. Where does that direction come from?" — recount 27 syl / 6.6 s speech = 4.09 syl/s (TX row said 28/6.6 = 4.24; both below band 4.8–5.4).
- NEW (b): "Look at the houseboat. That little step from the tip of boatness reaches the houseboat. Where does that direction come from?" — verbatim in TTS input, caption and narration; exactly one phrase changed ("sets it apart" → "reaches the houseboat").
- Syllable recount NEW = 28 (TX row said 29; same +1 error both lines, delta still +1): Look1 at1 the1 house-boat2 (5) + That1 lit-tle2 step1 from1 the1 tip1 of1 boat-ness2 reach-es2 the1 house-boat2 (15) + Where1 does1 that1 di-rec-tion3 come1 from1 (8) = 28.
- Pace measured on final wav, 10 ms RMS level-scan −35 dB, pauses ≥0.20 s excluded: speech segments 0.09–0.84, 1.07–4.43, 4.95–6.53 = 5.69 s speech-only; 28/5.69 = 4.92 syl/s, in band 4.8–5.4. Cross-check −40 dB: 5.77 s = 4.85, also in band. TTS speed 108 (100 measured 4.65, 107 measured 4.90 but −40 dB check 4.74 out of band, 110 measured 5.29 — 108 chosen central + robust); never time-stretched. Trim speech −0.2/+0.15 s (clamped at 0), gain +0.95 dB → peak −2.00 dBFS, speech RMS −22.09 dBFS (peak-bound, see step 7).
- Caption: NEW 124 chars held whole over 7.13 s option = 17.4 CPS; phrase onsets rel 0.34 / 1.32 / 5.20 s if chunking later. Card viewed: header version B, text == NEW verbatim.
- Runtime: default-only +0 s (OLD stays inline/default, ALT-ADD costs 0 s of the 20:00 cap until sequenced); option b length 7.13 s vs inline span 7.90 s = −0.77 s only if selected/sequenced, not now.
- src: jobs/ctx/5264.md (from TX-B062 row 5186); context/B062.md ## TX + PICTURE + HADI hadi_doc; context/B063.md ## CLOCK; plans/observe/cut_times.json; plans/playbooks/ALT.md; hadi-chat 2026-12-11 21:10 TX + 21:29 A/B forks + 22:23 fork UI.
