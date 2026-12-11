# Earlier-parts repo audit — OBSERVE only

- Worker: Noema earlier-parts lane, OBSERVE audit only. No edits, no GitHub push, no Drive/HQ writes.
- Timing: start 2026-12-11 05:14:07 EST, end 2026-12-11 05:18 EST (America/New_York).
- Repo: `hadi-nayebi/hadosh-production-contexts`, branch `muse/section-zero-polish`.
- Live head verified via GitHub connector `list_commits`: `fca64fb2ce9a0dd2cbcfa0a13cc2382c6c0fce98` (2026-12-11T10:13:08Z, tooling-only P103). Previous head `a7d3709` was also tooling-only, so scene fragments are unchanged since the P071 observe.
- Directory listing verified via GitHub connector `get_file_contents` at that head: `section-zero/muse-polish/system/scenes/section-zero/`.

## Blocker / method limit (important)

A shallow sparse clone at the live head completed, but the runtime flagged that exec result with an execution-risk security notice: do not load/run/process the cloned content, plain text viewing only, and ask before going ahead. I therefore did **not** parse the cloned b001–b030 fragment JSON.

What was computed instead:
- Connector-verified directory metadata (name, size, blob SHA) for all fragments b001–b045 at live head.
- Full JSON-first metrics for pre-existing local audit copies whose git blob SHAs match live exactly: root `section-zero-b001-035.final.json` (`677241a9`, 501,246 B), `b031-035.json` (`0ec03d42`, 426,663 B), `b036-040.json` (`2bfd5240`, 7,245 B), `b041-045.json` (`3fb8ff37`, 6,573 B), in `hidden_files/audit/`.
- b001–b030 per-fragment node/signal/cue/track counts, still-risk, pulse spacing, label sizes and pops are **not computed** in this audit. They need either approval to process the cloned JSON as data, or another read route that returns file contents (connector `get_file_contents` returned only "successfully downloaded" / too-large notices, not content, for these files).

Still-risk method (where computed): distinct times of all node `tracks` keys in the fragment; gaps >3 s between consecutive key times are flagged as still-risk. Limits: interpolation between keys can still move the picture, root/other-fragment animation and pulses are not counted, and a key does not guarantee visible motion. This is a risk flag, not proof of a still picture. Pops: opacity change >0.32 within one frame (≤0.034 s) and x/y change >12 px within one frame, from track keys.

## Fragment table (live head fca64fb)

| Fragment | Size (B) | Blob SHA | Beats / time | Nodes/signals/cues/tracks/assets/audio | Status |
|---|---:|---|---|---|---|
| b001-005.json | 217,342 | b640b4c0 | B001–B005, within U01 0–38.578 (B001–B008) | not computed (blocker) | Substantial file, presumably built/consolidated |
| b006-010.json | 91,663 | 7311ffe1 | B006–B010, U01→U02 (38.578) | not computed | Substantial |
| b011-015.json | 177,375 | ef88a293 | B011–B015, within U02 38.578–123.578 | not computed | Substantial |
| b016-020.json | 109,076 | b0cf34d3 | B016–B020, U02 ends 123.578 | not computed | Substantial |
| b021-025.json | 1,137,650 | b9dc36a8 | B021–B025, within U03 123.578–219.745 | not computed | Anomalously large: 2.7× next largest fragment, 5–12× neighbours. Investigate embedded/baked data |
| b026-030.json | 254,653 | fdbe4e78 | B026–B030 | not computed | Substantial |
| b031-035.json | 426,663 | 0ec03d42 | B031–B035, 195.878–240.145 | nodes: 1 top-level (`in-film-7`), 105 node-ish recursive (64 path, 26 group, 15 image); signals 5; cues 5; tracks 0 top-level, 58 node track containers, 528 distinct key times; assets 3; audio_runs 1 run, 11 clips | Built, with defects below |
| b036-040.json | 7,245 | 2bfd5240 | B036–B040, 240.145–271.645 | nodes 0, signals 0, cues 0, tracks 0, assets 0, no audio_runs | **Empty shell** |
| b041-045.json | 6,573 | 3fb8ff37 | B041–B045, 271.645–296.985 | nodes 0, signals 0, cues 0, tracks 0, assets 0, no audio_runs | **Empty shell** |

Beat times b031–b045 are contiguous: B031 195.878, B035 ends / B036 starts 240.145, B040 ends / B041 starts 271.645, B045 ends 296.985 (= B046 start).

## Root scene

- `section-zero-b001-035.final.json`: duration 825.768 s, 30 fps, 1280×720, assets 1,672, cues 168, tracks 20 named + `$include`, beats/signals/tracks/audio are `$include` lists over fragments.
- Root audio includes `audio-1`…`audio-7` (b001–b035), then jumps straight to `voice-b046-050`. **No audio include for b036-040 or b041-045.**
- Root score clips score-1…score-7 cover 0–240.145 only. Music ends exactly where B036 begins.
- Root label assets: only `label-size`, `label-longer-history`, `label-more-recent`. No `label-history` / `label-speed`.
- Units: U01 B001–B008 0–38.578, U02 B009–B020 38.578–123.578, U03 B021–B033 123.578–219.745, U04 B034–B048 219.745–311.875. U09/U10 are "Not-yet-built section" placeholders with no beats/times.

## b031-035 detailed evidence

Beats: B031 195.878–198.645, B032 198.645–209.878, B033 209.878–219.745, B034 219.745–227.045, B035 227.045–240.145.

Voice (`audio-7`, 11 clips incl. 1 shutter SFX):
- No voice clip inside B031 (195.878–198.645); first clip `voice-b032-01` starts 198.665.
- B032 sentence clips overlap each other: gaps −0.470, −0.165, −0.480, −0.640 s (negative = overlap). Either intentional crossfade/centring or double-voice risk; needs listen/verify, not assumed defect-free.
- Later gaps: 0.220, 0.217, 0.074, 0.732, 0.395 s. The 0.074 s gap before `voice-033b` is very tight.
- Last clip `voice-035` 227.328–239.793, leaving 0.352 s to beat end.

Pulses (5 signals, all `amount 0.15`, `attack 0.08`, `release 0.35`):
- Cues: canoe 199.295, kayak 199.655, canoe again 204.770, houseboat 220.573, speedboat 221.383.
- **Spacing defect: canoe→kayak = 0.360 s, below the 0.5 s minimum.** Houseboat→speedboat = 0.810 s, OK.
- Amount 0.15 is above the +10% (0.10) standard cited in P071 plan; peak timing vs stressed syllable cannot be verified from JSON alone (cue = word onset, attack 0.08).

Still-risk (track-key gaps >3 s, method/limits above):
- 227.567–233.467 (5.900 s, inside B035)
- 203.867–208.033 (4.167 s, B032)
- 222.300–225.933 (3.633 s, B034)
- 198.167–201.533 (3.367 s, B031/B032 boundary)
- Track keys run 193.700–237.567, i.e. they start before B031 and end 2.578 s before B035 ends.

Pops/jumps:
- 1 opacity jump >0.32 in one frame: 0.916 at 208.633–208.667.
- 3 y jumps of 14.342 px in one frame at 219.167–219.200 (above 12 px/frame flag). No x jumps >12 px/frame.
- These may be intentional entrances/camera moves; flagged for frame verify, not proven pops.

Labels:
- No label nodes in b031-035 fragment (0 nodes with "label" in id; node types are path/group/image only). On-screen words are image assets / root assets, so cap height and contrast are **not available in fragment JSON** and cannot be verified JSON-first. Phone legibility (412×915) needs frame sampling.

## Consolidated vs empty/missing

- Consolidated/built by size and root integration: b001–b035 (all substantial, root audio-1…7, score to 240.145). Detailed defect status for b001–b030 is unknown in this audit due to the blocker above — do not claim they pass.
- Empty/missing: **b036–b045, 240.145–296.985, 56.840 s with no visual nodes, no signals/cues/tracks/assets, no voice, and no music.** The "mostly consolidated earlier part" breaks at B036, not at B046. Any B046+ build standing on b036/b041 prerequisites (room/tag/rays/plaques/print) is standing on shells.
- b021-025 size anomaly (1.14 MB) is a consolidation risk: check for baked plates, duplicated tracks, or embedded data that should be assets.

## Ranked defects / risks

1. **B036–B045 empty + silent (56.84 s).** Biggest earlier-parts gap; blocks faithful B046–B050 and any ">15 min" claim that includes this range as finished video.
2. **b001–b030 unaudited in detail** (blocker above). Still/pulse/label/pop status unknown; approval or another content route needed before claiming earlier parts pass objective checks.
3. **b031-035 still-risk gaps** up to 5.9 s between track keys (227.6–233.5 etc.), plus keys ending 2.58 s before beat end.
4. **Pulse spacing 0.36 s** (canoe/kayak) and amount 0.15 vs 0.10 standard.
5. **Voice overlaps in B032** (−0.64…−0.165 s) and no B031 voice clip; tight 0.074 s gap.
6. **Pop/jump flags:** opacity 0.916/frame at 208.65; y 14.3 px/frame ×3 at 219.18.
7. **Labels not JSON-verifiable:** no label nodes, no size/contrast data in fragment; root has only 3 label assets, missing history/speed.
8. **b021-025 1.14 MB anomaly** and root assets 1,672 — asset/track bloat risk, render cost.

## Blockers

- Execution-risk notice on cloned repo content (above) prevented parsing b001–b030 JSON. Next step is a decision: approve processing cloned fragment JSON as data (no code execution), or provide another content route.
- No validator, render, frame, or audio listening checks were run in this OBSERVE audit; all findings are JSON-first/metadata only.
