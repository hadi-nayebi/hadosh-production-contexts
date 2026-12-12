---
id: N-447
row: CTX-CODE-B008
beat: B008
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:42 EST"
attempts: 1
report: JOB-ctx-code-b008-n447.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:38"
end: "17:42"
branch: muse/sz-jobs
plan_ready: no
---

# N-447 CODE B008 observe (read-only text, no code run, json_writes=0)

ARC: ARC-1 Opening (own camera move, B001–? split OPEN) → ARC-2 1D (one number, ?–B020) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` v1.1, iterating, conflicts OPEN never worker-resolved. B008's job in that skeleton: hinge — close the opening workshop, land the tray/picture-tool, hand to B009's one-number attempt.

Preflight: PARTIAL PASS, not clean. Read as plain text: `sz-jobs/.../plans/context/B008.md` (plan_ready: no, sources_read: 0, passes_done: 1, "missing: everything except concepts"), HADI_ARC file, prior `JOB-ctx-w-b008.md` (N-112), and JSON beats B007–B009 in `hidden_files/ravi-fix/integrated/section-zero/b006-010.json` (B008: 33.478–38.578, U01, motif M14), cross-checked against the sz-jobs copy `jobs/J0118-values-merge/work128/sc/section-zero/b006-010.json` (identical B008 beat). Caveats: both JSONs are local copies, not verified live head; B008.md's sole cited source `plans/knowledge/concepts/B006-B010.md` is NOT on this host (find returned nothing), so its CONCEPTS row cannot be re-verified here. Not SKIP because primary-shaped JSON was readable; not effective until Ravi reviews.

Duplicates checked: N-112 W (narration exactness/timing, transition description, withdrawal list, on_screen_text=[]/sfx=[], closes U01, draft purpose). None repeated below; 0 duplicates.

## Claims (max 3)

1. **voice-09 is double-booked across the hinge.** B008 has one narration line but audio.voice lists two files (`voice-08.wav`, `one-number/voice-09.wav`) and clips = [voice-08, voice-09, score-2]; B009 (38.578–46.112) then lists the same `voice-09.wav` as its sole voice file with clips [voice-09, score-2]. Either B008's clip list wrongly includes B009's take (a render/audit reading clips per beat would place or count it twice — fatal under clip-by-clip voice audit), or the take genuinely straddles 38.578 and neither beat declares the split point. Fix direction for PLAN (not done here): remove voice-09 from B008 or declare the straddle offset in both beats. — src: integrated b006-010.json beats[B008].audio vs beats[B009].audio
2. **B007's lamp layer vanishes undeclared in B008.** B007 layers include `lamp` ("warm bulb on the computer only in this beat (unit rule)"); B008 declares withdrawals for writing/words/count/book/title/crt-text and holds tray/computer, but never mentions lamp. "Only in this beat" in B007 implies an exit, yet no B008 layer records it, so a layer-continuity check cannot distinguish intentional lamp-off from a dropped layer — and the bulb's warm spill on the computer lid (B007 notes) has no declared fade while computer "stays on the table". — src: integrated b006-010.json beats[B007].visual.layers/notes vs beats[B008].visual.layers
3. **No ARC tag, and the tray setup has no forward link in JSON.** JSON gives B008 unit U01 + motif M14 only; B008.md CONCEPTS says it SETS UP tray as map (M14 → B033, B036) and teaches C006-010-3 (picture = reusable tool), but no JSON field carries that B033/B036 dependency, and the ARC skeleton never mentions tray/picture-tool at all — ARC-1 is "opening camera move", ARC-2 starts at one number. Per the ARC file's own rule (a beat serving no ARC step is a GAP), B008 is currently an untagged GAP in both JSON and B008.md, and the ARC-1/2 split (OPEN gap #3) cannot be ruled without deciding whether this hinge belongs to opening or 1D. Tag proposed here: ARC-1→2 bridge (tool/tray setup) — for Ravi/Hadi to confirm, not asserted as settled. — src: integrated b006-010.json beats[B008].unit/.motifs vs sz-jobs B008.md CONCEPTS; HADI_ARC ARC table + OPEN gap 3

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects/conflicts flagged, none resolved
- defects: 3 (voice-09 double-booking; undeclared lamp exit; missing ARC tag / no M14 forward link)
- plan_ready: no — live-head JSON unverified, B008.md plan_ready: no with concepts source absent on host, ARC split OPEN. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-447,B008,CODE,17:38,17:42,4,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b006-010.json local copy (live head unverified; concepts B006-B010.md absent on host)`
