# VERDICT: Codex reproductions on 12b3cd2 (U1–U4 JSON edit-ops)

- **Reviewer:** non-maker build reviewer. Read-only. Run 2026-12-21 ~00:47–01:12 EST.
- **What was tested:** live head `534e22d4ec3`. Its scene files are identical to `12b3cd29891`; only `HQ.json` differs.
- **How:** `git archive` of `scenes/`, `capture/` and `compiler/v2/` at `12b3cd29891` into `codex-verify/base/`. Every edit was made on its own copy under `codex-verify/work/<case>/`.
- **Resolvers used:**
  - player: `player.js` `resolveIncludes` + `resolveSequence` under node
  - Python twin: `scene_include.load` → `scene_sequence.resolve`
- **Scripts:** `h.py` (harness), `c2.py`–`c5.py` (cases), `boundaries.txt` (camera/shared state per boundary), `anchored_key_order.py` (proposed gate with a planted test).
- **Nothing was queued, published or pushed.**

## Summary
| # | Codex claim | Verdict |
|---|---|---|
| 1 | 49 beats / 20 scenes all have `scene_id` + `timing.src`; only 8 have beat `visual.nodes`; legacy tree active | **VERIFIED** |
| 2 | B047 split: `clip.len` alone still plays the full first take in both modes; B048 moves exactly +1.77 s | **VERIFIED** |
| 3 | Swap B043/B044 compiles, but B044 join glow samples 0, not 0.18; B045 reassignment needs ranges plus anchors | **VERIFIED** for the swap and for B045. **PARTLY** for "move B043 after B046 compiles": it throws until the U4-S3 `@B043` keys are removed |
| 4 | Delete B007 resolves, but 5 signal refs dangle in the picture tree | **VERIFIED** (all 5 listed) |
| 5 | A bare `hold_s` insert leaves the legacy picture null | **VERIFIED** |
| 6 | U04 owns `computer-void`, which U05 also consumes; U04 `status` is stale | **VERIFIED** (all consumers counted; status quoted) |

## 1. Beat fields and which state crosses each boundary: VERIFIED
**Counts (player-resolved):** U1–U4 hold 49 beats in 20 scenes (U1 4, U2 5, U3 6, U4 5).
- `scene_id`: 49/49
- `timing.src`: 49/49
- Non-empty beat `visual.nodes`: **8** (B013, B014, B015, B016, B020, B021, B042, B048)
- Legacy root tree: 1,607 nodes, 580 with source-clock `time` windows.

**Cameras that exist:**
- root `cameras`: `push` (track keys at src 36.57–38.97), `drift-b031` and `drift-b031-print` (anchored to `say-canoe-b032`)
- space `b036`: nodes `b036-world`, `b039-map-halo`, `b039-map`, `b047-corner`

**Per-boundary state** (full table in `boundaries.txt`). A replacement beat must inherit, and hand back at its other edge, the following:
- **B001→B009:** camera `push` with 14 bound groups: room, table, title, computer, crt-text, crt-light, book, words, numbers, english, count, arrow, writing, tray. 9–21 timed legacy nodes span each boundary. No unit or scene layers.
- **B008→B020:** `push` gains camera-room and camera-props (16 groups), plus the `views` passes (room-pass, book-pass, tray-pass and their shadows). **188** timed legacy nodes span every boundary from B009/B010 to B019/B020.
- **B020/B021 to the end of U4:** `push` (19 groups, including the two-* views) and `drift-b031` (1, rising to 3 from B029/B030). `drift-b031-print` spans only B031/B032.
- **From B035/B035.1:** space `b036` (1 node, then 3, then 4 at B045/B046).
- **Unit/scene layer nodes spanning boundaries:**
  - From B021/B022: `U03:u3-background-wash`, `u3-vignette`.
  - From B034: `U04:u4-warm-wash-out` (to B036), `u4-background-wash`, `u4-vignette`.
  - Inside each scene: `<scene>-carry-vignette`. U4 scenes also have `-join-glow` and `-edge-transition`.
- **Caveat:** "spans" means the node's own or inherited time window covers the boundary. Opacity was not evaluated, so some of these nodes may be invisible at the join.

**Extra finding: scene ids disagree with unit borders.**
- U1-S4 = [B009] sits in unit U02; U2-S5 = [B021] in U03; U3-S5 = [B034–B035.1] and U3-S6 = [B036] in U04.
- So scene names follow the PDF numbering (U1 ends at B009), while units follow the transcript (U1 ends at B008).
- **Fix row:** rename those 4 scenes to their owning unit (or record the reason). Gate: the scene id prefix must equal its `unit`.

**Fix:** a gate check, `boundary_state`. For any edit that adds, replaces, moves or deletes a beat in a unit still using `timing.src`, it lists the camera, space and layer nodes spanning both joins (as above) and requires the row to declare inherit/return for each. Planted test: a B043/B044 swap must list `space:b036` + U4-S3 join-glow/edge/carry.

## 2. B047 split audio: VERIFIED
**Code path:**
- `player.js` `resolveSequence` `place()` (L1618–1629) computes `voices[k].time` from `v.len`. A bare-string variant (`"ravi": "ravi-b047"`) has no `len`, so it falls back to the full `dur_s − sourceStart`.
- `audio.js` `applyVoiceMode` (L248–264) returns `{...rest, ...o}`, so the variant's `time` overrides the clip's own `time`. The engine plays `time` (L220), not `len`.
- `hadi` is null for B047, so both `mixed` (order hadi, ravi, previous) and `ravi` pick `ravi`.

**Numbers** (`c2.py`, split at 1.49 s with pause 1.77):

| case | voice-b047 plays (both modes) | voice-b047-1 starts | overlap |
|---|---|---|---|
| `clip.len = 1.06` only | 327.124047–**332.432380** | 329.954047 | **2.478333 s** |
| clip + variant `len` | 327.124047–328.184047 | 329.954047 | 0 |

- **Python twin agrees:** `ravi` time [326.94138, 332.249713] vs [326.94138, 328.00138]. Its offset from the player is the pre-existing B040 drift of 0.182667.
- **B048 start:** pause 1.77 vs pause 0 with both ranges corrected = **+1.770000**. Versus unedited, also +1.770000.
- **Shift report:** 47 beats unchanged, 147 beats (B048…B107.4) moved +1.77 exactly, B047 end −2.314083, new B047.1.
- **Diff:** `unit-04.json` only, −14/+118 lines.

**Fix (choose one):**
- **(a) compiler rule, generic, one row:** in `place()`, a variant without `len` inherits `c.len` when the variant's asset equals the clip's asset. Mirror it in the Python twin.
- **(b) gate:** a clip with `len` whose non-null variants lack `len` → refuse. Planted test: the `clip_len_only` copy must fail.

Note: `migration_acceptance.py` already sets the variant `len`, so the tool is right. Only a hand edit falls into this trap.

## 3. Reorder / move / scene reassignment: VERIFIED (swap, B045); PARTLY ("move compiles")
**Swap B043↔B044** (`c3.py`):
- Compiles in both resolvers. Diff: `unit-04.json` only, −34/+34 lines.
- B044 moves −5.476396 and B043 +6.258500; the other 193 beats are unchanged.
- U4-S3 `u4-s3-join-glow` opacity at each beat start: **base** B043 0.18 / B044 0.18 / B045 0.18. **After the swap:** **B044 0.0** / B043 0.18 / B045 0.18.
- Cause: one descending key pair (index 4: 9.362417 → 2.403917 scene-local). The B043 keys are listed first but now resolve later in time.
- The legacy picture swaps with the `src` windows, so `space:b036` (3 nodes) cuts at both joins. Not watched.

**Move B043 after B046:**
- Changing `scene_id` + U4-S4 range alone, the player **throws**: `scene U4-S3 anchor @B043: beat is outside the scene`. Python does not throw, because the twin does not resolve scene layers.
- It compiles only after removing the three `@B043` keys from the U4-S3 glow. Then 3 beats shift −5.476396 and B043 +15.719896. Diff −106/+85.
- B043 then gets glow 0 in U4-S4: no pulse for it there. That is a taste row.

**B045 from U4-S3 to U4-S4:**
- Changing ranges + `scene_id` only, the player throws on `@B045` (the U4-S3 carry/edge/join anchors). Python passes.
- After re-pointing the U4-S3 `@B045` anchors to `@B044 beat_end` and dropping the B045 glow keys: resolves, **0 beats shifted**. Scenes: U4-S3 302.743838–317.232651, U4-S4 317.232651–332.26813. Diff: `unit-04.json` only, −33/+12 lines.

**Gate built with a planted test:** `anchored_key_order.py` (adopted as `edit_ops/keys_check.py`)
- It rejects any descending keyframe time in resolved unit/scene/beat layers.
- `--selftest`: base 0 findings; planted swap 1 finding (`U4-S3:u4-s3-join-glow/tracks/opacity` idx 4). Exit 0.
- **Row:** move it into `plans/core/checks/` and wire it after the validator.

**Twin gap:** Python accepts scene-anchor-out-of-scene and scene-outside-unit (see 4c below); the player rejects both. **Row:** add the scene-layer and scene-in-unit checks to `scene_sequence._resolve_scenes`.

## 4. Delete B007: VERIFIED
**Edit** (`c4.py`): remove beat B007, clip `voice-07` (run audio-2), signals `pulse-words-b007` and `pulse-numbers-b007`; set U1-S3 to [B008, B008].
- Both resolvers succeed. Diff: `unit-01.json` only, −248/+1 lines. 188 beats (B008…B107.4) shift −9.913000 exactly; 6 unchanged.

**The 5 dangling consumers** (`tracks.scale.add[0].signal` in the legacy tree):
1. `b8-words-shadow` → pulse-words-b007
2. `b8-words` → pulse-words-b007
3. `b8-numbers-shadow` → pulse-numbers-b007
4. `b8-numbers` → pulse-numbers-b007
5. `numeral-reflection` → pulse-numbers-b007

**Other stale mentions:** `_chunkmap.json` has 2 + 2 mentions. 7 `B007` strings remain in `unit-01.json` and 7 in the root (story/notes).

**Fix:** a gate check, `consumer_refs`. Every `signal`/`asset`/`camera`/`space`/`@beat` reference in the resolved spec must name an existing id. Planted test: the delete_b007 copy must report exactly these 5.

## 5. Bare hold insert: VERIFIED (matches ACCEPTANCE)
- Inserting B043.1 `hold_s 1.0`: seq entry `{S: 310.974151, dur: 1, src: null}`, so `contentTime` is null and the legacy root is hidden.
- Only unit/scene layer nodes draw: U04 washes/vignette (3) and U4-S3 carry/join/edge (3). That is effectively a blank frame.
- 151 beats shift +1.0. Diff `unit-04.json` +8 lines.

**Fix:** the row must declare what is visible. Either `pause_after_s` on the previous beat (holds its last frame), or a beat `visual.nodes` that names its picture. Gate: a beat with neither `src` nor beat `visual.nodes` in a legacy unit → refuse.

## 6. `computer-void` ownership and stale status: VERIFIED
**Definition:** only in `unit-04.json` `assets` (src `assets/computer/void.png`).

**Consumers:**
- **Legacy tree:** 25 nodes mention it. 1 is U4's own (`b048-screen-void`, in `nodes/film.b046-050`). 24 are in U5+ chunks: `b050-void`, `b056-void`…`b068.1-void`, `b071-void`, `b063-fan`, `b065-fan`, `skel-black-b072-075a`, `b078/b079/b081/b082-void`, `space-void-b094.1`. By file: b046-050 9, b051-055 7, b056-060 7, b061-065 13, b066-071 11, b072-075a 4, b076-080 13, b083-086a 4, b086b-087 1, b094e-094j 3. The root holds 13 mentions.
- **Resolved layers:** 17 nodes. U05 `u5-unit-void`; U5-S1…S6 voids plus `u5-s2-carry-b050--computer-void`; beats B049, B050, B051, B052, B052.1, B053, B053.1, B054, B055.

**Consequence:** a "local" swap of `computer-void` inside `unit-04.json` changes every U5+ consumer.

**Tested:**
- A private id `u4-computer-void` + swapping `b048-screen-void` resolves. Diff `unit-04.json` −1/+6 lines, 0 beats shifted, 22 legacy nodes still on `computer-void` by asset field.
- A duplicate id is refused by both resolvers ("defined twice"). The private-id route is therefore safe.

**Row:** move `computer-void` to the root `objects/` registry as shared (owner U04, consumers listed), or keep a private U4 id for U4-only swaps.

**Stale status**, `unit-04.json` L31, `unit[0].status`, verbatim: *"Hadi 09:02: B036-B048 removed for rebuild from ChatGPT's original assets (matched to the cut); only B034-B035 are in the film."* U04 resolves with B034–B048 (16 beats incl. B035.1). **Row:** rewrite the status line (one line).

## Codex's -01 asks, each run on a copy
| ask | files / lines | player | twin | intended shift only? | left unproven |
|---|---|---|---|---|---|
| (a) B045 U4-S3→U4-S4 | `unit-04.json` −33/+12 (scene_id, 2 ranges, U4-S3 `@B045` anchors re-pointed, B045 glow keys dropped) | ok (throws without the anchor fix) | ok (also ok without it: twin gap) | yes, 0 beats moved | carry/edge vignette look at the new join, frames |
| (b) swap B043/B044 | `unit-04.json` −34/+34 | ok | ok | times yes (2 beats), **glow wrong**: B044 0 vs 0.18 | legacy camera (`space:b036`) cut at both joins, listening (B043/B044 voice order), frames |
| (c) add scene U4-S6 + beat B048.1 (hold 2 s) | `unit-04.json` −1/+17 (beat, scene, **unit end B048→B048.1**) | ok (throws "outside unit U04" without the unit end) | ok even without it (twin gap) | yes: 146 beats +2.000000, U04 ends 338.307255 = U05 start | what shows during the hold (legacy null, see 5), camera at both joins |
| (d) new unit U99 (one scene, one beat) | new `unit-99.json` + root `section-zero-b001-035.final.json` −2/+10 lines = **3 `$include` refs** (units, scenes, beats) | ok | ok | yes: 0 shifted, U99 1214.28869–1216.28869 | a full-form unit needs up to 9 keys / 14 refs like unit-04 (assets, cues, signals, audio runs, spaces, root.children nodes); story metadata; picture |
| (e1) local asset add + B048 layer node | `unit-04.json` +19 | ok | ok | yes, 0 shifted | the image itself, frames |
| (e2) local swap via private id | `unit-04.json` −1/+6 | ok | ok | yes, 0 shifted | that the U4 frame matches (same PNG fixture); a swap of the shared id would hit 41 U5+ consumers |

**Pre-existing twin drift (not caused by these edits):** for every case, the per-beat player−Python delta is unchanged vs base. New beats inherit the local drift (B048.1 +0.182667; B999 −0.280169 = base end drift).

**Not proven by anything here:** moving frames, listening, camera continuity at either join, phone-size look. All results are resolver numbers only.

## Appendix: per-boundary state (boundaries.txt)
```
camera push keys ['why', 'clock', 'clock_why', 'centre', 'tracks', 'tilt_why'] track time span (36.5667, 38.9667)
camera drift-b031 keys ['why', 'tracks'] track time span (['say-canoe-b032', -2.695], ['say-canoe-b032', -2.695])
camera drift-b031-print keys ['why', 'tracks'] track time span (['say-canoe-b032', 11.485], ['say-canoe-b032', 11.485])
B001|B002 U1-S1 src= timed-legacy-spanning=17 cams={'push': 14} layer-nodes=[]
B002|B003 U1-S1 src= timed-legacy-spanning=16 cams={'push': 14} layer-nodes=[]
B003|B004 U1-S1 src= timed-legacy-spanning=19 cams={'push': 14} layer-nodes=[]
B004|B005 U1-S1>U1-S2 src= timed-legacy-spanning=15 cams={'push': 14} layer-nodes=[]
B005|B006 U1-S2 src= timed-legacy-spanning=19 cams={'push': 14} layer-nodes=[]
B006|B007 U1-S2>U1-S3 src= timed-legacy-spanning=21 cams={'push': 14} layer-nodes=[]
B007|B008 U1-S3 src= timed-legacy-spanning=9 cams={'push': 14} layer-nodes=[]
B008|B009 U1-S3>U1-S4 src= timed-legacy-spanning=3 cams={'push': 16} layer-nodes=[]
B009|B010 U1-S4>U2-S1 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B010|B011 U2-S1 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B011|B012 U2-S1>U2-S2 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B012|B013 U2-S2 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B013|B014 U2-S2 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B014|B015 U2-S2 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B015|B016 U2-S2>U2-S3 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B016|B017 U2-S3 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B017|B018 U2-S3 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B018|B019 U2-S3>U2-S4 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B019|B020 U2-S4 src= timed-legacy-spanning=188 cams={'push': 16} layer-nodes=[]
B020|B021 U2-S4>U2-S5 src= timed-legacy-spanning=6 cams={'push': 19, 'drift-b031': 1} layer-nodes=[]
B021|B022 U2-S5>U3-S1 src= timed-legacy-spanning=8 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette']
B022|B023 U3-S1 src= timed-legacy-spanning=14 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S1:u3-s1-carry-vignette']
B023|B024 U3-S1>U3-S2 src= timed-legacy-spanning=13 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette']
B024|B025 U3-S2 src= timed-legacy-spanning=13 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S2:u3-s2-carry-vignette']
B025|B026 U3-S2 src= timed-legacy-spanning=14 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S2:u3-s2-carry-vignette']
B026|B027 U3-S2>U3-S3 src= timed-legacy-spanning=19 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette']
B027|B028 U3-S3 src= timed-legacy-spanning=21 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S3:u3-s3-carry-vignette']
B028|B029 U3-S3 src= timed-legacy-spanning=25 cams={'push': 19, 'drift-b031': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S3:u3-s3-carry-vignette']
B029|B030 U3-S3 src= timed-legacy-spanning=55 cams={'push': 19, 'drift-b031': 3} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S3:u3-s3-carry-vignette']
B030|B031 U3-S3>U3-S4 src= timed-legacy-spanning=62 cams={'push': 19, 'drift-b031': 3} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette']
B031|B032 U3-S4 src= timed-legacy-spanning=60 cams={'push': 19, 'drift-b031': 3, 'drift-b031-print': 1} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S4:u3-s4-carry-vignette']
B032|B033 U3-S4 src= timed-legacy-spanning=65 cams={'push': 19, 'drift-b031': 3} layer-nodes=['U03:u3-background-wash', 'U03:u3-vignette', 'U3-S4:u3-s4-carry-vignette']
B033|B034 U3-S4>U3-S5 src= timed-legacy-spanning=65 cams={'push': 19, 'drift-b031': 3} layer-nodes=[]
B034|B035 U3-S5 src= timed-legacy-spanning=65 cams={'push': 19, 'drift-b031': 3} layer-nodes=['U04:u4-warm-wash-out', 'U04:u4-background-wash', 'U04:u4-vignette', 'U3-S5:u3-s5-carry-vignette']
B035|B035.1 U3-S5 src= timed-legacy-spanning=66 cams={'push': 19, 'drift-b031': 3, 'space:b036': 1} layer-nodes=['U04:u4-warm-wash-out', 'U04:u4-background-wash', 'U04:u4-vignette', 'U3-S5:u3-s5-carry-vignette']
B035.1|B036 U3-S5>U3-S6 src= timed-legacy-spanning=66 cams={'push': 19, 'drift-b031': 3, 'space:b036': 1} layer-nodes=['U04:u4-warm-wash-out', 'U04:u4-background-wash', 'U04:u4-vignette']
B036|B037 U3-S6>U4-S1 src= timed-legacy-spanning=66 cams={'push': 19, 'drift-b031': 3, 'space:b036': 1} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette']
B037|B038 U4-S1 src= timed-legacy-spanning=68 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette', 'U4-S1:u4-s1-carry-vignette', 'U4-S1:u4-s1-join-glow', 'U4-S1:u4-s1-edge-transition']
B038|B039 U4-S1>U4-S2 src= timed-legacy-spanning=69 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette']
B039|B040 U4-S2 src= timed-legacy-spanning=68 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette', 'U4-S2:u4-s2-carry-vignette', 'U4-S2:u4-s2-join-glow', 'U4-S2:u4-s2-edge-transition']
B040|B041 U4-S2 src= timed-legacy-spanning=68 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette', 'U4-S2:u4-s2-carry-vignette', 'U4-S2:u4-s2-join-glow', 'U4-S2:u4-s2-edge-transition']
B041|B042 U4-S2>U4-S3 src= timed-legacy-spanning=68 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette']
B042|B043 U4-S3 src= timed-legacy-spanning=68 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette', 'U4-S3:u4-s3-carry-vignette', 'U4-S3:u4-s3-join-glow', 'U4-S3:u4-s3-edge-transition']
B043|B044 U4-S3 src= timed-legacy-spanning=69 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette', 'U4-S3:u4-s3-carry-vignette', 'U4-S3:u4-s3-join-glow', 'U4-S3:u4-s3-edge-transition']
B044|B045 U4-S3 src= timed-legacy-spanning=76 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette', 'U4-S3:u4-s3-carry-vignette', 'U4-S3:u4-s3-join-glow', 'U4-S3:u4-s3-edge-transition']
B045|B046 U4-S3>U4-S4 src= timed-legacy-spanning=78 cams={'push': 19, 'drift-b031': 3, 'space:b036': 4} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette']
B046|B047 U4-S4 src= timed-legacy-spanning=77 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette', 'U4-S4:u4-s4-carry-vignette', 'U4-S4:u4-s4-join-glow', 'U4-S4:u4-s4-edge-transition']
B047|B048 U4-S4>U4-S5 src= timed-legacy-spanning=68 cams={'push': 19, 'drift-b031': 3, 'space:b036': 3} layer-nodes=['U04:u4-background-wash', 'U04:u4-vignette']
```

## PR #74 (2026-12-21, head 60db5451d3a)

ChatGPT/Codex PR #74, "Teach atomic edits to units, scenes, beats, narration
and assets": 1 commit, 7 files, +406/-0, based on the LIVE branch. Reviewed
by a non-maker (`structure/CODEX-PR74-REVIEW.md` in the lock scratch).
Verdict: do not merge as filed (docs inside the live film tree, parallel
skill set, no train/canon route); adopt the checker adapted, fold the tested
facts into the existing skills here, reject `system/AGENTS.md` on live.
Hadi ordered ChatGPT's correct skill work merged 2026-12-21 00:43 EST; this
adoption lands on `muse/sz-jobs` only, never live. No PR comment posted.

Checker runs (read-only, export-only copies, Node v24.22.1, ~4 s):

| Head | rc | Duration | Beats (sel U01-U04) | Assets | Problems |
|---|---|---|---|---|---|
| 42fbe55c581 (OBJ-0) | 1 | 1214.28869 | 195 (49) | 2691 | 1 |
| c4a1be6a853 (E10) | 1 | 1214.28869 | 195 (49) | 2688 | 1 |

The single problem is real and live on both heads:
`root/film/b036-world/origin-dot-lifted descending opacity at 274.287184`
(fade to 0 by 274.890184, then keys stepping back to 274.287184; two rows
each appending a fade). `keys_check.py` misses it: it scans unit/scene/beat
layers only, never the root picture tree, so its earlier "base 0 findings"
was a coverage gap. Fix row owed (resolve with the U3-A-5/U4-D-4/U4-A-11b
decision, frames ~273-275.5 s); warn-mode train wiring waits for it.

Planted tests on c4a1be6a853 (`tests/test_check_edit.py`, 4/4 PASS):
deleted signal `words-bounce` caught (2 missing-signal paths); undeclared
`object_id` reported as `missing object ...` with a parseable summary (the
PR checker crashed in the resolver); `origin-dot-lifted` descending keys
caught on current live; `--baseline` compare exits 0 with only the known
finding. Adaptations vs the PR checker: `--system DIR` folder argument,
summary digests cover `spaces` and `objects/`, missing object/state
reported not a crash, baseline compare. Known gaps kept: no
cues/music/story/A-B reference check; track order checked only where keys
are numeric; keygate still owns fragment/space-local key clocks (a shifted
`spaces.b036` camera changes the spaces digest but is not itself flagged).

Facts folded into skills (split_beat, delete_beat, reorder_beats, move_beat,
retime_to_word, swap_asset, add_unit, add_scene), each as a "Codex PR #74
facts" section. Rejected from the PR: hand `timing.src` recut as the split
route (legacy-only until Phase B), new asset id for one use of a shared
object (declared object state instead), node-level `src` duplicate, stale
"root objects" wording (now `objects/<id>.json` + `_index.json`), literal
film times pinned to 12b3cd29891 (already stale), `/tmp` snapshot route.
