# CTX-C-B036-R3 — cut frames, exact 0.5 s (RETRY 3)

- Job: CTX-C-B036-R3, row 0284, beat B036, pass C
- Start: 13:10:27 EST, end: 13:12 EST (real clock)
- Budget: 5-min cap; finished inside the cron window. Reused R2 frames f238.0–f242.5; extracted fresh f243.0 + f243.5 only.

## What was added to plans/context/B036.md
1. EVENTS +5 rows at exact 0.5 s (238.0–243.5, contact sheet plans/jobs/CTX-C-B036-R2/sheet-R3.jpg): old flat map full 238.0 → fading 238.5 → gone 239.0; grid/axes/boats/tags/chip [6,2] absent 238.5, present 239.0; chip [6,2]→[6,2,...] flips 239.5–240.0; window visible 242.0, camera settled by 243.0; chip still [...] at 243.5.
2. Correction: chip-flip live delta was −0.5 (early) from cut-keys x.1/x.6 phase; exact 0.5 s samples give cut mid +1.27 vs live mid +1.40 = +0.13 ✓. The earlier −0.5 claim is corrected in the new row.
3. PROPOSED +4 clutter.* bullets (CLUTTER.md census on cut frames): 238.0 holds 15 labels (dissolving B035 map — defect per rule 3, gone by 239.0); 239.0 and 243.0 hold ~8 chunks / 5 labels (at cap, not over); live totals unmeasured (P-pass gap).
4. SOURCES READ (R3) table added: cut frames y, live fragment y (STABLE re-read), authority scene.py y (re-read), frag_log/Doc n (unchanged since G2/H, not re-run in 3-min budget), Hadi chat n (memory_search pointers only — H2 gap remains), CLUTTER.md + style sheet y.
5. GAPS closed (1): "Cut-keys are x.1/x.6 samples; a C pass at exact 0.5 s would tighten ±0.25 s" — closed with the 12-frame 0.5 s set.
6. PASSES line added; plan_ready stays no (missing: player frames, Hadi plaque decision, Hadi chat re-read, CONCEPTS, AUD, HAND, P).

## Gaps NOT closed (still open)
- Hadi chat wording for B036 not re-read (memory_search pointers L1007/L443/L986 only) — H2 pass job.
- Live frame totals / screen positions need P-pass player frames.
- frag_log.py / doc_comments.py not re-run this pass (unchanged since G2/H; no new commits expected in the window).

## Playbook defects
1. v14 "WORKERS MUST FINISH INSIDE THE CRON" is the binding constraint, not the 5-min cap: this run's real budget was ~3 min from spawn (13:09) to cron kill (~13:13). The brief's "HARD 5-MIN CAP" overstates the budget; future briefs should state the cron-kill time explicitly.
2. The C-pass brief still lists frag_log + Doc comments + Hadi chat as mandatory in-pass, but v11/v14 already split those into L/H passes — a C pass cannot do all six sources in ~3 min; the brief should mark frag_log/Doc as "re-run only if the fragment/Doc changed since the last pass".

STATS new_items=9 sourced_items=9 events_added=5 gaps_closed=1 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no
CLAIMS:
1. Old flat map is full at cut 238.0, fading at 238.5, gone by 239.0 — src: plans/jobs/CTX-C-B036-R2/f238.0.jpg, f238.5.jpg, f239.0.jpg (sheet-R3.jpg)
2. Grid + History/Size axes + both boats + tags + chip [6,2] are absent at cut 238.5 and present at cut 239.0 — src: plans/jobs/CTX-C-B036-R2/f238.5.jpg, f239.0.jpg
3. Chip flips from [6,2] at 239.5 to [6,2,...] at 240.0, so the live prim65→66 crossfade (film 252.033–252.233, mid +1.40) is +0.13 vs the cut mid +1.27, not −0.5 — src: plans/jobs/CTX-C-B036-R2/f239.5.jpg, f240.0.jpg; live b036-040.json prims[65,66]
4. Cut frame at 238.0 holds 15 simultaneous labels (13 boat names + "Longer history" + "More recent designs") — src: plans/jobs/CTX-C-B036-R2/f238.0.jpg; CLUTTER.md rule 3 (plans/knowledge/CLUTTER.md)
5. Cut frame at 243.0 holds the same ~8 chunks / 5 labels as at 239.0, so clutter does not grow across the beat — src: plans/jobs/CTX-C-B036-R2/f239.0.jpg, f243.0.jpg
