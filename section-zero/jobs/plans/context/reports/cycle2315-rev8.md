## Review rev8 cycle2315 stage3229 diagnosis (different-worker)
1. PASS rejected entry 10da1534bc50 at 2026-12-12 22:59:22 EST, validator errors 0 -> 23 — sed shows header, entry_hash, and "validator errors 0 -> 23" — plans/stage_inbox/_rejected/LAYER-B059-1.md:1
2. PASS 12 of 23 errors enumerated (2 contiguity + 10 missing assets), 11 unenumerated — grep -o ERROR count=12, "not contiguous"=2, "file missing"=10 — plans/stage_inbox/_rejected/LAYER-B059-1.md:4
3. PASS B056 starts 362.966062 but live B055 ends 368.063, overlap 5.096938 s — sed line gives both times, 368.063-362.966062=5.096938 — plans/stage_inbox/_rejected/LAYER-B059-1.md:4
4. PASS B061 starts 400.598 but B060 ends 396.05752, gap 4.54048 s — sed line gives both times, 400.598-396.05752=4.54048 — plans/stage_inbox/_rejected/LAYER-B059-1.md:4
5. PASS 10 named missing assets = 5 b057 + 4 b060 + 1 b058 (b058-wire-houseboat), no B059 asset named — grep counts b057-=5, b060-label=4, b058-wire-houseboat=1 — plans/stage_inbox/_rejected/LAYER-B059-1.md:4
wrong=0/5 plan_ready=no
