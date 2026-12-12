# CTX-ASSET-B071..B075 redo — rows 1659-1663 (2026-12-12 01:44 EST, Noema)
Status: done-unreviewed. Different-worker review next (never author, never Hadi/Ravi approval ask).
Decision: fleet PNGs are reference only; player assets are JSON-drawn shapes from fleet specs (no baked plates). Homes drawn from home_space data, not photos. Grounded narration conflict B074/B075 stays OPEN gap for C pass; asset table does not settle it.
Primary read: assets-intake/computer/fleet.py (51 lines), purpose_return.py (239), home_space.py (104); fleet/ PNG inventory listed.

## B071 row1659 CTX-ASSET-B071 — pull back from homes, shared direction
| asset | source | use | decision |
|---|---|---|---|
| homes set | home_space.py:7 HOMES, :1 illustrative homes | individual home arrows | draw JSON, seeded values |
| home material heights | home_space.py:55-56 wood/brick/stone | height cue | keep 3 materials only |
| house plane | purpose_return.py:185-187 homes.local_house/house_plane | shared-direction pullback | reuse plane, no new asset |
| houseboat | fleet.py:6 houseboat 3.5/1.0 home; fleet/houseboat.png ref | origin anchor | JSON shape |

## B072 row1660 CTX-ASSET-B072 — homes overlap, trace to boat origin
| asset | source | use | decision |
|---|---|---|---|
| homes overlap cluster | home_space.py:91-100 per-home draw/name | near-overlap at distance | same HOMES set as B071, camera only |
| shared origin arrow | purpose_return.py:26 delta=houseboat point | trace back | one arrow, no duplicate asset |
| boat fleet origin | fleet.py:6 specs (15 vessels) | same origin as boats | reuse fleet specs |

## B073 row1661 CTX-ASSET-B073 — houseboat->homes, cutter purpose question
| asset | source | use | decision |
|---|---|---|---|
| houseboat | fleet.py:6; purpose_return.py:126 label offset, :165 prop | home direction | handwritten ink, NO plaque |
| cutter | fleet.py:6 cutter 4.4/.83 patrol; fleet/cutter.png ref | contrasting purpose | JSON shape, patrol colour purpose_return.py:25 (230,183,94) |
| purpose groups | purpose_return.py:14-16 living/patrol/recreation/transport, groups list | question setup | labels later beat, not here |

## B074 row1662 CTX-ASSET-B074 — cutter step -> patrol
| asset | source | use | decision |
|---|---|---|---|
| cutter step arrow | purpose_return.py:97 patrol/cutter factor 2.0; :207 patrol cue 39.2/6.8 | step toward patrol | reuse, pulse at word onset (C pass) |
| patrol label | purpose_return.py:136-137 Patrol caption | group name | ≤3 words, cap≥34px |
| grounded audio | B074.md grounded_* checked (7.2 vs 7.67s ⚠) | narration timing | OPEN gap, C pass settles |

## B075 row1663 CTX-ASSET-B075 — other boats: sport / transport
| asset | source | use | decision |
|---|---|---|---|
| sport boats | purpose_return.py:16 groups sport entries; :97 speedboat 2.3; :208 cue 41.65 | sport steps | colour (168,121,214) :25 |
| transport boats | purpose_return.py:16 transport entries; :97 galleon 2.15; :209 cue 44.1 | transport steps | colour (167,211,115) :25 |
| fleet shapes | fleet.py:6 all 15 specs; fleet/*.png reference only | per-boat steps | JSON-drawn, no PNG in player |
| grounded audio | B075.md grounded_* checked 6.8s agree | narration timing | OPEN narration-vs-grounded gap |

## Lesson
- ASSET redo from a stale local clone must NOT overwrite newer shared beat files: write redo report + row status, let different worker merge/review. Connector push_files = Hadi Allow card; direct-token batch only, never approval ask.
- counts: rows=5 tables=5 sourced_rows>=3 each plan_ready=no verified=0 (review next)
