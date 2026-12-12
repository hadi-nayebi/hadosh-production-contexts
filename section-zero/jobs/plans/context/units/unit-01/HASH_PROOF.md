# Unit 1 — hash proof: groundtruth scene (work/alt-wt) vs live (2026-12-12 ~15:10 EST)

Live branch muse/section-zero-polish, read with gh.py (3 calls: 2 directory listings, 1 file).
- Fragment section-zero/b001-005.json: local blob 31f27caba5193aece87a165bed7234b8fe78c424 = live 31f27caba5193aece87a165bed7234b8fe78c424 → IDENTICAL.
- Fragment section-zero/b006-010.json: local blob f67dce6172ba261ed4dd6797a295e1adca7d6925 = live f67dce6172ba261ed4dd6797a295e1adca7d6925 → IDENTICAL.
- Root section-zero-b001-035.final.json: local 22b76bc8… ≠ live b751a3f0… (local root is the staging root, which runs past B039).
  Structural diff: identical for cameras, cues, signals, tracks, grade, warps, story, set, objective, voice_modes;
  beats include entries 1–8, audio entries 1–8, asset includes 1–8, units 1–3, root children 1–4 and root tracks all identical.
  Differences only in: _readme text, units 4+ (B039+), music edits from 240.05 s on, variants (staging only), beats/audio/root children past B039, duration.
  None of these touch 0–40.09 s.
Verdict: PROVEN — the scene that produced groundtruth/v1 equals live for Unit 1 (B001–B008, 0–40.09 s).

B007 wording on live: the B007 narration (b006-010.json, identical blob) is Hadi's revert "…the language model that researchers at Google built."
The old wording "…built on the transformer that researchers at Google introduced." survives on live (and staging) only in /assets/voice-07-take/note (the note on the old Codex take, not played). Logged in plans/jobs/ctx/7004.md.
