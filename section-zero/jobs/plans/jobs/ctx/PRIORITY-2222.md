---
id: PRIORITY-2222
family: FIX
owner: ravi
lane: main
status: done
target_file: plans/context/lane_queue.py
consumer: "python3 plans/context/lane_queue.py reviews --n 3"
tier: T1
updated: "2026-12-14 00:18 EST"
review_claimed_by: "dispatcher"
review_claimed_at: "2026-12-14 00:13 EST"
---

done 8 EST PRIORITY-2222

# PRIORITY-2222 — objective pick order (Hadi 22:20)
lane_queue.py: claimable sorted unblocks-most → PDF approval → T0 → tier → oldest; review backlog oldest-first in every lane, >40 → ≥1 lease slot per lane run. --test PASS. LANES.md § PICK ORDER + MAIN-CHAT ROLE. Lesson L-690.
Check: by 23:30 done-unreviewed count < 156 and falling; oldest done-unreviewed age shrinking.

## REVIEW (dispatcher fresh worker, 2026-12-14 00:18 EST)
verdict: effective yes — ok 5 / wrong 0
- ok: priority_key (lane_queue.py:326-332) = ESC, -blocks_count (unblocks-most), PDF-approval class, T0 class, tier, age_key oldest; claimable() sorts by it (:249).
- ok: review_backlog() sorts done-unreviewed by age_key oldest-first and every lane prints it with strategy lease share; live `lane_queue.py reviews/dispatcher --n 3` both show REVIEW BACKLOG oldest-first header.
- ok: LANES.md § PICK ORDER + MAIN-CHAT ROLE present (lines 36-39), incl. >40 → ≥1 lease slot (now strategy-driven).
- ok: Lesson L-690 present in LESSONS.md with fix/evidence.
consumer-check: python3 plans/context/lane_queue.py reviews --n 3
  output: # lane reviews: 6 claimable (showing 3) — order: ESC deadlines, unblocks-most, PDF-approval, T0, tier, OLDEST first (PRIORITY-2222) |    29612  T1  UPDF-VERIFY-U02-FRAMES-1                 → plans/context/units/unit-02/VERIFY.md
- ok: `python3 plans/context/lane_queue.py --test` → TEST PASS exit 0 (re-run 2026-12-14 00:18 EST); signal met: NUMBERS.json 23:38 backlog 101 (<156) slope -38.9/h, oldest 2.0h.
