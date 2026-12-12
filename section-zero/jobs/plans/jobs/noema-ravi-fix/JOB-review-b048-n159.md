---
id: N-159
row: REVIEW-B048
beat: B048
family: REVIEW
stage: review
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:28 EST
attempts: 1
report: JOB-review-b048-n159.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 6, minutes: 1}
start: 15:28
end: 15:29
branch: muse/sz-jobs
base: 8b04661
plan_ready: no
---

# REVIEW Ravi B048.md (sz-jobs, blob c783539) — N-159

Verdict: **FAIL plan-ready (correctly self-declared), effective=no as PLAN input.**
Good raw material, not executable. Checked vs final_script.json:49, PLN-P062:66,
B046-050.md:150, P071-job.md placed clocks.

## Verified ok (6)
1. Narration exact "Let's step inside the computer and look at our map another way." (final_script B048, dur 7.03 speech 3.6, kind same).
2. STABLE unbuilt: live ends B039, no B048 live node — true.
3. Picture story: rightward turn → CRT+keyboard same tabletop → through glass → centred pale dot in void (B046-050.md:150 agrees).
4. Bracket `[size, history, speed, ?]` fades before turn.
5. Void procedural, rebuild JSON never plate — correct rule.
6. plan_ready:no with named missing items — honest.

## Wrong / load-bearing defects
1. **Placed clock absent.** File juggles cut 300.9–307.933, narration 300.96–303.98, HANDOFF 4:57.55, flash-anchor +0.31 — never states master placed beat **307.379–311.875, voice 307.479–311.079** (P071-job:62,137). PLAN copying any file time misplaces camera by 4–16 s. Script start 323.29 also unmentioned. Four clocks, no conversion rule.
2. **Duplication:** two `## PROPOSED` sections; camera/glass/dot/bracket claims repeated W + CODE verbatim (CODE pass itself says "pasted verbatim"). ~8 duplicate claims counted as new_items.
3. **EVENTS fake-complete:** 5 rows, not 0.5 s grid; SOURCES READ admits cut partial, authority files "not re-opened", Hadi partial — yet PROPOSED maturity:checked. Checked ≠ re-opened.
4. **Cite defects self-flagged:** entry.py:99-100→109, void_scene:9→27, colours :29-35→37-38. Reviewer cannot trust other line cites without re-opening all.
5. **HADI quotes off-beat:** 03:54 quote anchors "similar directions…size and history" (earlier beat), generic direction/camera advice; no B048-specific Hadi decision. Counts as sourced, changes no B048 PLAN decision.
6. **CONCEPTS pending:** no C### id, TEACHES prose only.
7. Camera spec (focal 1480, Bézier, smooth windows) is ChatGPT-code description, no translation to JSON camera/node spec, no ≤6px/frame or ≥1 s settle check vs placed 4.496 s beat (6.0 s move + 0.9 hold does not fit placed window — unflagged!).

## Fix to make effective
- Add placed-clock conversion table (cut→placed per event, re-anchor to voice cue).
- Dedup PROPOSED/PICTURE into one claim list with hashes; duplicates=0 gate.
- Re-open authority files or downgrade maturity to raw.
- Fit 6.0 s move into 4.496 s placed beat or request time-insert from Ravi — name owner.
- 0.5 s EVENTS from actual frames (C pass), CPT id.

STATS: N-159,B048,REVIEW,15:28,15:29,1,13,6,6,7,8,7,no,ravi,0,0,0,no,y
