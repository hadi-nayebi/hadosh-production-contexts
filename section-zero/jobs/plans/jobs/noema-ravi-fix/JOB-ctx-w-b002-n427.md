---
id: N-427
row: CTX-W-B002
beat: B002
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:37 EST"
attempts: 1
report: JOB-ctx-w-b002-n427.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:35"
end: "17:37"
branch: muse/sz-jobs
---
# N-427 W B002 primary observe (read-only text, no code run, json_writes=0)

Preflight PASS (primary reachable, not SKIP): `section-zero/assets-intake/oned/transcript.txt`, `oned/README.md`, `oned/AGENTS.md`; `brief-p071/final_script.json` B001-B004; arc source `JOB-direction-arc-story-map-n215.md`. No prior B002 W job in ravi-fix listing, so 0 duplicates claimed against that listing only.

ARC: ARC-1 provisional (opening, own camera move, per N-215) — opening/1D split beat is OPEN/unknown in N-215, so this tag is not confirmed for B002 specifically; do not treat as locked. 13-arrow: n/a pre-map, no arrows exist yet; inventing any here would be fake.

3 load-bearing claims, 0 duplicates:
1. **Clock/wording trap:** final_script B002 start 6.0, dur 4.8, speech 4.0, kind:same, src:est>cut, text "Suppose I gave you every word in English, and asked you to do one thing." Primary `oned/transcript.txt` line 2 has no comma after "English". src:est>cut means the 6.0 start is not a cut-measured onset — do not cue ENGLISH landing/pulses from it; measure placed Ravi take. Also `oned/README.md` approved-audio note names original readings selected for Beats 1 and 4 only, not B002, so B002 voice identity/Ravi-only status is unproven by primary and must be audited clip-level, not assumed from neighbours.
2. **Picture sync is ENGLISH, not a WORDS re-land:** README "Word landings": WORDS leaves dictionary, lands left once and stays until table clear, settled by 5.17s (i.e. inside B001); ENGLISH has its own central landing mark; NUMBERS/digits settle at rear after, MEANING at right on first spoken "meaning" (B003). Decision: B002's "every word in English" must land/hold ENGLISH centrally while WORDS stays fixed left (AGENTS.md: settled ceramic word fixed through reading hold incl. across chapter boundaries); any B002 animation moving WORDS or introducing NUMBERS/MEANING early breaks primary order. Phone-size glyph-gap check vs keyboard/dictionary owed (README tabletop arrangement).
3. **Beat-length exception, do not stretch solo:** B002 dur 4.8s is below oned/AGENTS.md 5-10s rule for each new narrated beat (group consecutive complete sentences, end on sentence boundary). It works only grouped in the B001-B004 opening setup (question -> task -> numbers/meaning -> "Where would you begin?"); PLAN must not pad B002 alone to 5s or split its sentence, and speech gaps at B001/B002 and B002/B003 joins must be measured from audible phonemes incl. tails with score continuous under rests (AGENTS hinge rule).

Gaps: placed Ravi onset/voice identity unmeasured, ENGLISH landing frame unlocated in timeline.json (not searched by code this pass), ARC-1 split-beat ruling open, live/player frames not opened. gaps_closed=1 (primary routing/order: WORDS done in B001, ENGLISH is B002's picture event, NUMBERS/MEANING later). plan_ready=no. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-427,B002,W,17:35,17:37,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
