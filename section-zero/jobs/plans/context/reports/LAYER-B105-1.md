# Report LAYER-B105-1 (row 3595) — producer

## STATS
json_writes=1 (queued, not landed) files=1 nodes_added=1 layers_refs_added=1 gaps_closed=0 plan_ready=yes
queue=1797129722640-LAYER-B105-1 blob system/scenes/section-zero/b102-109.json 20883c9aeccdc9942d4d0b154c59ed130fbc0b9d -> ad2651d38850d782d1d59868b1fe9f072b2c582c (spool sha != base sha, hash-checked in STAGE_QUEUE + spool file; base accepted by stage_writer base guard, no exit 5, so base was still current staging state for b102-109)
validator --no-smooth: 1 error (known B044_ravi.wav) / 37 warnings before and after, 0 new (sorted diff = summary only); root layers 178 -> 179
identity md5 d72d5926eb6d91f6985ae8a74e8c83d3 x2 (390x218 4 fps film 760.5-767.5, 28 frames, warm server, no overlay/audio)

## CLAIMS
- Resume attempt 3: prior edit in ~/workspace/scratch/3595-root verified vs 3595-root-pristine — diff is exactly this job, one file: b105-void (computer-void, box [0,0,1280,720], grade = b102-void exactly) root [759.329597, 764.27966] = film [761.46293, 766.412993]; starts exactly at B105 beat start, overlaps b102-void tail (ends film 761.75541) by 0.29248 s with same opaque asset + identical grade (no gap, no double-darken), ends at skel-cap-b105 card end; first in B105 visual.layers, node after b102-void before caption cards — src: /home/hatch/workspace/scratch/3595-root/system/scenes/section-zero/b102-109.json
- B105 stays inside the computer (no river exit in this beat; river reserved B106/B107, attention space not entered yet) — src: plans/context/B105.md picture_in_cut + DECIDED space rows; plans/context/b101-105.style.md:20 (space/material stage row; sheet is DRAFT per its :5, cited as draft, not settled)
- Corner luma (30x30 px at 390x218, Rec.601) TL 6.60-6.61 / TR 4.90 / BL 5.60 / BR 3.88 flat film 760.50-766.25 across B102->B105 seam (761.46293) and b102-void end (761.75541), mid-beat and end; then TR/BL/BR 0.00 from 766.50 (void->black exit step at card end 766.412993, B106 caption on black) until LAYER-B106-1 — src: /home/hatch/workspace/scratch/3595-scripts/after1.mp4
- 390px still film 764.00 shows B105 caption card over void, no black surround — src: /home/hatch/workspace/scratch/3595-scripts/f-015.png
- Caveats: caption card still skeleton placeholder over void; fan/title/houseboat layers are later LAYER jobs.
No GitHub calls.
