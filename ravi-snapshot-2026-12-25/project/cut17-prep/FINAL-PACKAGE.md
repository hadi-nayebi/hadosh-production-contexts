# Final Units 1–6 delivery package list

Prepared Dec 24, 2026, ~19:06 EST (PKG-prep, publish worker). **List only — nothing published, uploaded, moved or shared.**
All paths relative to `~/workspace/projects/section-zero-blender/`. All movies 1280×720, 30 fps.
Frames/SHA-256 measured this job (ffprobe + sha256sum); loudness measured this job (ffmpeg loudnorm, integrated LUFS / true peak dBTP).

## Status in one line

Units 1–2 locked. Units 3, 4, 6 final, reviewed PASS, delivered to Hadi, **not locked** (he locks after watching).
Unit 5 v7 A/B/C rendered and reviewed, but **not final**: the landed Mean-arrow head disc (REV5 FAIL) splice is running,
and Hadi still picks line A/B/C. The joined 1–6 film therefore carries Unit 5 line A pre-splice and must be re-assembled
(stream copy) after the splice and his letter pick. **Cut 17 does not publish before his locks.**

## Movies

| Unit | File | Frames | Duration | Bytes | Loudness | SHA-256 |
|---|---|---:|---:|---:|---|---|
| 1–2 locked FINAL v2 | `units-01-02-final/Units-01-02-FINAL-v2.mp4` | 4,104 (U1 1,356 + U2 2,748) | 136.800 s | 30,574,848 | −14.61 LUFS, −1.91 dBTP | `ea5d1b7012324f1e3e7744a58e54dfc91ab9f5f6b09ca4201b943e766ccc42b5` |
| 3 v6 | `unit3-ravi-v3/deliver/Unit-03-Ravi-v6.mp4` | 4,084 | 136.133 s | 29,053,074 | −14.53 LUFS, −1.81 dBTP | `341e492e4e6acaa28b1612d973b2e3e62c492c3d4ccda9446ecac5af1892a056` |
| 4 v5 | `unit4-ravi-v2/deliver/Unit-04-Ravi-v5.mp4` | 1,962 | 65.400 s | 14,434,478 | −14.82 LUFS, −1.74 dBTP | `701916cb06d049a340d860aa0652aa1f1dd43803161784c077e75ab686541d7b` |
| 5 v7-A ⚠ pre-splice | `unit5-ravi-v2/deliver/Unit-05-Ravi-v7-A.mp4` | 3,236 | 107.867 s | 22,372,273 | −14.71 LUFS, −1.90 dBTP | `a9b94ea3e69c498b84459aca3d459f8b0114beeeb821ae2cf82a66cf8d21a0f3` |
| 5 v7-B ⚠ pre-splice | `unit5-ravi-v2/deliver/Unit-05-Ravi-v7-B.mp4` | 3,236 | 107.867 s | 22,372,796 | −14.73 LUFS, −1.89 dBTP | `73a6a0c612910a056f13c1fa0681c5a6c05742142a50539c3ac2f4e04fc695cd` |
| 5 v7-C ⚠ pre-splice | `unit5-ravi-v2/deliver/Unit-05-Ravi-v7-C.mp4` | 3,236 | 107.867 s | 22,372,411 | −14.73 LUFS, −1.89 dBTP | `2ac30944b5c5e36d96c3c4ea3efcfa62e12b70f9a3c478be4cf09f97dbfc67c4` |
| 6 v5b | `unit6-ravi-v2/deliver/Unit-06-Ravi-v5b.mp4` | 2,346 | 78.200 s | 9,383,521 | −14.77 LUFS, −1.90 dBTP | `d265726a9337d0dc38b4edb9da531bf1707a30f075ae3c87199c6119f495851e` |
| Joined 1–4 | `watch-all/out/Section-Zero-Units-01-04.mp4` | 10,150 | 338.333 s (5:38.333) | 74,106,700 | −14.6 LUFS, −1.8 dBTP (REV3) | `0abbfa32d1cb04e6c9f5c2639b8005978c0cf2d0f606e8fdcf5858bd3f4e3f89` |
| Joined 1–5 ⚠ line A, pre-splice | `watch-all/out/Section-Zero-Units-01-05.mp4` | 13,386 | 446.200 s (7:26.200) | 96,494,579 | −14.6 LUFS, −1.8 dBTP (REV5) | `8ba815ee71089f85b1b58c3664d9c2e0d2f6380d7b579c29c0b9c4b8b42d10ab` |
| Joined 1–6 ⚠ line A, pre-splice | `watch-all/out/Section-Zero-Units-01-06.mp4` | 15,732 | 524.400 s (8:44.400) | 105,889,944 | −14.65 LUFS, −1.76 dBTP | `1045432f4eedd41c096c712ec552148c669d1d96b0b11e9fb9f9f0c85848550c` |

Notes:
- Unit 5 picture is framemd5-identical across A/B/C; only the added line differs. **All three Unit 5 hashes and both
  joined hashes above change when the Mean-head splice lands** (expected `Unit-05-Ravi-v7-{A,B,C}b.mp4`); re-hash then.
- Joined chapters: 0:00 Unit 1 · 0:45.200 Unit 2 · 2:16.800 Unit 3 · 4:32.933 Unit 4 · 5:38.333 Unit 5 · 7:26.200 Unit 6.
  `watch-all/versions-upto.json` is current (U3 v6, U4 v5, U5 v7-A pending pick, U6 v5b); `watch-all/versions.json`
  is stale (U3 v4/U4 v3/U5 v2/U6 v2) and stays untouched until locks.
- Joined 1–6 is 105,889,944 bytes: Drive only, SHA-256 in the PR body (GitHub connector is UTF-8 text only;
  blends/FLAC/MP4 go to the Drive cut folder).

## Final scenes (for the Cut 17 package)

| Unit | Scene | Size | SHA-256 |
|---|---|---:|---|
| 3 | `unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend` | 20 MB | `a61a5be80de42cdcf7fe87afacce37402bce094fe0b8551ccb2f9c2fd44a3c7a` |
| 4 | `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-final.blend` | 1.8 MB | `8c54f9e85db4e67deddcbdd30f77673997ff579640c8334c702cc57e10a4ee68` |
| 5 ⚠ | `unit5-ravi-v2/project/Direction-05-Ravi-v7-w1.blend` (1.5 GB; input `Direction-05-Ravi-v7-final.blend` 1.3 GB) | — | not hashed: the Mean-head splice produces a new scene; hash that one |
| 6 | `unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend` | 36 MB | `9a607a80c86ff9dd0c1cb03eacb0d2cb534e106aba83726fd71e528aef53a382` |

Audio stems ready: Unit 5 mixes `unit5-ravi-v2/work/audio/u5-v7{A,B,C}-mix.wav` (−14.7 LUFS; beds identical across
A/B/C), Unit 6 `unit6-ravi-v2/v5-prep/u6-v5-mix.wav` (−14.7 LUFS; Unit 5 bed ends exactly at Unit 6's music in-point).

## Flags Hadi judges, per unit (from REV3/REV4/REV5/REV6)

- **Units 1–2:** locked/final. No flags.
- **Unit 3 v6 (REV3 PASS):** settled-cluster arrowheads read as small cones/dots at 400 px phone width (shafts carry
  direction); photo inset internal labels illegible at phone width, sharp full-res; re-rendered f1251–1392 not
  bit-identical to v5 (re-encode, RMSE max 2.54 levels, no visible step expected). Join 3→4 tip shift fixed
  (0.55% pixels >10 levels, was 1.88–2.9%).
- **Unit 4 v5 (REV4 PASS):** houseboat/cutter heads end-on under the cutter at f1000 read as ~4 px rings at phone
  width; heads under 14 px f19–169 and f613–1867 (honest world sizing); cutter on the tip reads ~25% small;
  photo inset labels illegible at phone width; settle brightness dip unchanged (whole-frame −4.7% around f540–580,
  recovers by f600).
- **Unit 5 v7 (REV5 FAIL on one item, rest PASS):** **FAIL — landed Mean-arrow head is a ~140 px gold disc
  f3050–3236 covering the grid centre, vanishing at the 5→6 join (5.43% pixels >10 levels).** Fix running
  (shrink into tip from ~f2972, gone by f3236); do not lock before the splice re-check. Flags: C-line word flag
  ("buries what sets" blurred every take — if he picks C, listening check/reword before shipping; A/B intelligibility
  not ear-checked in review); A05 heads below 14 px main frame (canoe/cutter/houseboat/speedboat) and several above
  30 px, cutter/houseboat overlap f2477; A1 grid f186–334 barely visible as a separate grid at phone width;
  two blank orange cards with leaders f450–500 (authored readout blanks? being checked); landed grid edge-on 9.54°.
- **Unit 6 v5b (REV6 PASS):** grid #14 hub 37.7 px off centre, 9.54° edge-on whole life f1–672 (inherited landing
  view; re-aiming breaks the join); grid #17 lines run to frame edges f2220–2346 (pull-back would shrink the house
  ending to 72%); far shot f1770–2100 houseboat ~16 px, labels ~3 px illegible, step head under 14 px f1706–2116,
  points ~1.3 px, houseboat named ~f1995 while tiny; copy head under 14 px f1806–2100; B13 heads under 14 px
  (canoe/galleon/longship 11.4 px, eight house heads 11.2–12.3 px, Mean 8.0 px); landing head smaller than v4b at
  f2244/2256 (earlier, longer exit). Unit 7 must start from v5b f2346, not v4b.
- **Joined 1–6:** join 5→6 picture step until the Unit 5 splice lands; carries line A pending his pick. All other
  joins bit-identical ±20 frames, no music gap/click, −14.6 LUFS.

## What remains before Cut 17

1. **Unit 5 Mean-head splice** lands → re-check landing + 5→6 join, re-hash Unit 5 A/B/C + new scene,
   re-assemble joined 1–5 and 1–6 (stream copy), deliver Unit 5 ×3 + joined film to Hadi.
2. **Hadi watches and locks** Units 3, 4, 5, 6 (record time + version each) and **picks line A, B or C**
   (if C: listening check/reword first). No lock request before he has watched.
3. **Refresh the stale Cut 17 prep docs**: `cut17-prep/CHECKLIST.md` and `inputs-final-TEMPLATE.json` still name
   U4 v4 / U5 v5 / U6 v4 (template: U3 v5, U4 v3, U5/U6 TBD placeholders). Fill `inputs-final.json` with the real
   finals above (U3 v6, U4 v5, U5 v7-<letter>b, U6 v5b; video/scene/stem/scene_src), remove every TBD/placeholder,
   re-hash. Confirm each final scene is re-timed 1..N with markers on cue frames (the `production` step enforces it).
4. **Build + QA** per `cut17-prep/CHECKLIST.md` (split steps, never `./run_cut17.sh` one-go for the final):
   assemble `--qa`, framemd5 = per-unit sources 0 mismatches, locked Units 1–2 prefix identical to Cut 16,
   loudness −14.8 ±0.5 LUFS / true peak ≤ −1 dBTP, music one continuous run per unit (volume only), joins watched
   and listened to, `verify.py --film` pass.
5. **Finalize**: production.json, master `Direction-Cut-17.blend`, README + AGENTS.md handoff, SHA256SUMS,
   guide files re-timed (SRT/Cues/Words), stems (Voice private, never in the public package).
6. **GitHub**: branch `ravi/direction-cut-17` stacked on `ravi/direction-cut-16`, one commit via the token helper
   (`~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py`), draft PR into cut-16; text/code/CSV/JSON/MD only,
   binary hashes in the PR body; read back head SHA + file list. Never force-push, never touch the previous Ravi's
   `ravi/*` branches.
7. **Drive**: folder plan below; read back and match SHA-256.
8. **Deliver** links + voice note to Hadi; update MEMORY.md + `~/memory/topics/section-zero.md`.

## Drive folder plan (create only, NO moves)

Root: "Workshop Outline — After 3.2 Quadrillion Tokens" (`1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv`).
Create everything in its final place from the start; never move (each move sends Hadi an approval card),
never delete, never share without his word.

```
<root>/
  Direction • Cut 17 • Units 01–06 • Production/     (new folder, created directly in root)
    Movies/    joined 1–6 film, per-unit finals U3/U4/U5(<letter>)/U6, SHA256SUMS
    Scenes/    final .blend per unit + master Direction-Cut-17.blend
    Guide/     Direction-Cut-17.srt, Cues/Words CSVs, Transcript.md
    Audio/     Mix-*.flac, music-bed + effects stems (Voice stem stays private, not uploaded here)
```

Unchanged files are server-copied from the Cut 16 folder ("Direction • Cut 16 • Units 01–06 • Production",
`1i95Wrab1tmaFsOjLFsf3p3Pi-RuJ1GtJ`), never moved. After upload: list the folder back and match every SHA-256
against this file / SHA256SUMS before reporting done.

## Gaps in this list

- Unit 5 final hashes, scene hash and joined hashes are **pre-splice** and will change; re-measure after U5-land.
- Unit 5 letter unpicked; joined film carries A meanwhile.
- Units 1–2 listed as the locked combined file only (per-unit Cut 16 package files not re-inventoried here).
- `cut17-prep/CHECKLIST.md` / `inputs-final-TEMPLATE.json` / `PLAN.md` are stale on versions (see step 3 above);
  their QA/publish steps still stand.
- No Drive/GitHub state was read or written for this list.
