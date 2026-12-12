---
id: N-433
row: CTX-W-B012
beat: B012
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:38 EST"
attempts: 1
report: JOB-ctx-w-b012-n433.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:35"
end: "17:38"
branch: muse/sz-jobs
plan_ready: no
---

# N-433 W B012 primary preflight (read-only text, no code run, SKIP-if-absent honoured)

ARC: ARC-2 1D (one number, flat stickers, beats ?–B020), src: hadi-chat 2026-12-11 16:35 ARC-2 via `plans/context/HADI_ARC_20261211-1635.md`; 13-arrow rule src: hadi-chat 2026-12-11 16:47 ARC-13ARROW (local-space views only — see claim 3, do not force it here).

Primary preflight: REACHABLE, so no SKIP. Read as plain text only: `section-zero/assets-intake/oned/direction/numbers-only/shot.json`, `alignment.json`, `voice-recipe.json`, `oned/AGENTS.md`, ARC file above, and prior `loop-1658/JOB-ctx-w-b012-n224.md` for duplicate control. No code run, no JSON writes, no self-review.

3 load-bearing claims, 0 duplicates vs N-224 (which covered narration/clock editions, label-removal action, identification→meaning hinge — none restated below):
1. **Ravi-only trap: primary voice/alignment are Hadi, not Ravi.** `voice-recipe.json` speaker: "Established authorized Hadi voice", endpoint fal-ai/chatterbox, seed 8112, delivery "Turn from looking up an identity to asking about meanings. Leave the question open." Therefore `alignment.json` word times (But 51.093333 … words? filmEnd 55.713333) are Hadi-take timing and must NOT be carried into a Ravi-only build as if they were Ravi onsets. A `assets/B012_ravi.wav` file is listed in ravi-fix, but read-only text cannot verify its voice identity or duration — in Ravi-only mode one non-Ravi clip is a hard FAIL, so identity must be audited by listening/player, not assumed from the filename.
2. **Scan cues are relative, and their absolute anchors are stale.** `shot.json` cues: bare-scan-2/4/8 = ["bare-tell", 0 / 0.24 / 0.72], but bare-tell absolute 53.36 sits on the old clock (time [50.3, 55.9]) while alignment puts "tell" at 53.993333 on the current clock (currentEditionClock 50.933333–56.533333, 168 frames). Decision: preserve only the +0/+0.24/+0.72 relative scan offsets, re-anchored to the placed Ravi take's actual "tell" onset; copying 53.36 (or the Hadi alignment) would fire the grazing-light scan ~0.63s early against the voice.
3. **ARC-2 scope + beat-shape preflight passes; 13 arrows would be fake here.** B012 shows exactly three etched numbers remaining (shot.json action) inside ARC-2 1D; the 13-arrow rule governs local-space arrow views (ARC-5/11, 2D→3D maps ending at 13), not this 1D numbers-alone beat — adding 13 arrows/labels here would contradict the teaching point (bare numbers only). Shape: 168 frames = 5.6s, 2 complete sentences, inside the oned AGENTS.md 5–10s one-teaching-point rule, ends on a sentence boundary.

Gaps (OPEN, not worker-resolved): Ravi B012 clip identity/duration/onsets unverified by ear; live b011-015 fragment ids/times still unconfirmed (carried from N-224); plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-433,B012,W,17:35,17:38,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
