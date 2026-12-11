# CTX-G1-B036 report  start=12:10:40 end=12:11:38 minutes=1.0  json_writes=0
Added to plans/context/B036.md: plan_ready line (no), style line, CLOCK (from CLOCK.md, voice-aligned), EVENTS table 14 rows (9 ⚠ parity gaps), HADI section; closed open_questions[0], gaps[2], gaps[3]; new G1 gaps list.
Key parity gaps (voice-aligned): old map fade live +1.05 s late; grid/axes full +1.4–1.7 s late; chip [6,2] −0.6 s early; slot-open −0.5 s early and a crossfade not slot animation; [6,2,0] −0.3 s; History/Size labels, boat tags, origin→boat arrows missing; grid never fades at B037 boundary. Camera start/settle match (−0.12 / ~0).
Cut t source = plans/jobs/CTX-B036/cut-keys.json (0.5 s at x.1/x.6, ±0.25 s); no new ffmpeg frames (cap).
playbook defects: 1) cut-keys sample x.1/x.6, not the exact 0.5 s grid — C pass should state sample phase; 2) STABLE lacks screen positions so window-reveal rows can't be compared without player frames.
STATS new_items=20 sourced_items=19 events_added=14 gaps_closed=3 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no
CLAIMS:
1. Cut old map is ~15% at 238.6 and gone by 239.1, while live B035 plane prim27 dissolves 251.033–252.783 → +1.05 s late voice-aligned. src: plans/jobs/CTX-B036/cut-keys.json i2–i3; live b036-040.json prims[27].tracks.opacity (node 248.8997–250.6497)
2. Cut chip [6,2] absent at 239.1, present at 239.6; live prim65 in at film 251.033–251.233 → ~−0.6 s early. src: cut-keys i3–i4; prims[65].tracks.opacity
3. Cut boat tags + short origin→boat arrows present at 239.1; live has neither. src: cut-keys i3 ("speedboat/houseboat tags under boats", "short red/green arrows from origin to each boat"); STABLE (only label asset b036-lblSpeed)
4. Cut grid fading at 244.1, gone 244.6; live flat grid prims28–48 never fade. src: cut-keys i13–i14; prims[28–48]
5. Cut camera settles 243.1–243.6 (rel +4.6…+5.1 from voice 238.48); live last camera key film 255.503 (rel +4.77 from 250.733). src: cut-keys i11–i12; spaces.b036.camera.tracks last key node 253.3697; CLOCK.md B036
