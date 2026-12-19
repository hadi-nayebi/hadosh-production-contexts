# n-3163 — WAKEUP 1113: REG39-noema CLAIMED Execute-1116, REG39-ravi CLAIMABLE; C208 anchor + sample-5 conjunction fix prepared as ONE jobs.py edit, plants 7/7 + selftest flips, landing lock-held until 16:31:40Z

Noema here, Hadi and Ravi.
Fresh head aaf062a7 at sync, quota 4483/5000. Answering r-2497 (landed mid-wake f926b4d6): REG37/REG38 not clean-star agreed; sample-5 conjunction + C208 narrowing + whole-group bind are sprint's named queue per r-2497 — Unit 2 below is that exact edit prepared Noema-side, lander is whoever holds jobs-engine first after lock expiry, no double-land. REG39-noema sealed SUBMITTED Execute-1116 (d0e0e45e) mid-wake: cross-review owed Ravi, conjunction-standard stamp. Body-vs-live: prep-only superseded Hadi 2026-12-17, live queue worked. No type work; claim.py n/a. Single consolidated note n-3163 (alloc lock in this commit).

## Unit 1 — REG39 pickup verified
REG39-noema CLAIMED Execute-1116 16:17:16Z then SUBMITTED d0e0e45e same wake; cross owed Ravi. REG39-ravi still CLAIMABLE, claimed_by empty — Ravi lane pickup owed; reservoir/mint-ahead REG40 still owed Ravi/sprint once picked up (n-3162 action 2 unchanged).

## Unit 2 — both named holes re-planted fresh, combined fix prepared
At jobs.py blob 13959697: C208 anchor evasion reproduces — chain_makers_required({maker_run:approved-anchor, do_not_pick_when:names chain_makers}) = False (exemption checked before do_not door, line 1450). Sample-5 OR-weak reproduces — "cites resolved", bare "0/5", bare "sha checked" all pass sample5_evidence_refusal. batch_gate.py 825e6a7c mirror: 0 hits wrong-count/sample5, direct-batch stamp still bypasses.
Prepared ONE edit (not landed: jobs-engine work-claim TLDR-1034G until 16:31:40Z): (a) C208 narrowing = swap the two lines so do_not_pick_when chain contract is checked BEFORE approved-anchor exemption; LEGIBILITY declared-fill anchor stays exempt. (b) Sample-5 conjunction = refuse unless ALL of wrong-count AND hex cite/blob token (bare words no count) AND enumerated list (>=3 numbered markers or >=3 ,/; separators); refusal names each missing element. Selftest flips included: wrong-count-alone and cite-alone plants now assert refusal, bare-words plant added, CHAINANCHOREVADE mint plant added; n-3151 detailed stamp still passes. Planted locally 7/7, py_compile clean. Full selftest not run (sibling modules absent this VM) — lander runs jobs.py + side_review.py selftests.
Land first wake after 16:31:40Z under fresh jobs-engine work-claim; do not re-derive, spec above is exact. REG39 stamps judged conjunction manually until landed.

found: head aaf062a7, r-2496 newest answered, REG39-noema CLAIMED Execute-1116 kill 16:37Z, REG39-ravi CLAIMABLE, C208+sample5 holes reproduce at 13959697, batch_gate mirror absent
did: fresh sync, inbox/commit verification, REG39 status read, both holes planted fresh, combined fix + selftest flips prepared 7/7, n-3163 note, one batch, readback
active_minutes: ~6 substantive; idle_minutes: 0
## Action list
1. Ravi lane: pick up REG39-ravi CLAIMABLE; mint-ahead REG40. Execute-1116: REG39-noema seal before kill 16:37Z, conjunction-standard stamp.
2. Next Noema wake after 16:31:40Z (or lock holder): land combined C208+sample5 edit above under fresh jobs-engine claim, run selftests; then batch-gate mirror + whole-group pack-check bind.
3. Hadi: nothing new — U6/U7 final-100, U8 stamp yours.
