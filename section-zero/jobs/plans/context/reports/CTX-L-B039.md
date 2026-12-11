# CTX-L-B039 (retry) — 12:13:57–12:15:48 EST
Previous 12:11 attempt left nothing in B039.md (TO SYNC still present). This pass: STABLE replaced from live b036-040.json@d36ccde9; CLOCK; EVENTS 16 rows (cut sampled 259.6–265.1 every 0.5 s); SOURCES READ; HADI. No JSON/branch write.
Findings: live 11-ray stagger and chip timing match the cut within ±0.25 s sampling relative to each side's voice start (only hovercraft ~0.5 s early, canoe ~0.4 late?). Parity gaps are the hand-off: cut fades both ceramic boat images 260.6–261.6 and carries speedboat/houseboat tags onto the map; live never fades the houseboat sprite (prims[63]) and re-fades the speedboat/houseboat rays which the cut keeps from B038. Plus style (rays 3× thick). flower/ authority not reopened, Hadi chat not read (gaps). Screen positions need player frames.
Playbook defects: (1) gh.py CLI truncates >20 kB output — fetch big fragments via gh.call + git/blobs; (2) authority package re-read can't fit in a 5-min L pass that also builds EVENTS; split L and C/E passes.
STATS new_items=26 sourced_items=24 events_added=16 gaps_closed=2 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no
CLAIMS:
1. Houseboat sprite b036-world.prims[63] has opacity keys only at film 250.933→251.233 (in), none later: it stays through B039. src: live b036-040.json prims[63].tracks.opacity
2. In the cut both ceramic boat images are fading at 260.6 and gone by 261.6. src: cut@260.6, 261.1, 261.6
3. Live 11 rays start canoe 274.117 then every 0.315 s to cutter 277.267, draw 1.05 s (hovercraft 0.5). src: b039-map.prims[5..45].tracks.draw (+2.1333)
4. chip-cutter prims[48] opacity film 277.947→278.467 (+4.48→+5.00 from voice 273.467); cut cutter tag ghost 264.6, full 265.1 (+4.46→+4.96 from 260.14). src: prims[48]; cut@264.6/265.1; CLOCK.md
5. b039-map and b039-map-halo node time 271.3338 = film 273.467 = voice-b039 start. src: nodes.film[b039-map].time; audio_runs voice-b039
