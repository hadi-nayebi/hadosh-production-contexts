# U4-RETIME-FRAME-MAP — evidence

Read-only. No spec edits, no Blender, no pins/manifests/delivery touched.
Reproduce (cwd PROJ): `render-slot/cpulock --job U4-RETIME-FRAME-MAP -- nice -n 15
python3 work/u4-retime-frame-map/map.py` → `run.log` + `table.csv` (53 rows).
Hostile: same wrapper, `probe.py` → `probe.log` (4/4).

## Finding first: there is no retime map in draft/CHUNKS.json
CHUNKS.json (CHUNK-MAP-2) carries Unit 4 chunks/beats/voice onsets on the
1,962-frame basis only. The retime edit list lives in
`unit4-ravi-v2/work/audio/u4-v2.json` `pauses_original_numbering`. The map
below is derived from that primary source and verified against CHUNKS
onsets, the takes, and dump-drawn spans — never copied from a report.

## The map (voice-exact)
Edits `[orig frame, delta]`: 318+10, 655−27, 760+8, 769+6, 1160+9,
1272−9, 1272−8, 1514+17, 1685+28, 1785+20. Sum **+54**; 1,908 → 1,962.
`new(f) = f + Σ delta for edit_frame < f` (edit inserts/removes after F).
Cumulative delta by region: 1–318:+0, 319–655:+10, 656–760:−17, 761–769:−9,
770–1160:−3, 1161–1272:+6, 1273–1514:−11, 1515–1685:+6, 1686–1785:+34,
1786–1908:+54.

Proof (run.log): B040 "Let's" orig 711 → mapped **694** = CHUNKS U4-C2
onset 694; B045 "Move" orig 1337 → 1326 vs onset 1327 (−1). Every mapped
pause-gap row contains its next take (U4-29→B041 775, U4-34→B044 1173,
U4-36→B045 1324, U4-43→B046 1521, U4-51→B048 1847). Verbatim copying is
wrong on **41 of 53 rows**; 15 rows span an edit (duration changes, both
ends mapped separately in table.csv).

## Re-based story-order moments (orig → mapped; dump check)
Dump = u4-spec-fill-inventory drawn spans (present + basis >1e-3), 1,962 basis.
| moment | orig | mapped | dump | verdict |
|---|---|---|---|---|
| readout third slot swap U4-05 | 8 | 8 | drawn 20 | anim start ≠ drawn threshold |
| Z axis grows U4-06 | 8 | 8 | drawn 58 | threshold; story: B036, declare z_axis true |
| leaders/tethers exit U4-08 | 23–47 | 23–47 | last 46 | agree |
| digit "3" U4-14 | 234 | 234 | 234 | agree exact |
| digit "4" U4-18 | 361 | 371 | 371 | agree exact |
| photo viewfinder/flash/print U4-28 | 684–795 | 667–792 | 682 / print 708–791 | **cannot place** (below) |
| register appears U4-38 | 1305 | 1294 | Make room 1305 | **cannot place** |
| Size/History/Speed highlights U4-39/40/41 | 1324/1381/1436 | 1313/1370/1425 | arrows 1327/1393/1443, highlights 1347/1404/1453 | **cannot place** |
| fourth slot value U4-45 | 1580–1597 | 1586–1603 | value 1594 | inside mapped span |
| trial direction U4-46 | 1636 | 1642 | 1643 | agree (±1) |
| grid exit U4-49 | 1744–1783 | 1778–1817 | last drawn 1801 | inside mapped span |
| CRT dive U4-52 | 1788 | 1842 | B048 take 1847 | agree (take after gap) |

## Rows the map cannot place (picture re-anchored, not voice-shifted)
The v3 picture keys were not all shifted by the pause edits; these rows'
mapped frames disagree with the dump and spec fill must read the dump,
never the mapped value:
- **U4-28 photo**: mapped start 667 vs dump viewfinder 682 (+15); flash
  orig 711 maps to the word onset 694, dump photograph appears 708.
- **U4-38 register**: mapped 1294 vs dump 1305 — the −11 cumulative was
  not applied to the register keys (key-pull at 1272 hit U4-37 instead).
- **U4-39/40/41 highlights**: moved onto their words (inventory adjust:
  highlights ran 26–34 f early); dump highlights 1347/1404/1453.
- **U4-21 readout shrink**: mapped end 543 vs dump slot last drawn 527.
- **U4-27 shutter-in-music** 642–647 → mapped 652–657: defect row, the
  clean-music fix removes it; do not carry the frame into a spec.
All other 48 rows place by the map; U4-02/U4-03/U4-09 span the whole unit
(1→1, 1908→1962; sign visible-end 1849→1903 is a visibility span, the
sign object is present 1–1962 in the dump).

## Named limits
Map is exact for voice/takes/gaps; picture events inside a trim/hold still
(U4-26, U4-36, U4-42, U4-46/47 spans) inherit the still's new duration —
their internal key frames must come from the dump. Word-anchor tolerance
±1 f (onset measurement). Nothing here starts Unit 4: LOCK-U3 + Hadi first.
