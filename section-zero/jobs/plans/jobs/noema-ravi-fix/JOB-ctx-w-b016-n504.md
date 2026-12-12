---
id: N-504
beat: B016
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:48 EST"
branch: muse/sz-jobs
---

# N-504 W B016 post-sync recheck (read-only text/grep, no code run)

Primary preflight: PASS — `~/workspace/section-zero/assets-intake/oned/` present (transcript.txt, timeline.json, README.md, direction/size-order/final-1d.txt, assets/size-order/) + sz-jobs `plans/context/B016.md` (stub, plan_ready:no, sets up B017 era problem). No SKIP. Dedup vs JOB-ctx-w-b016-n436 (word clock/gaps, phrase-bound actions/baseline, Hadi verification non-transfer): claims below avoid all three. ARC: no ARC tag sourced in primary or B016.md — none assigned. gaps_closed: 0, plan_ready: no, reviewer ravi pending-review, never self-reviewed.

3 load-bearing claims, 0 duplicates:
1. **Station x is a triple registration, not just slip position.** README.md:81: "size-station-canoe, size-station-yacht and size-station-galleon own each illustrated slip. Their x positions also register their sockets and the moving brass index under ordinal-guide" and "Each illustration remains separate from its word stone, carrier and shadow"; timeline.json confirms ordinal-guide as base for all three stations. Decision: any PLAN moving a station must move socket+index registration with it and keep illustration/stone/carrier/shadow as separate layers — nudging the picture alone silently misregisters index stops.
2. **Voice and score are separate assets — Ravi swap touches voice only.** assets/size-order/ holds exactly 7 files (brass-index.png, guide-shadow.png, index-shadow.png, maple-guide.webp, score-16.wav, station-stop.png, voice-16.wav), registered timeline.json:3368-3386; timeline audio: voice-16 (asset size-voice) 80.033–87.433 vs score-16 (size-score) 80.033–88.233, full beat. Decision: replace voice-16 with Ravi take only (primary voice reuse = Ravi-only hard FAIL), retain score-16 across the whole beat incl. post-speech tail; do not re-render music to fit a shorter Ravi take.
3. **B016 states order only — no numbers may reappear.** Approved script direction/size-order/final-1d.txt (README.md:73 finalized through Beat 20) = transcript.txt:31 = timeline beat-16 sentence, verbatim: "Maybe we could choose the numbers more carefully. Suppose we put these three vessels in order by size. Now farther right means larger." No numeric values are spoken (contrast Beat 9's 2/4/8 in final-1d.txt), and B016.md: TEACHES C016-020-1, SETS UP B017 era problem. Decision: guide/stations stay unnumbered and purely ordinal; printing 2/4/8 or any scale values would contradict the spoken pivot and pre-empt B017's era conflict.

Gaps open: placed Ravi take onsets, live fragment/player verification (carried from N-436, not closed here). plan_ready: no.

STATS: `N-504,B016,W,done-unreviewed,claims:3,duplicates:0,gaps_closed:0,plan_ready:no,effective:pending-review,reviewer:ravi,json_writes:0`
