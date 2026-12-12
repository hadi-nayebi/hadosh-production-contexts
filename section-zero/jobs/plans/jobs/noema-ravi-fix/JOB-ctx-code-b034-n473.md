---
id: N-473
beat: B034
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
arc: ARC-3→4 hinge
claims: 3
duplicates: 0
gaps_closed: 0
owner: noema
branch: muse/sz-jobs
---
# N-473 CODE B034 observe (ARC-3→4 hinge, src: hadi-chat 2026-12-11 16:35 ARC-3/ARC-4 via N-234)

Preflight PASS (read-only text/grep, no code run): sz-jobs `plans/context/B034.md` + integrated `b031-035.json` B034 block (219.745–227.045) + voice/signal nodes; dedup vs W N-251 and ARC-tag N-234. Caveat: integrated copy not proven live head; Ravi to confirm. Never self-reviewed.

## 3 load-bearing claims, 0 duplicates
1. **Glaze pre-empts narration (in B033 tail):** `chip-houseboat-teal` opacity 0→1.0 over 218.0–218.4 and `chip-speedboat-amber` 218.6→1.0 by 219.2; `ray-houseboat-teal` starts 218.467, `ray-speedboat-amber` 219.3 — all before B034 start 219.745, voice-034 219.883, and say-houseboat cue 220.238 / say-speedboat 221.073. Pair is fully glazed ~1.5–1.9s before being named, contradicting brighten-on-naming; pulses then fire on already-glazed chips. Retime to cues or document lead-in; frame-check 217.9–221.2. (Angles 40.314° vs 46.804°, Δ6.49°, do support "almost the same way".)
2. **Ravi-only not strict:** voice-034 `asset: "line-b034"`, `voices.hadi: "line-b034"`, ravi only as alternate `ravi-b034`; no `voice_mode` anywhere in fragment. Fallback to Hadi = hard FAIL in Ravi-only mode; root selector must be confirmed, no conditional pass. Beat `audio.voice` also names generic `B034_houseboat-and-speedboat.wav`, identity unstated.
3. **Doc/clock stale, purpose draft:** B034.md sources_read=0, gaps_open=3, "live fragment not opened", no CLOCK row; final_script start 235.15 (per N-251) vs JSON 219.745, Δ15.405s unexplained. JSON purpose/on_screen_text still "draft: needs Hadi" despite status built/awaiting Hadi review; base chips (chip-houseboat 196.267–1e9, same box as teal overlay) never end, so overlay stacking/double-draw must be player-verified.

gaps_closed=0, plan_ready=no, reviewer=ravi pending-review.

STATS: `N-473,B034,CODE,17:44,17:47,3,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b031-035.json copy (live head unproven)`
