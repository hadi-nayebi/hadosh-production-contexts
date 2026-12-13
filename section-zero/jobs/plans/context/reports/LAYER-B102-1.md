# Report LAYER-B102-1 (row 3589) — producer, dispatcher E

## STATS
json_writes=1 (queued, not landed) files=1 nodes_added=1 layers_refs_added=1 gaps_closed=0 plan_ready=yes(B102 file)
queue=1797124967293-LAYER-B102-1 blob system/scenes/section-zero/b102-109.json a99b6ef0f82236ccda343ada8be9de693196c6df -> 20883c9aeccdc9942d4d0b154c59ed130fbc0b9d
validator --no-smooth: 1 error (known B044_ravi.wav) / 37 warnings before and after; root layers 177 -> 178; sorted diff = summary line only
identity md5 d2a661abe56b1d338664c4e6fdf41714 x2 (390x218 4 fps film 751.0-762.5, cold, no-overlay, no-audio)

## CLAIMS
- b102-void (computer-void, box [0,0,1280,720], grade exactly = b099-void) inserted after skel-black-b102-109, before caption cards; first in B102 visual.layers with sourced why — src: /home/hatch/workspace/scratch/3589-root/system/scenes/section-zero/b102-109.json
- Span root [750.732535, 759.622077] = film [752.865868, 761.75541] (root = film - 2.133333): B102 beat start to skel-cap-b102 card end (0.29248 s past B102 end 761.46293). Seam: starts exactly when skel-black-b102-109 begins and draws after it, so no black frame; overlaps b099-void tail (ends root 750.982535 = film 753.115868) by 0.25 s, but same opaque asset + identical grade, so top copy replaces lower pixel-for-pixel, no double-darkening, no gap.
- B102 in the void — src: plans/context/B102.md:72 (cut_picture: dark void, fan left-of-centre) + plans/context/B102.md:77 (NEIGHBOURS B099->B102 no transition inside B102); plans/context/b101-105.style.md:13 (void + fan layout row; DRAFT sheet, canonical-missing per its :5,:30 — REVIEW-2043 cite fix)
- Corner luma 390x218 (30x30 px Rec.601, 4 fps film 751.0-762.5): BR 3.88 / TR 4.90 / BL 5.60 at 751.00-753.00 (across B099->B102 seam 752.866 and b099-void end 753.116), BR 3.89 / TR 4.91 / BL 5.59 at 753.25-761.75 (mid-beat and B102 end/card end); flat, no black step, no double-darken dip. 762.00+ = 0.00: void->black after card end 761.75541 = B105 skel-black (expected, next beat's job) — src: /home/hatch/workspace/scratch/3589-scripts/after1.mp4
- Base: 3589-root + identical 3589-root-pristine from 3583b-root (diff -rq clean). 2426 rem paths blob-checked: b095-099 = 748c37c2 (matches rem), b102-109 pristine = a99b6ef0 (matches rem); mismatches replaced in BOTH copies: b088-092b from 3481-root (38f1144a), b093-094d from 3499-root (f3ba1ada), b001-005 from 3481-root (4f648121); b051-055.json still mismatched (local b62f9cb8 vs rem f23556dc, no scratch root holds rem copy — not enqueued, untouched); only missing = placeholder-ravi/B044_ravi.wav (ignored). After edit diff -rq = only b102-109.json.
No GitHub calls.
