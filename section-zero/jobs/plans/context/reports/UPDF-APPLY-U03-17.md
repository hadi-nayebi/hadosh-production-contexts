# UPDF-APPLY-U03-17 producer report
STATS: B036 s1 anchored approved Unit3 v5; panel P31; gaps_closed=0 json_writes=0
CLAIMS: unit_pdf line sha256 550d38bdc50109416dad65339834aeb5cb2f8643b87f800014c85169a8eef721 in B036.md; P31 264.614-265.434 frame_t 265.2 beat_local [0.098, 0.918], spoken text/moves verbatim desc_v5.json (verified 4/4); 2 old live-clock governing lines stamped s1 superseded by unit_pdf (APPROVED.md); s2 onward left to Unit 4.
Check: grep -c '^unit_pdf:' plans/context/B036.md = 1; citegate.py context/B036.md jobs/ctx/27857.md exit 0.
