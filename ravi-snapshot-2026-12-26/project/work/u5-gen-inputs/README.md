# U5-GEN-INPUTS — evidence

Read-only. No Blender session, no spec edits, no pins/manifests/delivery touched.
Reference = the Unit 5 Hadi watched: `unit5-ravi-v2/project/Direction-05-Ravi-v7-land.blend`
(renders `Unit-05-Ravi-v7-Ab|Bb|Cb.mp4`), census `unit5-ravi-v2/fix-v8/objs.json`, voice stem
`unit5-ravi-v2/work/audio/u5-v7A-voice.wav`, words `origin-grid/grammar/ab/words-u5-v7.json`.
Do not use `watch-all/versions.json` (still lists the stale v2) or `v8.blend` (unwatched intermediate).

Reproduce (cwd PROJ), each under `render-slot/cpulock --job U5-GEN-INPUTS -- nice -n 15`:
`pauses.py` → `pauses.log/json`; `retime.py` → `retime.log`, `retime.json`, `chunks-gen.json`;
`moments.py` → `moments.log/json`; `inventory.py` → `inventory.log/json`; `probe.py` → `probe.log`.

## Inventory (inventory.log)
22528 objects, one GEN layer each, sum checked. 21774 are replaced, not rebuilt:
21532 baked grid pieces → one linked grid asset per hub; 242 dash/landed-axis rods →
geometry-node dashes. 754 build objects remain: camera 1, lights 28, photos 21,
axes/labels 114, arrows 519 (Arc 429, Arrow base 14, Glow run 13, Head/Nucleus/Pin/Shaft 13 each),
tags 8, origins 2 (hearth), fleet 52 wire boats, word study 9. No hub object and no workshop/sign
object exist in v7-land (Unit 5 is inside the computer; the sign lives only inside photo 02).
Per-layer GEN treatment is in `inventory.json`.

## Pauses and retime (pauses.log, retime.log)
42 silences measured on the voice stem: 11 in range, 17 under the floor, 4 over, 10 n/a
(head, tail, mid-sentence). The 4 over are kept by name: the B049.1 silent lift (3.700 s, transcript beat),
"Look closer." (3.067 s, transcript beat), and two section shifts in the idea range (1.400 s, 1.100 s).
The apparent 5.4 s "or … bend" hole is the A/B/C line slot (sentence gaps 0.933 s each side, in range).
Retime: 17 room-tone inserts, +144 f, 3236 → 3380 f (112.667 s); every under-floor sentence gap
goes to 21 f (0.70 s), "Remember this photograph?" to 48 f (1.6 s). Voice only; picture keys follow
by `kit/timing.remap`; music stays one run, its end extends.

## Chunk plan (chunks-gen.json, GEN frames)
| Chunk | GEN frames | s | Beats |
|---|---|---|---|
| U5-C1 | 1–576 | 19.2 | B049, B050 |
| U5-C2 | 577–1114 | 17.93 | B051, B052 |
| U5-C3 | 1115–1598 | 16.13 | B052.1, B053 |
| U5-C4 | 1599–2178 | 19.33 | B053.1 |
| U5-C5 | 2179–2616 | 14.6 | B054, B055 (to "…same way.") |
| U5-C6 | 2617–3380 | 25.47 | B055 (from "Let's make up a word"), B056 |

Boundaries sit in the middle of a measured voice silence, odd start / even end. Tail re-planned:
the old C5 would be 30.0 s after retime and C6 (B056 alone) 9.3 s; the split at the word-card
scene break fixes both. Picture-still snapping is re-checked on the first GEN dump (old C6 flag).

## Findings
`FINDINGS.md`: 15 must-fix items, each naming its consumer; held old-method intents folded;
Hadi's calls listed with the build recommendation (line A).

## Probes (probe.log)
5 of 5 PASS, each refusing a planted bad case: census sum with grid rods never counted as build;
chunk tiling/parity/length; no chunk start inside a word (this probe caught two inherited
CHUNKS boundaries inside "Look" and "On", fixed); every under-floor gap closed by positive inserts;
every must-fix names a consumer.

## Caveats
- No Blender dump made (Unit 4 build has the slot). Story order and camera findings use the
  frame audit, the Cut 16 inventory meanings and the voice stem, not an evaluated v7 dump.
- Word timings are aligner output; where they disagree with the voice stem by a few frames,
  boundaries use the stem.
- Retime is computed on v7 line A; Hadi's B or C pick shifts B053.1 by a few frames only.
