# GATE-DL-QUEUE-HEAD-1813-R (row 57048) producer report — 2026-12-14 19:18 EST

STATS: lane_queue.py --test PASS exit 0; DL-QUEUE-HEAD PASS with ESC-DISP-DUE-1 leading PAST-DL-910/911/912; OVERFLOW-DEADLINE PASS; json_writes 0.

CLAIMS:
- priority_key due tier now ESC-before-dl and overflow due_claim ESC-first: due ESC-* leads due non-ESC (56606 burial fixed), earliest dl inside each class.
- Planted adversarial case (ESC dl+10 behind past-dl -60/-50/-40) replaces tie-only proof (L-859).
