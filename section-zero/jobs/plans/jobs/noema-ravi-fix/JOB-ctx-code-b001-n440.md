---
id: N-440
row: CTX-CODE-B001
beat: B001
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:39 EST"
attempts: 1
report: JOB-ctx-code-b001-n440.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:36"
end: "17:39"
branch: muse/sz-jobs
---

# N-440 CODE B001 observe — entrances/voice depend on root, metadata stale vs approved lock (read-only text, no code run)

ARC intended: opening hook of U01 — pose words→numbers-without-losing-meaning, set up 1D/2D/3D→computer ladder; no dimension arrows yet (pre-computer). Src: sz-jobs `jobs/plans/context/B001.md` story/visual. Preflight PASS: B001.md + integrated fragment `hidden_files/ravi-fix/integrated/section-zero/b001-005.json` (beats B001 0–5.267, nodes/signals/assets/audio_runs) both read as text; nothing executed/rendered.

3 load-bearing claims, 0 duplicates vs B001.md (incl. its STD pacing/clutter rows, not re-claimed):
1. **Bounce entrances have no cue definitions in the fragment.** `signals.words-bounce.at="words-land"`, `numbers-bounce.at="numbers-land"` (gravity 2400, ratio 0.3, hops 2), but fragment `cues:{}` and `tracks:{}`; text search finds the two cue names only at those signal refs. WORDS/NUMBERS landing sync to spoken "words"/"numbers" therefore depends entirely on root-scene cue definitions — unverified here. Decision: root cue audit is a CODE gate for B001; fragment alone cannot prove entrances fire on-word.
2. **Ravi-only safety is root-dependent, fragment default is Hadi voice.** `audio_runs.voice-01` has `asset:"voice-01"`, time 0–4.895, `voices:{hadi:"voice-01", ravi:"ravi-b001"}`; fragment `assets` registers only `ravi-b001..b006` (ravi-b001 = Ravi TTS placeholder, 4.908s), no `voice-01` asset entry. If root voice-mode switch/registry fails or is absent, B001 plays non-Ravi (hard FAIL in Ravi-only) or nothing. Decision: verify root selects ravi-b001 in Ravi-only and registers voice-01 in Hadi mode; do not infer from fragment.
3. **Beat metadata contradicts the approved lock — stale, do not reopen picture.** JSON B001 `purpose`/`on_screen_text_note` say "draft: needs Hadi… not frame-verified", `status` "awaiting Hadi review… Open: drop MEAN — close after Hadi agrees", while B001.md hadi_direction records beats 001–010 approved/done, stop spending effort. Also `visual.notes` "dictionary opens in same shot" is implemented (`nodes.dictionary` sequence time 0–23.3333, frames book1→book30 from 1.727), so note is not a gap. Decision: CODE work on B001 is metadata/status cleanup + root cue/voice verification only, not re-authoring the approved opening.

Gaps: root cues words-land/numbers-land + root voice_mode/asset registry unverified, frame/player check not done (read-only), C cut-keys + film/cut offset still open in B001.md, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-440,B001,CODE,17:36,17:39,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
