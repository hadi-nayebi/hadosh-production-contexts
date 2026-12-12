---
id: JOB-music-motion-b001-035
row: ?
beat: B001-B035
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "10:01"
end: "?"
branch: ?
---

# JOB-music-motion-b001-035 — 2026-12-11 ~10:01 EST, 5-min cap
Context: JOB-CONTEXT-ChatGPT-established.md; integrated v86 root+fragments in ravi-fix/integrated/. Prior json-review-b001-035.md was v18/local, NOT v86 — rechecked here. No GitHub/HQ. No JSON changed: no safe exact fix found; items below are either already fixed in v86 or need Ravi/player/asset evidence.

## OBSERVE / VERIFY evidence
1. MUSIC JOINS — FIXED in v86, prior FAIL stale. Root `music.edits` = ONE edit {bars:[1,69], at:0.03}; grid bpm 67.994, bar 3.529739s, downbeat 0.03; fadeOut at 240.052 dur 0.9; duck -6dB. Root why: replaces 7 hand clips incl 212.2s -17.2s jump. No score-1..7 joins exist. PASS by JSON; listen still owed.
2. B022 HOLD — FIXED/not dead in v86. Beat 131.512-139.245. Keys: size-axis-galleon draw 131.74-132.19, galleon-circle draw 132.29-134.01 + fade to 134.43, size-column up/down/foot reveal 134.52-135.55, tag-galleon-risen in 137.69-138.2, label-longer-history 138.2-138.8, history-axis-up draw 138.57-138.97. Longest quiet gap 135.55-137.69 = 2.14s <3s. Prior 6s dead hold stale. Note motor-yacht x/y keys are near-constant drift (319.0->318.995) = fake motion, ignore.
3. B021 TILT — PARTIAL. Root tilt-pose 28 keys 125.867(0.4)->127.6(68.0) linear; tilt-set children type=views interpolate=blend cross-fading registered stills (why text admits cross-fade). Tag-galleon DOES ride: x 902.26@125.6 -> 929.25@127.758, y 547.01->507.75, opacity out 128.77-129.53; pulse-numbers amount 0.10 attack .15 release .20 peak 127.79. So tag-not-locked prior claim stale; ghost/double-exposure from blend stills remains inherent — cannot fix by JSON tweak safely. Ravi job: shared camera warp / denser stills / verify frames 126-129s in player, luma check.
4. LOW-RES CANOE B026-030 — OPEN, unproven locally. Node canoe asset=canoe-hull box [0,0,132,53]; root asset canoe-hull src assets/opening/muse-derived/b026-030/canoe-hull.webp sha 301433a7... Native pixel dims not in JSON, file not local, so 132x53 is display box not proof of source res. Prior claim source 132x53 vs ceramic 561x221 needs asset file check. Ravi job: ffprobe canoe-hull.webp + neighbours; if native <2x box (264x106), swap ceramic original same box/registration, update sha.
5. STILLS >3s — candidates only, NOT proven. Fragment node-track key gaps >3s (root tracks excluded, interpolation between keys can still move): 38.97-48.19 (9.23), 51.9-58.7 (6.8), 59.35-63.71, 67.15-71.53, 81.20-85.48, 101.3-104.39, 114.30-117.41, 198.17-201.53, 203.87-208.03, 222.3-225.9, 227.6-233.47 (5.87). Each needs value-change + root camera/track check + player frame diff before FAIL. Do not pass/fail from key gaps alone.

## PLAN / Ravi job list
- R1 player frame-diff stills at candidate windows above; fix any true >3s still with meaningful eased motion/pulse on mention.
- R2 B021 tilt frames 125.9-129.5 ghost/luma; warp fix if visible.
- R3 canoe-hull native dims; swap if <264x106.
- R4 listen music start/end + duck; JSON already single-edit.
## CONDENSE
Lesson: v18 defect list stale vs v86; recheck live JSON before repeating FAILs. Music+B022 fixed, tilt tag fixed, blend ghost + canoe + still candidates open.
