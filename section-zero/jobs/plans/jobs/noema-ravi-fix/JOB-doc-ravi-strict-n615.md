---
id: N-615
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:10 EST"
branch: muse/sz-jobs
---
# N-615 DOC audit: Ravi-only strict-list verification recheck — B007/B015/B106 (read-only grep JOB*.md, no project code run)

ARC-tag: pipeline-integrity / Ravi-only zero rule (zero Hadi clone, zero any other voice; one non-Ravi clip = hard FAIL). Dedup: grep `strict list|strict-list` over JOB*.md hits only JOB-v5-strict-captions.md; no prior B007/B015/B106 cross-beat recheck — 0 duplicates, origin claims cited not re-claimed as new.

## Claims (3, 0 duplicates)
1. **B007 + B015 are clip-strict on text evidence, but their beat descriptors audit as non-Ravi — list checkers keying on descriptors will false-FAIL/false-pass.** B007 (N-446 claim 3): voice-07 `asset=ravi-b007`, `voices:{hadi:null, ravi:ravi-b007}`, yet `written.narration_source`/`audio.voice` name the Hadi file `B007_voice_language-models.wav` (rejected wording, HQ m-muse-012); both modes play Ravi. B015 (N-454 claim 1; corroborated N-452): voice-15 `asset:"ravi-b015"`, `voices:{hadi:null, ravi:"ravi-b015", previous:null}` + sha256 — the fragment's only strict clip — yet `beats[B015].audio.voice` still reads `assets/opening/assets/arithmetic-first/voice-15.wav`, a path no audio_run plays. Strict-list verification must read audio_runs `asset`+`voices`, never beat descriptors; descriptors need aligning by Ravi/PLAN (not done here).
2. **B106 is clip-strict on text only; primary + player evidence absent, and a named Hadi take sits adjacent as a swap hazard.** N-366 claim 1: B106 795.957–801.237, voice-b106 796.057–800.737, `voices:{hadi:null, ravi:"ravi-b106"}` despite Hadi take `grounded/takes/voice92.wav` existing — never swap voice92 in Ravi-only mode. But N-599 gaps: B106 absent from computer primary (beats 45–76), `grounded/` voice80–93 + `continuity/` still absent from assets-intake, placed Ravi onsets unmeasured; N-366 claim 2: picture subtrees empty (`nodes:{} signals:{} cues:{} tracks:{}`). So B106 strictness rests on a placeholder-TTS fragment entry, unverified against primary or in player.
3. **Verdict: 3/3 clip-strict (text), 0/3 live-verified — strict list as a whole still cannot PASS.** Definition (JOB-CONTEXT-ChatGPT-established.md:45,57): all Ravi, ZERO clone/other/unknown, root `order=[ravi]` strict fail-closed, validator non-Ravi=0, listen start-to-end. Evidence gaps: (a) root strict `order:["ravi"], strict:true` is proven only on the integrated copy (JOB-VERIFY-ravi-zero.md:30), with line 39 explicitly FAIL/open — strict patch+takes not yet live, no listen mix; (b) B015's neighbours B011–B014 default `asset` to Hadi takes with Ravi as alternate (N-454), so any fallback/default player path = hard FAIL regardless of these three; (c) B007/B015/B106 sources are copies/fragments, live head not on host. Ravi action: confirm root strict on live head, make B011–B014 strict like B015 (or prove forced ravi selection), align B007/B015 descriptors, then validator + full listen. Until then: pending-review, plan_ready=no, gaps_closed=0, never self-reviewed.

STATS: `N-615,ALL,DOC,18:08,18:10,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
