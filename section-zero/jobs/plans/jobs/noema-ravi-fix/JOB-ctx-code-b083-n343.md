---
id: N-343
row: CTX-CODE-B083
beat: B083
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:24 EST"
attempts: 1
report: JOB-ctx-code-b083-n343.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:21"
end: "17:24"
branch: muse/sz-jobs
---

# N-343 CODE B083 observe (read-only text, no code run)

ARC intended: ARC-10 sphere handing to ARC-12 language space — hinge/question beat only: same boat idea, word not yet changed; English/barco reveal is B084 and must not leak. Src: `sz-jobs/.../plans/context/B083.md` narration + LANG direction; final_script B083 start 594.26 dur 7.0 (cut); N-280 ARC tag.

Preflight: PASS for text only — B083.md and both sz-jobs `b083-086a.json` copies read as text. FAIL for picture: neither copy contains a render tree (below), so no frame/label claim is verified. No code/player run.

3 load-bearing claims, 0 duplicates vs B083.md/N-280:
1. **sz-jobs JSON has no picture at all, and contradicts JOBS/B083.md on liveness.** Both copies (`J0118-values-merge/work128/sc/section-zero/b083-086a.json`, `J0125-p086v082/frag_new/b083-086a.json`) have `"nodes": {}, "signals": {}, "cues": {}, "tracks": {}` — only beats/assets/audio_runs. Yet `jobs/JOBS.md` J0187 says B083–B086a build live (f346cc4) and J0227/J0233 safe-area fixes merged live v84, while B083.md STABLE says "Not in the live video… Nothing stable yet" and frontmatter `gaps_open: 0` despite gaps[0..2]. Decision: this JSON cannot be planned, audited, or integrated from; sync the live b083-086a fragment into sz-jobs and fix B083.md STABLE/gaps_open before PLAN trusts either.
2. **Three clocks disagree by seconds; no word cues exist to re-anchor.** J0118 copy: B083 589.345–595.705, voice 589.445–595.205. J0125 copy: B083 582.798–589.158, voice 582.898–588.658 (6.547s earlier). final_script: start 594.26, dur 7.0, speech 5.9 — neither copy matches, and beat dur 6.36 = 5.76 line + 0.60 gap in both. `cues: {}` means no boat/change-the-word/same-idea onsets, so any pulse/highlight keyed from these files is unanchored. Decision: name one authoritative clock (live root), re-place voice, and add measured Ravi onsets before any B083 visual keying; do not average the copies.
3. **Metadata would fail a label/voice audit even if nodes existed.** `written.on_screen_text: []` with note "not frame-verified; other labels not inventoried", `purpose`/`status` still "draft: needs Hadi", open Hadi #27/#29, visual.notes describing English fan shrinking + "first twelve-language reveal at about 9:03.6" inside the question beat (leaks B084's reveal in the spec text), and audio is Ravi TTS placeholder (`placeholder-ravi/B083_voice.wav`, gain 0.861) with a Hadi take noted as existing — RAVI-ONLY-safe only while placeholder stays Ravi and Hadi variant (P063) is never selected. No music/sfx track despite beat music note. Decision: inventory on-screen labels, resolve #27/#29, rewrite visual.notes to question-hold only, and lock voice_mode=ravi explicitly in root before verify.

Gaps: live fragment sync, authoritative clock, measured onsets, player frames, label inventory, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-343,B083,CODE,17:21,17:24,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
