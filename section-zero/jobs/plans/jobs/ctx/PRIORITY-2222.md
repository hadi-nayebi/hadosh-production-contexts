---
id: PRIORITY-2222
family: FIX
owner: ravi
lane: main
status: done-unreviewed
target_file: plans/context/lane_queue.py
tier: T1
updated: "2026-12-13 22:24 EST"
review_claimed_by: "dispatcher"
review_claimed_at: "2026-12-14 00:13 EST"
---

done-partial 4 EST PRIORITY-2222

# PRIORITY-2222 — objective pick order (Hadi 22:20)
lane_queue.py: claimable sorted unblocks-most → PDF approval → T0 → tier → oldest; review backlog oldest-first in every lane, >40 → ≥1 lease slot per lane run. --test PASS. LANES.md § PICK ORDER + MAIN-CHAT ROLE. Lesson L-690.
Check: by 23:30 done-unreviewed count < 156 and falling; oldest done-unreviewed age shrinking.
