# P097 — ASSETS ahead B046–B060 (OBSERVE/PLAN only)

Phase: OBSERVE/PLAN. Worker released after this document. No asset generation, no GitHub push, no Drive/HQ write, no message to Hadi in this phase.

## Objective (50–100 words)

List every picture asset the next three stretches B046–B050, B051–B055 and B056–B060 need, reuse approved assets first, and plan the missing ones so builders never wait on art: workshop plaques and tag chips, void labels, the 13-boat wire set, print recalls, and category labels, all inside-computer material per MATERIAL_PROGRESSION, phone-legible, with an ASSETS.md manifest builders can pull from.

## Timing

- Start: 2026-12-11 05:13:47 EST (America/New_York)
- End: 2026-12-11 05:16 EST approx (document written)
- Sources read: brief/P097.md (611 B), P072.md, P073.md, P074.md, B051-055.md v3 (49,811 B), B056-060_v2.2.md (62,854 B, Drive plans), MATERIAL_PROGRESSION.md, STANDARDS.md, plus P071-job.md OBSERVE/PLAN audit (live-head asset state at a7d3709) and brief-p071 B046-050 plan summary. Downloads in hidden_files/brief-p097/, sizes matched Drive.

## What P097 is / is not

- P097 brief: for next 2–3 stretches past those being built (start b046-050, b051-055, b056-060), list every asset, build missing ones, reuse approved first, inside-computer material per MATERIAL_PROGRESSION, Blender only own scripts never ChatGPT embedded, no cut MP4 plates, check each at phone size (edges, contrast, style consistency), push to job branch with ASSETS.md manifest (id, file, size, use, beat). Heavy renders via render_slot, ≤2 min holds.
- Branch name conflict to resolve with Ravi: P097.md says `muse/sz-assets-<stretch>`; HQ r-003 said `muse/sz-noema-assets-<stretch>`. Recommend HQ name (Noema-owned, no collision with Ravi asset branches), one branch per stretch, cut from live head at execute start. Do not push live branch, never force-push.
- Assets are media only. Placement/timing/motion/camera/style decisions stay in fragment JSON. No baked animated plates, no pixel patches.
- Material progression: B046–B048 refined/glass-like 3D workshop stage, B048 CRT transition, B049–B050 framed photographs, B051+ stage-4 line/wire forms inside computer. No ceramics in B051–B060; ceramics return B061 (not P097 scope). Wire yacht must be motor yacht, not sailing (approved since B009).

## Asset manifest plan (exists / missing / build)

### A. Shared axis plaques + tag chips — used B046–B060, owned conceptually b036-040 job 7

| id | file (planned) | use / beat | state |
|---|---|---|---|
| label-size | reuse `assets/opening/muse/b021-025/J0013-label-size.webp` | Size plaque B049–B051, B057 | EXISTS in root (P071 audit). Reuse by reference, do not remake. Verify dimensions ≥2× display. |
| label-history | `assets/opening/muse/b046-050/J-label-history.webp` | History plaque B049–B051, B057 | MISSING. IMG-T cream plaque, dark ink, cap ≥34px at 720p, contrast ≥7:1, rendered 2×, real alpha. Match label-size style exactly (same font/plate/padding) so recall reads as same object. |
| label-speed | `assets/opening/muse/b046-050/J-label-speed.webp` | Speed plaque B050–B051, B057 | MISSING. Same IMG-T spec as history. |
| chip-q | `assets/opening/muse/b046-050/J-chip-q.webp` | "?" 4th slot B046, B059 slot row ×4 | MISSING. Cream chip, cap ≥34px, ≥7:1. One asset reused 4× in B059, do not make 4 variants. |
| tag chips Size/History/Speed (B046 row) | reuse plaques above at tag scale if legible, else `J-tag-{size,history,speed}.webp` | B046 bracket row | CONDITIONAL. P071 rough plan builds own tag row. First test plaque reuse at display size; only make tag variants if cap <34px or style clash. Avoid duplicate label sets on screen. |

### B. Void / computer-space labels — IMG-T, NotoSans-Bold #F2EEF6, cap ≥34px, 2×, alpha, no-plate + plate variant each

Spec (B051-055 §0.3, B056-060 job 4): no plate only while keep-out holds (glyph box +0.35 cap clear of lines/glows/wires, ≥7:1 vs 95th-percentile pixel behind); otherwise backing plate void colour alpha ≥0.9, padding 0.35 cap. Every label ships BOTH variants so builders never wait.

| id | file | use / beat | state |
|---|---|---|---|
| label-houseboat-void | `b046-050/J-label-houseboat-void{,-plate}.webp` | B049–B051, B057 pair label | MISSING |
| label-boatness | `b051-055/J-label-boatness{,-plate}.webp` | B055–B056, reused B062 | MISSING. Defines void label style; same worker/spec as houseboat. |
| label-cutter | `b056-060/J-void-cutter{,-plate}.webp` | B057 pair | MISSING |
| label-home | `b056-060/J-void-home{,-plate}.webp` | B058 cue | MISSING |
| label-patrol | `b056-060/J-void-patrol{,-plate}.webp` | B058 cue + B060 category + B073 reuse | MISSING. One asset, three uses. |
| label-sport | `b056-060/J-void-sport{,-plate}.webp` | B060 category + B074 reuse | MISSING |
| label-staying-aboard | `b056-060/J-void-staying-aboard{,-plate}.webp` | B060 category | MISSING. Two words, widest label; check phone width/keep-out first. |
| label-transport | `b056-060/J-void-transport{,-plate}.webp` | B060 category + B075 reuse | MISSING |

Total void label files: 8 labels × 2 variants = 16 WebP. Batch in one IMG-T session for style consistency; contact-sheet them together.

### C. Wire boat set — stage 4, B053–B060

| id | file | use / beat | state |
|---|---|---|---|
| wire-mesh (houseboat, speedboat, cutter, motor yacht) | `b051-055/J-wire-mesh.json` | B053 procession, B058 cues | PARTIAL source: meshes exist for houseboat/speedboat/cutter/motor yacht per B051 plan; no wire JSON yet. Export polylines with own script, Blender `--disable-autoexec` only, never ChatGPT scripts. |
| wire-fleet (9 no-mesh boats) | `b051-055/J-wire-fleet.json` | B053 procession | MISSING. Generator from fleet spec table copied as data (length/beam/kind); carrack Muse-chosen galleon-class values marked Muse-made; runabout ≠ speedboat hull. |
| wire set merged | 13 boats matching 13 arrows | B053–B056 procession, B058 | MISSING as set. NOT ChatGPT 15: exclude catamaran/ferry/racing shell/tugboat, include carrack+speedboat. One grammar: 13 stations + sheer/waterline/keel + superstructure, one stroke weight, identity colours, houseboat #79E0DC / speedboat #EFA17E void swap. |
| wire raster fallback | `b051-055/J-wire-<boat>.webp` ×13, ~300×150 transparent | only if space3d polyline route fails | CONDITIONAL. Decide once with Ravi/orchestrator; do not build both routes fully. Existing ChatGPT wire PNGs 210×105 are soft/aliased and wrong set — do not reuse as final. |
| cabin fill polygon | in wire JSON (houseboat) or raster fill layer | B058 cabin lights up | MISSING. Needs fill-polygon support or fallback layer; flag to TOOL-3DLINE owner. |

### D. Photograph prints — recalls

| id | file | use / beat | state |
|---|---|---|---|
| print-b049 (B033 snapshot) | reuse `assets/opening/muse/b031-035/J0065-snapshot-6322.webp` | B049 lift | EXISTS. Reuse read-only, own asset id pointing at same src. |
| print2-b040 (B040 3D print) | `assets/opening/muse/b036-040/<J>-print2.webp` (owner b036-040 job 15) | B050, B056 recall | MISSING everywhere (P071 audit, Drive search 0). P097 must NOT fake it with B033 print. Options: (1) wait for b036-040 owner, (2) P097 builds it as snapshot of settled B039 map once that map exists, (3) rough pass framed card (Ravi r-004 approved no-B040-print rough). Manifest lists it BLOCKED with owner, not silently substituted. |
| framed card B050 | JSON-drawn, no raster asset | B050 rough | No asset needed; builder JSON. |

### E. Room / CRT — B046–B048

| id | file | use | state |
|---|---|---|---|
| room plate | root `room` asset `assets/opening/muse/set/room.webp` | B046–B048 background | EXISTS in root. Verify still visible at B046 identity frames (P071 execute step 1); no new asset unless covered/faded. |
| window-plate / room-extension | — | B048 dolly | MISSING, no Drive/root source. Rough pass JSON CRT rectangle/glow needs no raster. Only build if Ravi revives faithful dolly. |
| CRT stills | root crt-choice/fork/phosphor/sweep/llm | reference only | EXISTS as stills, no B048 sequence/mask, no crt.blend. BL-SEQ blocked; Ravi approved JSON CRT rough. No P097 Blender work unless Ravi reopens. |
| crt-screen glow/mask | JSON/plane3d, no raster | B048 | No asset; builder JSON. If a soft glow sprite is needed, one radial-gradient WebP `J-crt-glow.webp` 512×512, documented. |

### F. Data assets (text only, copied as data)

- 13 tip coordinates + identity colours: present in b031-035 word-map / identities data; builders copy as data, P097 manifest records source + colour table incl. void swap and B060 group colours sport #D679A8, patrol #5EB7E6, staying aboard #EAC56F, transport #73D3A7 (RGB, never raw BGR).
- Purpose regroup targets B060: data table, cruise ship excluded (13 boats).
- Voice clips B046–B060: already placed/owned by stretch jobs, NOT P097. Music: MUSIC-EXT not landed for range, NOT P097; manifest flags known-blocked so builders do not invent score.

## Execution checklist (different worker; ordered, pause/resume per row)

1. **CHK reuse audit** (15 min): at live head, verify label-size, snapshot-6322, room, CRT still dimensions/alpha; record px, display size, ≥2× rule pass/fail in ASSETS.md. Stop row if a reuse asset is <2× — remake at 2× instead of upscaling.
2. **IMG-T plaques** (20 min): label-history, label-speed, chip-q matching label-size style; export WebP alpha 2×; phone-size sheet.
3. **IMG-T void labels batch** (30 min): 8 labels ×2 variants, one session, same font/weight/tracking; sheet all 16 at 412×915 over void + over lines (plate variant).
4. **Wire mesh export** (30 min, render_slot if Blender): own script, `--disable-autoexec`, houseboat/speedboat/cutter/motor-yacht polylines to J-wire-mesh.json; sanity plot PNG per boat.
5. **Wire generator** (30 min): 9 spec boats to J-wire-fleet.json, merge 13-set in map order, identity colours, cabin fill polygon for houseboat; sanity sheet procession order.
6. **Route decision checkpoint**: space3d polyline vs raster fallback with Ravi/orchestrator once; if raster, export 13 WebP 300×150 and record decision in manifest. Waiting >2 min = pause row in doc, move to next asset row, resume later.
7. **Print2 status row**: confirm still missing/blocked or build only if B039 settled map exists; never substitute B033. Record owner/next step.
8. **Manifest + push**: ASSETS.md (id, file, size px+bytes, use, beat, source/reuse, variant, check result) on `muse/sz-noema-assets-<stretch>` per stretch (or single branch if Ravi prefers), heavy sheets to Drive review-clips, report HQ with branch+commit. No live-branch push, no force-push.

Estimates are budgets, IMG-T/wire have no median measurement in plans — label no-measurement in report, time every row real clock.

## Verification checklist (separate worker)

- V1 Manifest completeness: every manifest row file exists on branch, size matches, `sz_job.py assetcheck` clean for a test fragment referencing each id.
- V2 Phone legibility: contact sheet 412×915 + 1280×720, every label cap ≥34px at 720p (measure ink), contrast ≥7:1 ink-on-plate / void keep-out rule, edges clean alpha, no halo/fringe.
- V3 Style consistency: plaques match label-size; void labels one font/weight; wire set one grammar/stroke; colours exact hex table incl. swaps/group colours.
- V4 Wire correctness: exactly 13 boats matching arrows, motor yacht not sailing, runabout ≠ speedboat, carrack marked Muse-made, procession sheet readable at ~150×75 display.
- V5 Reuse integrity: reused srcs byte-identical references, no copied duplicates, print2 not faked, no ChatGPT script run, no MP4 plates.
- V6 Diff scope: only asset folders + ASSETS.md on asset branch; identity frames of live video unchanged.

## Risks / questions for Ravi

- Q1 branch name: `muse/sz-assets-<stretch>` (P097.md) vs `muse/sz-noema-assets-<stretch>` (HQ r-003)? Recommend HQ name.
- Q2 print2-b040 owner/timing: P097 builds after B039 map settles, or b036-040 owner keeps it? Rough pass proceeds without it per r-004.
- Q3 wire route: space3d polyline JSON (preferred, crisp) vs raster WebP fallback — one decision, builders blocked on it for B053.
- Push-back / perfection note: do not let builders remake plaques/labels per stretch. One asset set, one style, reused B046–B075; duplicate label sets were a named defect in B051/B056 plans. P097 exists to prevent that drift.
- B057 "age"→"history" voice retake is not an asset P097 can make; manifest flags mismatch until take arrives, plaque stays "History".

## Release

OBSERVE/PLAN complete. EXECUTE must be a different worker, starting with reuse audit + IMG-T plaques (unblocks P071/P072 builders first), then void labels, then wire set.

## EXECUTE log — first chunk (different worker)

- Start: 2026-12-11 05:15:05 EST; end: 2026-12-11 05:16 EST approx (America/New_York).
- Scope done: reuse audit + IMG-T plaques + ASSETS.md draft. No GitHub push
  (branch decision main/Ravi), no HQ write, no Hadi message, print2-b040 not faked.
- Reuse audit (live `muse/section-zero-polish`, read-only via GitHub MCP):
  label-size 557×302, 6,246 B, RGBA, cream #F8EFD8 / ink #3C3C26 /
  border #483E2C, cap ≈153px — REUSE. snapshot-6322 1134×532, 93,098 B, RGB
  no alpha — REUSE for print-b049. room.webp exists, 1,154,976 B, too large
  for MCP read: dimensions/alpha NOT verified, flagged in manifest (verify in
  checkout; do not claim ≥2× yet). CRT stills reference-only, not audited.
- Built in `hidden_files/p097-assets/` (generator `make_plaques.py`,
  NotoSans-Bold 212, lossless WebP alpha, H=302 matching label-size):
  J-label-history.webp 961×302 5,484 B; J-label-speed.webp 824×302 5,622 B;
  J-chip-q.webp 302×302 1,664 B. Contrast ink-on-cream 9.82:1 (≥7 ✓);
  cap ≈62px at display h=120/720p (≥34 ✓), ≥2× for display h≤151.
  Contact sheets `contact-sheet-1280.png` + `contact-sheet-phone412.png`
  checked visually against Size ref: same plate/ink/type style, legible.
- Manifest draft: `p097-assets/ASSETS.md` (ids, files, sizes, use/beat,
  reuse verdicts, blocked print2-b040/MUSIC-EXT, next chunks).
- Builder warning recorded: scale plaques by height; equal-width forcing
  would distort type (History is naturally wider).
- Next: void labels batch, then wire set; push only after branch decision;
  VERIFY by separate worker. This worker releases.

## EXECUTE log — void-label batch (different worker)

- Start: 2026-12-11 05:16:09 EST; end: 2026-12-11 05:17 EST approx
  (America/New_York). Scope: 8 void labels × no-plate/plate = 16 WebP only.
  No Hadi/HQ/GitHub writes, no push.
- Built in `hidden_files/p097-assets/` via `make_void_labels.py`:
  houseboat, boatness, cutter, home, patrol, sport, staying aboard,
  transport. NotoSans-Bold 106, ink #F2EEF6, asset cap 76px = 38px at
  720p display (≥34 ✓), 2×, lossless WebP alpha, padding 0.36 cap.
  Plate variant void #0A0A10 alpha 0.922 (≥0.9 ✓; hex is documented
  assumption, plans give no void hex). Contrast ink/void 17.24:1,
  plate-over-white worst 14.64:1 (≥7 ✓). No-plate keep-out ring measured
  alpha-0 clear on all 8. Widest staying aboard 424px display.
- Sheets `void-contact-sheet-1280.png` + `void-contact-sheet-phone412.png`
  visually checked over simulated rays: legible, plate occludes lines,
  no clipping. `ASSETS.md` updated with full table; machine manifest
  `void-labels-manifest.json` with sha256.
- Conflict flagged in ASSETS.md: P071 prep C cream-plaque
  `label-houseboat-void` vs this spec near-white void version — one id,
  integrator/Ravi picks, never register both.
- Next: wire set chunk, then manifest finalise + push after branch
  decision; VERIFY by separate worker. This worker releases.

## EXECUTE log — wire-set chunk (different worker)

- Start: 2026-12-11 05:16:55 EST; end: 2026-12-11 05:18 EST approx
  (America/New_York). Scope: 13-boat wire data local only. No
  Hadi/HQ/GitHub writes, no push.
- Built in `hidden_files/p097-assets/` via `make_wire_set.py`:
  `J-wire-mesh.json` (72,211 B, 4 mesh-source boats),
  `J-wire-fleet.json` (155,379 B, 9 spec boats), `J-wire-set.json`
  (226,678 B, merged 13 map order), `wire-manifest.json` (sha256),
  contact sheets 1280×1320 + phone 412×889, visually checked.
- Grammar: 13 stations + sheer/waterline/keel/chine + superstructure,
  length normalised 1.0, projection constants as data. Motor yacht
  (no sail), runabout ≠ speedboat, carrack Muse-made marked, excluded
  catamaran/ferry/racing shell/tugboat/cruise ship. Void swap
  houseboat #79e0dc / speedboat #efa17e; stroke contrast vs void
  8.5–13.5:1. Houseboat `cabin-fill` polygon for B058 included.
- Route decision: polyline preview renders cleanly, so raster fallback
  NOT built (documented in ASSETS.md + JSON meta); one route only.
- Honest limit: 4 mesh boats are procedural stand-ins
  (`source: mesh-pending`), .blend files not on this machine; mesh
  slice export still owed, schema-identical swap. Spec lengths/beams
  are documented estimates (fleet.py not local).
- Houseboat label conflict noted in ASSETS.md: void near-white vs
  P071 cream plaque, decision pending Ravi, never register both.
- Next: manifest finalise + push after branch decision; VERIFY by
  separate worker. This worker releases.

## VERIFY (separate worker, independent, no fixes)

- Start: 2026-12-11 05:17:55 EST; end: 2026-12-11 05:19 EST approx
  (America/New_York). Scope: local `p097-assets/` only. No Hadi/HQ/GitHub
  writes, no fixes made by this worker.
- **Overall: FAIL — not ready to push/integrate.** Built plaques, void
  labels and wire data are mostly legible and internally consistent, but
  manifest/branch/style/source-completeness items below fail. Rough-pass
  use by builders locally is reasonable; final asset-branch claim is not.

### Evidence (recomputed, not copied from execute logs)

- Files/dimensions/bytes: all 3 plaques, 16 void labels, 3 wire JSON,
  6 contact sheets, and 2 reuse-audit copies exist locally. Every
  ASSETS.md table row for a local file matches actual px and bytes
  (plaques 961×302/5,484 B, 824×302/5,622 B, 302×302/1,664 B; void
  labels 334–848 px wide as tabled; wire JSON 72,211 / 155,379 /
  226,678 B). Room row cannot be checked locally (no file, dimensions
  still unverified in ASSETS.md).
- Alpha: all 19 built WebP are RGBA, alpha extrema 0–255. No-plate void
  labels have alpha-0 outer ring (20 px ring max alpha 0, all 8); plate
  variants sample #0A0A10 at alpha 235/255 = 0.922 (≥0.9 ✓).
  label-size reuse copy RGBA 557×302/6,246 B; snapshot RGB
  1134×532/93,098 B, no alpha, as manifest says.
- Contrast recomputed: plaque ink #3C3C26 on cream #F8EFD8 = 9.82:1;
  void ink #F2EEF6 on #0A0A10 = 17.24:1; plate-over-white worst case
  14.64:1. All ≥7:1 ✓. Wire stroke colours vs void recomputed
  8.54–13.46:1 (≥3:1 graphics ✓), houseboat #79e0dc / speedboat
  #efa17e swap exact.
- Cap/ink: void label ink height at display (asset/2) = 35.5 px
  (cutter) to 53 px (patrol/staying aboard), all ≥34 ✓; widest
  staying aboard 424 px display. Plaque cap measured from ink rows:
  History/Speed cap ≈161 px asset (≈64 px at display h=120) vs
  label-size cap ≈154 px (≈61 px at h=120); chip-q ink 155 px asset.
  All ≥34 ✓, but see V3 style mismatch.
- Manifest sha: void-labels-manifest.json 16/16 sha256, size and bytes
  match files. wire-manifest.json 5/5 sha256/bytes match (3 JSON +
  2 sheets). Plaques and plaque contact sheets have **no sha256 in
  ASSETS.md** (word mentioned only for other manifests) — manifest
  incomplete. ASSETS.md status itself says LOCAL DRAFT, not pushed.
- Wire JSON: J-wire-set.json exactly 13 boats in map order
  canoe, kayak, galleon, yacht (display "motor yacht", kind
  motoryacht, no sail in sheet), runabout, coracle, longship,
  carrack (`muse_made:true`, source spec-muse-made), trireme,
  speedboat, houseboat, hovercraft, cutter. Excluded
  catamaran/ferry/racing shell/tugboat/cruise ship absent. Every boat
  has 13 stations; polylines 22–54, points 212–280; recomputed bbox
  matches stored bbox for all 13; mesh (4) + fleet (9) entries are
  byte-identical objects to merged set. Houseboat cabin-fill polygon
  present. Runabout ≠ speedboat in data and sheet.
  **Bug:** J-wire-mesh.json and J-wire-fleet.json `meta.count` both
  say 13 while actual boats are 4 and 9 — misleading to builders.
  **Source limit:** yacht/speedboat/houseboat/cutter are
  `source: mesh-pending` procedural stand-ins, not mesh exports;
  9 spec boats use documented estimates. Honest in ASSETS.md, but
  V4 final correctness is not yet met.
- Contact sheets viewed independently: plaque sheet legible at
  1280 and phone 412 widths; void phone sheet all 16 legible over
  simulated rays, plate occludes lines, no clipping; wire phone
  sheet 13 distinct readable hulls, cabin fill visible, motor yacht
  not sailing. Caveat: sheets are 1280×760 / 412×244 (plaques),
  1280×809 / 412×260 (void), 1280×1320 / 412×889 (wire) — legibility
  evidence, not 1280×720 / 412×915 frame proof.

### Checklist verdicts

- V1 Manifest completeness: **FAIL.** Local rows match, but ASSETS.md
  is draft/not on branch, plaque sha256 missing, room dimensions/
  alpha unverified, CRT stills unaudited, no `sz_job.py assetcheck`
  test-fragment run (needs branch/checkout).
- V2 Phone legibility: **PASS** (cap/contrast/alpha/sheets above;
  frame-size sheet caveat noted, does not block rough use).
- V3 Style consistency: **FAIL.** Void labels one style ✓, wire one
  grammar ✓, plaque colours/type ✓, but new plaques do not match
  label-size plate geometry: dark plate bbox inset ≈4 px from canvas
  edge vs label-size ≈24 px transparent margin; outer border visibly
  thicker in contact sheet at equal display height; cap ≈161 vs
  154 px asset. Plan required match label-size style exactly.
  Also houseboat label duplicate-id conflict (void near-white vs
  P071 cream plaque) still unresolved — register exactly one.
- V4 Wire correctness: **FAIL for final, PASS for rough.** 13-boat
  set/grammar/colours/readability pass; 4 mesh boats are stand-ins,
  spec values estimated, subset meta.count wrong.
- V5 Reuse integrity: **FAIL (incomplete).** label-size/snapshot
  reuse verified, print2-b040 not faked ✓, no MP4/ChatGPT script
  evidence; room reuse unverified and reuse-audit copies must not
  be committed as duplicates.
- V6 Diff scope: **FAIL / not verified.** No asset branch yet, so
  diff confinement and live identity frames cannot be checked.

### Fix jobs (next workers, in order)

1. P097-F1 plaque style: regenerate History/Speed/chip-q with
   label-size plate geometry/margin/border and cap matched; re-sheet
   at equal display height; add sha256 to ASSETS.md for plaques+sheets.
2. P097-F2 manifest/branch: resolve branch name + houseboat label
   owner with Ravi/main, verify room (+CRT if claimed) in checkout,
   push asset branch, run assetcheck on test fragment, check diff
   scope + identity frames (V1/V5/V6).
3. P097-F3 wire source: fix subset meta.count (4/9), replace
   mesh-pending 4 with mesh-sliced exports when .blend available,
   confirm fleet spec values against fleet.py/source; re-verify V4.
4. P097-F4 frame sheets: 1280×720 and 412×915 frame-context sheets
   for plaques/void/wire at builder display sizes.
5. Blocked, unchanged: print2-b040 (owner Q2), MUSIC-EXT — do not fake.

This verify worker releases. Fixes must be different workers; re-verify
after F1–F3 before any integrate claim.

## FIX F1–F4 (different worker, local only)

- Start: 2026-12-11 05:19:27 EST; end: 2026-12-11 05:21 EST approx
  (America/New_York). No Hadi/HQ/GitHub writes. Re-verify separate.
- F1 DONE: plaques regenerated matching label-size plate geometry
  (inset 24, border 8, cream inset 32, chamfer 23/15, cap 152–155 vs
  154, contrast 9.82:1). History 968×302/5,270 B, Speed 830×302/5,530 B,
  chip-q 302×302/1,522 B, sha256 in ASSETS.md + manifest.json.
  Contact sheets re-made equal display height at 1280×720 / 412×915.
- F2 PARTIAL (local part DONE): manifest finalised (`manifest.json`
  sha256/bytes all files, ASSETS.md fix section), houseboat decision
  recorded — void version is P097 owner, P071 cream is stage-specific
  alias needing Ravi pick/distinct id, never register both.
  Branch push, room/CRT verify in checkout, assetcheck, diff scope
  remain for main/Ravi checkout step (not local-fixable, not claimed).
- F3 PARTIAL: wire meta.count fixed mesh 4 / fleet 9 / set 13,
  wire-manifest refreshed. Mesh-pending 4 + spec estimates unchanged
  (need .blend/fleet.py), honestly marked, not faked.
- F4 DONE: frame-sheet-1280x720.png + frame-sheet-412x915.png,
  plaques/void/wire at builder display sizes, visually legible.
- Blocked unchanged: print2-b040, MUSIC-EXT.
- Next: separate re-verify worker; then main/Ravi branch+assetcheck.
  This fix worker releases.
