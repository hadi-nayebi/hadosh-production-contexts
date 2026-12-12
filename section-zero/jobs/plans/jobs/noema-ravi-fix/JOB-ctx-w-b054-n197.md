---
id: N-197
row: "0054"
beat: B054
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 16:53 EST"
attempts: 2
report: context/B054.md pass:N-197
review:
  reviewer: ravi
  ok: 0
  wrong: 0
  effective: pending-review
  sourced_items: 3
  minutes: 1
start: "16:52"
end: "16:53"
branch: muse/sz-noema-ctx
---
# W B054 primary (N-197) — OBSERVE only, json_writes=0
Preflight PASS: primary now local `~/workspace/section-zero/assets-intake/computer/` (Ravi tarballs N-188). Prior N-118 done-partial (primary absent) superseded on sourcing; not duplicated below (max 3 load-bearing, all new primary facts).

## Load-bearing claims (primary-cited)
1. **Cut identity/timing:** B054 = computer beat **49a**, cut start 46.873s; words: arrowheads 48.458, apart 49.428, From 50.148, closely 51.378, travel 51.938, together 52.268; captions 46.978–50.038 / 50.148–52.988. src: `computer/review-word-timing.json` beat 49a; `computer/Direction-review.srt` cues 14–15; `computer/Direction-section-transcript.txt:13` (0:47). Sentence gap in cut ≈0.72s (apart-end→From) — no >170wpm split needed in primary; placed voice 350.239–356.213 (N-138) is a different clock, do not mix.
2. **Picture intent (decision-changing):** 49a is an *inserted comparison beat*: "spread on the workshop tile now has an explicit relation to the length of the shafts" and "Held the wide arrangement for that comparison **before introducing the name of the mean**." Shot note: "compare the small spread at the tips with the shared distance traveled." src: `computer/polish-ledger.txt:53,55`; `computer/notes.py:50` shot_notes['49a']. ⇒ PLAN decision: hold wide, tips-vs-shaft-length readable; **avg-b055 entering 354.27 inside B054 tail (N-138) contradicts primary** — average must not appear before B055. Still-risk (N-138) is partly intentional hold, but procession (beat 49, notes.py:16) is the motion; frame-diff still owed.
3. **Anchor rule:** returning view's first spoken reference anchors to physical workshop; "Beat 49a recalls the workshop tile." src: `computer/next-session.md:11`. ⇒ "workshop tile" line must read against tile memory, no new labels needed (on_screen_text=[] in code is consistent, not a gap).

## Gaps
Closed: 1 — W primary unread (N-118 blocker) now read, beat mapped 49a with word timings.
Open: player frame-diff still check 350.1–357.0; avg-b055 early-entry fix ruling (integrator); tip-spread px measured in code coords; duplicate void2 stage (N-138).
plan_ready: no — open defects above, reviewer≠owner pending Ravi.

STATS: N-197,B054,W,16:52,16:53,1,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y
