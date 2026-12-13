# Report LAYER-B094e-1 (row 3523) — producer

## STATS
json_writes=1 (landed, stage batch 6160fa4 21:50) files=1 nodes_added=1 layers_refs_added=1 gaps_closed=0 plan_ready=yes
queue=1797130015559-LAYER-B094e-1 blob system/scenes/section-zero/b094e-094j.json fd83c108ac40a41aa9385423527a28ff5a2f9f38 -> 708b0ad374cda40557d5f23e5f26364575af3304 (spool/landed sha != base sha; state.json rem = 708b0ad3 after batch 6160fa4)
validator --no-smooth: 1 error (known B044_ravi.wav) / 37 warnings before and after, 0 new (sorted diff = summary line only); root layers 180 -> 181
identity md5 d8bd2c82915186ac2f1e3f1c548a7308 x2 (390x218 4 fps film 677-685, 32 frames)

## CLAIMS
- Diff vs pristine is exactly this job — b094e-void (computer-void, box [0,0,1280,720], grade = b094d-void exactly) root [675.645931, 682.336139] = film [677.779264, 684.469472]; starts at B094e beat start / skel-black-b094e-094j start with 0.25 s identical overlap over the b094d-void tail (first-in-fragment precedent b093-void/b088-void), ends at skel-cap-b094e card end; first in B094e visual.layers, node after skel-black before caption cards — src: /home/hatch/workspace/scratch/3523-root/system/scenes/section-zero/b094e-094j.json
- B094e boatness ride is void style (boat road, token chips boat|ness, wagon boatness), roads+wagons wire/line on void, no tray/room until B106-B107 — src: plans/context/B094e.md:66; plans/context/b091-095.style.md:6; plans/context/b091-095.style.md:7; plans/context/b091-095.style.md:18
- Bottom-right corner luma (40x28 px at 390x218) 4.03 flat film 677.00-678.00 across the b094d->b094e cross-fragment seam (beat start 677.779264, b094d-void end 678.029264; no black blank — the 678.00 black frame measured before the 0.25 s overlap start was added is gone), 4.04 flat 678.25-684.25 under the B094e card, corner px (0,6,8) throughout; then 0.00 at 684.50-684.75 (B094f caption card on black): void-to-black exit step until LAYER-B094f-1 — src: /home/hatch/workspace/scratch/3523-scripts/after1.mp4
- 390px still film 680.00 shows B094e caption card over void gradient, no black surround — src: /home/hatch/workspace/scratch/3523-scripts/f-013.png
No GitHub calls.
