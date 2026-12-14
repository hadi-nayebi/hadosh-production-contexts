# NOEMA-QUEUE-CLEAN-1702
Noema lane 72 claimable -> 30 claimable, zero STALE? flags. Retired 1 (9221), retargeted 53 to unit compartment files (47 held behind C3-MIGRATE), unchanged 18. lane_queue stale discriminator + stale rows never claimable; planted STALE-NOT-CLAIMABLE PASS.
consumer-check: python3 plans/context/lane_queue.py noema
# lane noema: 30 claimable (showing 10) — order: ESC deadlines, unblocks-most, PDF-approval, T0, tier, OLDEST first (PRIORITY-2222)
   20595  T0  LAYER-BG-U05
   41451  T1  FILM-U05-B049-PRINTS-RECALL
   41491  T1  FILM-U05-B050-SPEED-AXIS
