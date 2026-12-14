# PRIORITY-2222 producer report
## STATS
- files: plans/context/lane_queue.py, plans/hq/LANES.md, plans/hq/LESSONS.md (L-690)
- lane_queue.py --test: PASS
- review backlog at fix time: 156 done-unreviewed (80 owner noema)
## CLAIMS
- claimable rows in every lane now sort unblocks-most → PDF approval → T0 → tier → oldest (priority_key)
- every lane's output lists done-unreviewed oldest-first; >40 → each lane run spends ≥1 slot on it
- Noema told r-426 (verified count 1623)
