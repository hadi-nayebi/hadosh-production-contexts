---
id: N-493
row: CTX-W-B015
beat: B015
kind: W
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:49 EST"
attempts: 1
report: JOB-ctx-w-b015-n493.md
reviewer: ravi
effective: pending-review
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:46"
end: "17:49"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-493 W B015 observe (read-only text/grep, no code run, json_writes=0)

ARC: ARC-2 1D, as sourced in N-454 from HADI_ARC v1.1 (iterating, conflicts OPEN); 13-arrow n/a pre-local-space. Not a GAP.

Preflight: PASS (primary present). Read as text: `assets-intake/oned/transcript.txt` B015 lines, `oned/direction/arithmetic-first/{shot,alignment,verification,voice-recipe,checkpoint}.json`, `oned/AGENTS.md`, sz-jobs `plans/context/B015.md`, and CODE N-454 for dedup. Prior W coverage was token-only (per N-454: N-227 + token job). Dedup vs N-454's three claims (strict Ravi clip/descriptor, copy-vs-live timing, draft metadata/unratified second sentence): none repeated, 0 duplicates. Beat PDF `beat-pdfs/Beat-15-The-Arithmetic-Came-First.pdf` located, not opened this pass.

## Claims (max 3)

1. **Primary carries three clocks; mixing them misplaces every cue by ~0.63s.** shot.json events run 70.70–78.14 on the preceding edition (start 70.7, end 79.4) and explicitly warns: "originalDirectionTimes … uses the preceding edition. Read timeline.json, the current spoken alignment and the leading page of this beat PDF for the playback clock"; its own currentEditionClock is 71.333–80.033 (+0.633s), and alignment.json film times start "We" at 71.493. Any PLAN cue sheet copying shot event times (anything stone 71.42, place name 72.92, compare spans 75.18, withdraw word layer 76.74, hold bare scale 78.14) without the +0.633 re-anchor lands each gesture ~0.63s early against the spoken words. — src: oned/direction/arithmetic-first/shot.json, alignment.json
2. **Word-layer withdrawal is timed to the second clause, not the claim — that ordering is the teaching device and must survive rebuild.** Re-anchored: "Withdraw the word layer" 76.74+0.633=77.37, exactly at "before" (alignment 77.373), after "The arithmetic relationship was there" (75.81–77.33) is spoken with words still visible; "Hold the bare scale" 78.77 falls inside "on the line". So the picture proves the sentence in sequence: relationship asserted over labelled line, words removed on "before we put a single word", bare numerals held for the landing. Withdrawing at sentence start (a plausible simplification) would destroy the evidence-then-removal logic; oned/AGENTS.md likewise requires comparing bare ruler/numerals in final frame to checkpoint when teaching relies on removing words. Player/frame check on live build required; not verified here. — src: shot.json events + alignment.json word times; oned/AGENTS.md
3. **Primary verification does not transfer to Ravi-only.** verification.json (8.7s, 261 frames, holdAfterSpeech 0.98s, minimumSpokenMarginDb 19.9, phoneMeanErrorMax 4.263) and voice-recipe.json (speaker "Established authorized Hadi voice", Chatterbox seed 8115, cfg 0.38, exaggeration 0.51, pauseEdit [4.0,-0.34], delivery "Attach twice to the number assigned to the word. Let the inference follow.") describe the Hadi-voice edition. Its sync/margin numbers and the −0.34s pause edit are properties of that take; a Ravi take needs its own alignment, pause measurement at the sentence join (alignment gap eight.→The is 74.893→75.713 = 0.82s in this edition), and mix check before any PASS. One non-Ravi clip = hard FAIL in Ravi-only mode. — src: arithmetic-first/verification.json, voice-recipe.json, alignment.json

## Assessment

- claims: 3; sourced_items: 3; duplicates: 0; gaps_closed: 0; decision_changed: 0
- defects: 0 new in primary itself; hazards flagged are clock-mixing and verification-transfer
- plan_ready: no — B015.md plan_ready: no (sources_read: 0, gaps_open: 2), live fragment/player not checked. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-493,B015,W,17:46,17:49,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,oned arithmetic-first primary (Hadi-voice edition)`
