---
id: N-446
beat: B007
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b007-n446.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:38"
end: "17:41"
branch: muse/sz-jobs
plan_ready: no
---

# N-446 B007 CODE observe — sz-jobs B007.md + b006-010.json vs intended/ARC

PREFLIGHT PASS (partial): plain-text read only, no code run: `sz-jobs/section-zero/jobs/plans/context/B007.md` and integrated `b006-010.json` (beat B007 L67-132, signals/cues L5309-5331, ravi-b007 asset L5333-5337, voice-07 L5355-5375). ARC: opening contract — start from words+numbers → reasoning behind the language model, sets up B078+ language-model framing (B007.md CONCEPTS C006-010-2, relies on B001 question); no 13-arrow view expected pre-dimension. Deduped vs N-111 (W: narration text, on-screen labels, numbers-pulse +210ms defect — not repeated).

CLAIMS (3 load-bearing, 0 duplicates):
1. **CODE row's named primary sources do not exist in this checkout; B007.md is concepts-only.** CTX_JOBLIST row 2122 specifies scripts `opening/axes/labels.py, opening/mix.py, opening/pages/render.py, opening/screen/render.py`, but no `opening/` tree and no labels.py/mix.py exist under `sz-jobs/` (only stale stage copies elsewhere). B007.md itself: `sources_read: 0, plan_ready: no — missing: everything except concepts`, one CONCEPTS line. So this audit is JSON-vs-intended only; the script-level CODE check the row promises cannot be done until Ravi syncs `opening/` or re-points the row. src: CTX_JOBLIST.md:2116 (row 2122); B007.md frontmatter+body
2. **Lettering identity contradicts itself across beat fields — Transformer vs LANGUAGE MODELS.** purpose = "Words, numbers and the Transformer", visual.notes = "Warm the existing Transformer lettering", and B008 withdraws "TRANSFORMER and its light"; yet on_screen_text = ["LANGUAGE MODELS","Google"] and title layer why = "LANGUAGE MODELS rises on the back bench on the spoken 'language models'". Narration wording rule (language model, Google-built; rejected "transformers" line per voice why_voice) sides with LANGUAGE MODELS, so purpose/notes/B008-withdrawal are stale labels a rebuild would faithfully reproduce wrong. Also no cue/signal exists for the title rise: file cues are only say-numbers-b007 25.815 and say-four-b010 — the rise timing has no named anchor to verify. src: b006-010.json L72, L83-86, L95-102, L5327-5330; B008 title layer
3. **Placed voice contradicts beat doc fields; Hadi mode silently plays Ravi.** written.narration_source = "final take B007_voice_language-models.wav (Hadi approved)" and audio.voice names that file, but voice-07 asset = ravi-b007 (`assets/audio/voice/placeholder-ravi/B007_ravi.wav`), `voices: {hadi: null, ravi: ravi-b007}` — both modes play the Ravi take because the only Hadi recording says the rejected wording (why_voice, HQ m-muse-012). Ravi-only is safe (zero Hadi), but anyone trusting narration_source/audio.voice audits the wrong clip, and Hadi-mode correctness waits on a clone that B007.md never lists as a gap. Voice span 23.565-33.325 also starts 0.335s before beat start 23.9. src: b006-010.json L88, L124-131, L5333-5337, L5355-5375

GAPS: opening/ scripts unsynced; Transformer/LANGUAGE MODELS label ruling; title-rise cue anchor; Hadi clone of ticked wording; B007.md everything except concepts. gaps_closed=0, decision_changed=0, plan_ready=no. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-446,B007,CODE,17:38,17:41,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,2122`
