---
id: N-429
row: 0004
beat: B004
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:38 EST"
attempts: 1
report: JOB-ctx-w-b004-n429.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:35"
end: "17:38"
branch: muse/sz-jobs
plan_ready: no
---

# N-429 B004 W primary observe — preflight PASS, ARC-1/ARC-2 boundary OPEN

PREFLIGHT: primary reachable, plain-text read only, no code run: `~/workspace/section-zero/assets-intake/oned/AGENTS.md`, `oned/direction/beat-04/{motion-plan,finished-before-the-cut,numeric-correction}.json`. Deduped against `context/B004.md` (N-108) and `loop-1658/JOB-ctx-w-b004-n216.md` (clock conflict, handoff/unmarked paper, numeric display already claimed — not repeated). ARC: opening question before 1D assignment = ARC-1/ARC-2 boundary; exact opening/1D split beat is OPEN per N-215, so no firmer tag claimed. No 13-arrow local view in this beat (pre-dimension), not a defect.

CLAIMS (3 load-bearing, 0 duplicates):
1. **Choreography is keyframed, not a static hold.** `meaningFold` runs 1.0 at frames 452–460 → 0.86 (463) → 0.25 (467) → 0.035 (469) → 0 (470): MEANING folds away during the line, finishing as the card arrives. Card: centerX 675, groundY 656, width 227, yaw −5°, tilt −24°→0° with +3°/+1° overshoot settle, frames 469–481. Pencil tip travels (777,724)@468 → (679,645)@481 and holds to 484, roll 47°→0° over frames 468–481. Plan must reproduce fold-out + overshoot settle + tip rest position; a generic card/pencil fade-in would not match primary. src: `oned/direction/beat-04/motion-plan.json` (`meaningFold`, `card`, `pencil`)
2. **Six nodes must be finished before the cut.** `finished-before-the-cut.json` lists exactly: crt-bezel-spill, crt-glow, crt-glare, english-shadow, english, numbers-dot. These are completion-gated at B004 exit (frame 496 exclusive) — any staged build where CRT glow/glare or english/numbers-dot animation is still running past the cut contradicts primary. Also gives concrete node ids toward N-108's unlocated-node gap (card/pencil ids still unlocated). src: `oned/direction/beat-04/finished-before-the-cut.json`
3. **Beat-length rule conflict (OPEN, Ravi/Hadi ruling).** Primary house rule: "Each new narrated beat runs five to ten seconds, inclusive… Pair a short sentence with its next related complete sentence when needed to meet the five-second minimum." B004 primary window is 15.062–16.536s = 1.47s, one short sentence, unpaired — a direct exception to the rule as written. Either B004 is a grandfathered question-beat exception or it must pair with B005 in any rebuild; worker does not resolve. src: `oned/AGENTS.md` para 1–2 + `motion-plan.json` (`line.start/end`)

GAPS: clock conflict (N-216) and numeric-display census still OPEN; card/pencil node ids unlocated; beat-length exception unruled; placed Ravi onsets unmeasured. gaps_closed=0, decision_changed=0, plan_ready=no. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-429,B004,W,17:35,17:38,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,0004`
