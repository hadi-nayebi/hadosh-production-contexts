# P071 — BUILD B046–B050 (workshop → computer)

Phase: OBSERVE only. Worker released after this document; no build, no GitHub push, no Drive/HQ write by this worker.

## Objective (50–100 words)

Build beats B046–B050 as rough visuals in fragment `b046-050.json` only: purpose needs a fourth number, the room has no perpendicular direction left, the camera steps through the CRT into the computer, and the B033/B040 photographs are recalled as size/history direction and then speed lifting arrows above and below the plane. Keep placed voice clips unmoved, use JSON plus assets only, eased meaningful motion, phone-legible labels, and objective checks passing for Ravi to verify and integrate.

## Observe timing

- Start: 2026-12-11 05:02:48 EST (America/New_York, real clock at worker start)
- End: 2026-12-11 05:04:56 EST (document written; ~2 min 08 s elapsed)
- Sources were downloaded to `hidden_files/brief-p071/` for local reading; sizes verified against Drive metadata except `final_script.json` (see Risks).

## Context gathered

### Drive brief: Section Zero/hq/brief/

| Source | Drive size (bytes) | Local size | What it establishes |
|---|---:|---:|---|
| `P071.md` | 3,869 | 3,869 | Job objective, execution list, verification list V-A…V-I, estimate build 45–75 min / verify 15–20 min, dependencies P066/P064/P068, lock = B046–B050 fragment(s) only |
| `B046-050.md` | 65,426 | 65,426 | Detailed v3 beat plan; §0v3 overrides older text; defects D1–D14, exported ids, job list 1–17, verification list, dependencies |
| `PLN-P062-full-video.md` | 29,175 | 29,175 | Full-video rough-pass context; P071 row B046–B050, script-estimate start 5:12.4, duration 34.9 s |
| `final_script.json` | 29,748 | 27,271 captured | Script rows B046–B050 below; JSON printed to stdout by the Drive CLI instead of saving to `--output`, captured and parsed as a 124-row list |
| `STANDARDS.md` | 28,102 | 28,102 | Pulses, pacing, cognitive load, motion, camera, phone legibility, audio, visual consistency, stretch checklist |
| `MATERIAL_PROGRESSION.md` | 11,962 | 11,962 | B036–B048 = refined/glass-like 3D stage; B048 transition; B049–B050 photographs inside the computer |
| `NOEMA_GUIDE.md` | 4,679 | 4,679 | Ravi supervision, where things live, three-way JSON/assets/player system, phase pipeline, quality bar, HQ reporting |
| `DISPATCH.md` | 24,719 | 24,719 | Document pipeline, fragment ownership/locks, one branch per stretch, render-slot limits, dispatch/merge/card rules |
| `ALLOCATION.md` | 2,541 | 2,541 | 9-worker lanes; forward build never below 3 slots; assets ahead; verify separate; waiting >2 min = pause and release |

Brief folder listing also showed `playbooks/` and P072–P074/P095–P097 docs; this OBSERVE worker did not read playbooks (PLAN phase should).

### Script rows (`final_script.json`, estimate clock)

- B046, start 312.39, dur 4.4, speech 3.6: “To give purpose a direction of its own, we’d need a fourth number.”
- B047, start 316.79, dur 6.5, speech 5.7: “Where could its arrow go? There’s no direction left in this room that’s perpendicular to all three.”
- B048, start 323.29, dur 7.03, speech 3.6: “Let’s step inside the computer and look at our map another way.”
- B049, start 330.32, dur 9.7, speech 8.3: “Remember this photograph? We gave each boat word two numbers. One for size, one for history. Together they gave the word a direction.”
- B050, start 340.02, dur 7.27, speech 6.1: “Then we gave speed its own axis. That third number lifted some arrows above the plane and sent others below it.”

These are **not** the placed fragment times (see Current state). `PLN-P062-full-video.md` uses the same estimate clock (5:12.4–5:47.3).

### Beat plan (`B046-050.md`, v3, older scene clock)

- §0v3 overrides older sections. Exported ids include `space-void`, `cam-void` (key `b050-end`), `void-origin`/`void-halo`, 13 `ray-<boat>`/`tip-<boat>`, `axis-size/history/speed`, `plane-grid`, `plaque-*-void`, `label-houseboat-void`, `print-b049`, `print-b050` (= asset `print2-b040`), `tag-q-comma`/`tag-q`, `axes-b047`, right-angle marks, `q-b048`, `crt-seq`, `crt-mask`.
- Visual story: B046 tag gains comma + “?” slot; B047 three perpendicular axes + right-angle marks; B048 nodal-yaw then dolly through CRT glass, dot continuity into void; B049 B033 print registered at origin, lift to 13 rays with size/history axes/plaques and houseboat label; B050 orbit reveals speed axis/plaque, B040 print, tips lift above/below plane.
- Colour decision §0v3.4: void `ray-houseboat` = #79E0DC, `ray-speedboat` = #EFA17E (swap identity hexes to keep workshop hue families).
- 7 pulses in plan: fourth, perpendicular, three, size, history, direction, plane; `at` = stressed onset − 0.17, peak −40…0 ms, spacing/rest rules in STANDARDS.
- Plan scene times run B046 293.778–B050 327.045, with node keys film-local = scene − 2.133. These predate the placed P068 beat clock in the fragment and must be re-based in PLAN, not copied blindly.
- Plan dependencies: b036-040 (room plate, rays/labels, B040 print, axis-word set job 7, `cam-b036`), b041-045 (`tag-b041`, houseboat), b031-035 (B033 print), TOOL-3DLINE, MUSIC-EXT. Rows touching other stretches are marked lock b036-040 / b041-045 / root.

## Current fragment / voice state (GitHub, read-only)

- Repo `hadi-nayebi/hadosh-production-contexts` is readable through the GitHub connector. Live branch `muse/section-zero-polish` head at observe time: `a7d37094af2aa04608d347dd7962dc69fc141e80` (2026-12-11T09:59:18Z, tools/sz_job integrate fix). Previous commit `7b9932f` integrated two voice modes (J0087).
- Fragment path: `section-zero/muse-polish/system/scenes/section-zero/b046-050.json`, 10,983 bytes in the directory listing, SHA reported by connector `a63f7a6267052cfcde8a10aaa725d0c53f90a27d`.
- Fragment keys: `_readme`, `stretch`, `beats`, `nodes`, `signals`, `cues`, `tracks`, `assets`, `audio_runs`.
- `nodes`, `signals`, `cues`, `tracks` are all empty objects. No visual build exists in this fragment yet.
- `assets` holds exactly 5 voice assets: `ravi-b046`…`ravi-b050`, src `assets/audio/voice/placeholder-ravi/B04x_voice.wav` / `B050_voice.wav`, each with sha256 and a note naming Ravi TTS placeholder, duration, 48 kHz 24-bit mono, −20.1 LUFS, P064/J0084 MANIFEST.
- `audio_runs.voice-b046-050` places 5 clips, gain 0.861, each 0.10 s after beat start. **Do not move them** (HQ assignment):
  - `voice-b046` 297.085–300.485; beat B046 296.985–301.281
  - `voice-b047` 301.381–306.582; beat B047 301.281–307.379
  - `voice-b048` 307.479–311.079; beat B048 307.379–311.875
  - `voice-b049` 311.975–320.094; beat B049 311.875–320.891
  - `voice-b050` 320.991–326.991; beat B050 320.891–329.091
- Beat clock total B046–B050: 296.985–329.091 (32.106 s). Beat timing notes say measured line + gap from P068/J0107 (B050 gap 2.20 s, others 0.90 s).
- Neighbours, same directory: `b036-040.json` (7,245 bytes; B036–B040 240.145–271.645; nodes/signals/cues/tracks/assets empty, no audio_runs), `b041-045.json` (6,573 bytes; B041–B045 271.645–296.985; likewise empty), `b051-055.json` (11,200 bytes; B051–B055 329.091–366.444; nodes/signals/cues/tracks empty, 5 voice assets, 5 voice runs). So B045→B046 and B050→B051 beat boundaries are contiguous, but the preceding visual stage (room/tag/rays) is not present in b036-040/b041-045 fragments at live head.
- Fragments present run b001-005 … b102-107 in `system/scenes/section-zero/`; earlier stretches b001-035 have large node content, b036 onward are currently beat/voice shells.
- Tools present in `section-zero/muse-polish/tools/`: `validate_scene.py`, `sz_job.py`, `render_slot.sh`, `split_scene.py`, `split_config.section-zero.json`, `scene_motion.py`, `measure_mix.py`, `voice_variants.py`, among others. Validator named in plans: `tools/validate_scene.py` (relative to muse-polish). This worker did not run it (OBSERVE only, no checkout).

## Standards that apply

- Three-way split (NOEMA_GUIDE §2, HQ r-001): generic player; JSON holds every decision; assets hold media. No pixel patches, baked animated plates, ChatGPT cut MP4 as plates, or ChatGPT embedded Blender scripts.
- Rough visuals OK tonight; objective defects must pass (PLN-P062, NOEMA_GUIDE §4): no still picture >3 s, no pops/stop-start, eased meaningful motion, camera peak ≤6 px/frame at 1280×720, push-in ≤4 %/s, ≥1 s settled around camera moves.
- Labels: cap ≥34 px at 720p target, 27 px hard floor; contrast ≥4.5:1 floor, ≥7:1 target over imagery via solid plaque; graphics ≥3:1; leaders to named objects; checked at 412×915 phone size (STANDARDS §6).
- Pulses: only on spoken on-screen nouns, peak −40…0 ms before stressed syllable, ≥0.5 s apart (plan uses ≥0.83 s rest), never two at once, +10% scale, no colour change (STANDARDS §1).
- Pacing/audio: sentence gaps 0.6–1.2 s, unit boundary 1.5–2 s; no time-stretching voice; final mix −14±1 LUFS, TP ≤−1 dBTP, music ≥10 LU under voice; no SFX except shutter at B033/B040 (STANDARDS §2, §7). Placed voice gaps in fragment are fixed by P068 and must not be moved by P071.
- Material progression: B046–B048 refined/glass-like 3D workshop stage; B048 CRT transition; B049–B050 photographs then lines/plane inside computer; one evolving object, hue-family continuity for houseboat/speedboat.
- Pipeline: one job document, one phase per worker, PLAN writes execution + verification checklists, EXECUTE by a different worker, VERIFY by another, CONDENSE one screen; waiting >2 min = pause in doc and release; time every phase America/New_York; heavy files to Drive, never git; never push `muse/section-zero-polish`, never force-push; Ravi integrates.

## Risks / open questions for Ravi

1. **Three clocks.** final_script/P062 estimate start B046 312.39; B046-050 plan scene B046 293.778 (node keys −2.133); placed fragment P068 clock B046 296.985, voice 297.085. PLAN must state the single conversion used for every key/cue/pulse and re-measure word onsets on the placed Ravi clips. Plan pulse times and job-row times cannot be copied as-is.
2. **Branch name.** HQ r-001 / NOEMA_GUIDE say `muse/sz-noema-b046-050`; `P071.md` and `B046-050.md` say `muse/sz-b046-b050`. This worker assumes HQ/Noema branch wins; Ravi to confirm before EXECUTE creates a branch.
3. **Fragment grouping.** B046-050 plan §0v3.1 says B046–B048 belong to b045-048 and B049–B050 to b049-052 after regrouping, but live repo and HQ assignment use `b046-050.json` only. PLAN should confirm no regrouping (P017) is expected inside P071.
4. **Prerequisites not in live fragments.** b036-040 and b041-045 fragments have empty nodes/assets at live head, so room plate, `cam-b036`, `tag-b041`, axis plaques, prints (`print2-b040`, B033 snapshot) and rays may live in root, another branch, or not yet exist. PLAN must locate each dependency by path/id at the chosen base head, or scope P071 to what can be built fragment-only without foreign locks. This is the main blocker risk for a full build.
5. **TOOL-3DLINE / MUSIC-EXT status unknown** from brief alone. B047–B050 plan rows depend on TOOL-3DLINE (R3–R35) and music phrase boundary; PLAN must verify what the generic player already supports (space3d, q-drive, glass mask, plaques) versus fallback 2D JSON.
6. **Voice variants.** Fragment voice_mode is Ravi placeholder with Hadi takes named in beat notes; live head just integrated two voice modes for earlier beats. PLAN must confirm whether P071 keys/pulses are timed to Ravi clips only and whether hadi variants for B046–B050 are in scope or a later P063-style job. Clips must not move either way.
7. **Asset sources unverified.** CRT blend, workshop plate/room-extension, pins/identities data, print captures: named in plan, not inspected in repo by this worker. PLAN must verify existence, licence/source handling (data as text only, own Blender scripts, `-Y`), render cost gate for CRT sequence (Eevee, frame-1 >20 s stop, 4×60 chunks), and where heavy outputs go in Drive.
8. **`final_script.json` size mismatch.** Drive metadata 29,748 bytes; CLI stdout capture 27,271 bytes, parses cleanly as 124 rows. Likely re-serialisation by the connector, but PLAN should not treat local copy as byte-identical source.
9. **Estimate spread.** P071.md estimates build 45–75 min; B046-050 v3 estimate ≈23:29 plus fixes, excluding BL-SEQ (≤80 min ceiling) and dependencies. PLAN should re-estimate after dependency check, with render-slot waits pausing/releasing.

## Proposed PLAN-phase checklist (not execution)

- [ ] Confirm with Ravi (HQ question only if needed): branch name, fragment grouping, voice-variant scope.
- [ ] Re-read `brief/playbooks/` (COMMON, OBSERVE, PLAN, COMPOSITE, REVIEW, CONDENSED + JSON-M/JSON-P/IMG-T/BL-SEQ as applicable) and record playbook + target time per planned step.
- [ ] Fix base head: record live `muse/section-zero-polish` SHA at PLAN start; list root scene includes and confirm `b046-050.json` is the included fragment; check split_config stretch definition.
- [ ] Dependency audit table: for each plan job 3–11, locate required node/asset/tool at base head (path + id), mark present / absent / foreign-lock, and decide fragment-only fallback or pause.
- [ ] Clock conversion sheet: placed beat/voice times (fragment) as master; convert every plan event/pulse from plan scene time; list word onsets to measure on placed clips (fourth, perpendicular, three, size, history, direction, plane) with JSON-P method.
- [ ] Write EXECUTION checklist as atomic/composite steps, each naming playbook, lock, files touched (fragment only unless Ravi approves foreign lock), asset outputs and Drive locations for heavy files.
- [ ] Write VERIFICATION checklist mapped to P071 V-A…V-I and B046-050 §9, re-based to placed clock: validator 0/0/0, assetcheck, contact sheets 1280×720 + 412×915, still/pop/jump JSON-first checks, label cap/contrast, pulse timing, audio gaps/ASR, diff scope, rough-visuals card text.
- [ ] Render plan: what is JSON-first vs pixels, CRT sequence frame-1 gate and chunking, render_slot use, ≤2 min holds, pause/resume points.
- [ ] Risks, estimate with medians/no-measurement labels, and explicit stop/report triggers (>10 min stuck = HQ question; render frame >20 s = stop).
- [ ] Release after PLAN; EXECUTE must be a different worker.

---

# P071 — PLAN phase (different worker, release after this section)

## Plan timing and sources read

- Start: 2026-12-11 05:05:25 EST. End: 2026-12-11 05:08:15 EST (~2 min 50 s elapsed).
- Read in full: this OBSERVE doc; `brief-p071/P071.md`; local fragment `brief-p071/repo-b046-050.json`; Drive connector doc.
- Playbooks read from Drive `Section Zero/hq/brief/playbooks/` (folder id `132IZEfwhcgoINGkw_z5P79upqB1ukYAZ`, downloaded to `hidden_files/playbooks/`, sizes matching Drive): COMMON, PLAN, COMPOSITE, OBSERVE, REVIEW, CONDENSED, JSON-M, JSON-P, JSON-1, LABEL-EDIT, PULSE-ADD, IMG-T, IMG-C, BL-SEQ, RND-R, PUSH-INTEGRATE, CUE-RETIME, plus target/median lines of ASSET-*, ATOMIC_MEDIANS, AUD-*, BL-S. PLAN playbook clock-check and baked-asset check applied below.
- Beat plan `B046-050.md` read by targeted extraction (§0v3, dependencies, job list 4–12, verification, clocks), not every older overridden section. STANDARDS/material/guide facts taken from OBSERVE (already verified there).
- Read-only GitHub at live head `a7d37094af2aa04608d347dd7962dc69fc141e80` (`muse/section-zero-polish`, unchanged at plan time): root scene, b031-035, b036-040, b041-045 fragments, `system/compiler/v2/SPACE3D.md`, `tools/split_config.section-zero.json`, `system/scenes/assets.manifest.json` (copies in `hidden_files/audit/`). Note: `search_code` searches the default branch and returned 0 for all dependency ids; that is **not** evidence about the live branch — all live-branch claims below are from ref-pinned `get_file_contents` reads.
- No build, no branch, no GitHub push, no Drive/HQ write in this phase.

## Dependency audit (where each prerequisite actually lives now)

| Prerequisite | Actual state at live head / Drive | Evidence | Consequence |
|---|---|---|---|
| Room plate | **Present in root**: node `room` (image, asset `room` = `assets/opening/muse/set/room.webp`, box 1280×720, camera `push`, "never moves"); plus `table` group and many `centered-room-*`/`room-clean-*` assets. No `window-plate`/`room-extension` found in Drive name search or root assets. | root.json `root.children[0]`, assets | B046–B048 can overlay on inherited room **if** it is still visible at 297–312 (EXECUTE step 1 must render identity frames; root groups may cover/fade it). No window-plate asset to reuse. |
| `cam-b036` | **Missing.** Root `cameras` contains only `_readme` + `push`. No `cam-b036` in root/b036-040 (empty). | root.json cameras; b036-040 nodes/assets = 0 | Faithful B048 start pose (cam-b036 end key) impossible. Rough pass must define its own push in-fragment and accept a possible join discontinuity at B045→B046, measured in VERIFY. |
| `tag-b041` | **Missing.** b041-045 nodes/assets/signals/cues/tracks all empty; no tag node in root audit ids. | b041-045.json | B046 comma+`?` cannot edit the real tag. Rough pass builds its own tag chip row in b046-050 (Size/History/Speed/?) — a stand-in, labelled rough. |
| Axis plaques | **Partly present**: root asset `label-size` (`assets/opening/muse/b021-025/J0013-label-size.webp`), `label-longer-history`, `label-more-recent`. `label-history`/`label-speed` **missing** (b036-040 job 7 not landed). | root assets | Make own IMG-T plaques History/Speed (+ houseboat, `?`) in stretch asset folder; reuse `label-size` by reference or re-point own asset id at same src. |
| B033 print (B049) | **Present**: b031-035 asset `j0065-snapshot-6322` = `assets/opening/muse/b031-035/J0065-snapshot-6322.webp`; root also `snapshot-6322`; b031-035 owns `snapshot`/`word-map` subtrees and 13 `ray-<boat>` nodes. | b031-035.json assets/nodes; split_config nodes | Reuse read-only: own fragment asset `print-b049` pointing at same src (no foreign-fragment edit). Ray endpoint/colours can be copied as data from b031-035 word-map. |
| B040 print (B050) | **Missing.** No `print2-b040` in live fragments/root; Drive name search `print2` = 0. b036-040 empty. | audit grep; Drive search | Faithful B050 photo recall impossible. Do **not** fake it with the B033 print. Rough pass: framed axes/plane card for B050 (no photo claim), or wait for Ravi/b036-040. Ravi decision Q2. |
| Rays / labels (void) | Earlier rays present in b031-035 (13 boats, houseboat teal / speedboat amber variants). No `space-void`, `ray-*` void nodes, `axis-*`, `plaque-*-void` anywhere live. `pins.json`/`identities.py` not found by Drive name search. | b031-035 ids; audit grep | Build void rays in-fragment from b031-035 coordinates/colours as data; apply §0v3.4 swap houseboat #79E0DC / speedboat #EFA17E. |
| TOOL-3DLINE | **Player support landed, scene use has not.** `SPACE3D.md`: space3d built by J0040/P032 to TOOL-3DLINE v1.3; supports spaces (lookat/orbit/basis, drive=q), prims incl. `rightAngle`, `grid`, heads, halo strokes, `anchor` image plaques, `plane3d`. But **zero** `space3d`/`spaces` occurrences in root + b031/b036/b041 fragments, and fragment schema is `{beats,nodes,signals,cues,tracks,assets}` — where a fragment-owned top-level `spaces` dict goes is unproven. | SPACE3D.md; grep counts = 0 | EXECUTE step 2 is a 10-min spike: add minimal space+space3d node in fragment only, run validator/player. If it needs a root `spaces` edit, that breaks fragment-only lock → stop that row, HQ question to Ravi, use 2D fallback (precomputed JSON path/track projection, still JSON-only decisions). |
| MUSIC-EXT | **Not landed for this range.** Root score runs score-1…score-7 end at 240.145; no score audio over 296.985–329.091. MUSIC-EXT_v2.md exists in Drive (31,617 B, 2026-12-11 05:05 UTC) as a plan doc. | root audio; Drive search | P071 must not invent music or edit root audio. VERIFY V-F music item = known FAIL/blocked by MUSIC-EXT, reported, not hidden. Voice-only rough pass. |
| CRT sequence / blend | No `crt.blend` found in Drive name search. Root has CRT still assets (`crt-choice`, `crt-fork`, `crt-phosphor`, `crt-sweep-00…16`, `crt-llm.svg`) from earlier beats, no B048 sequence/mask. | Drive search; root assets | BL-SEQ faithful path blocked (no model, no cam-b036 pose, render cost). Rough pass: JSON CRT screen rectangle/glow + eased scale push to dot (2D/plane3d), no Blender. Ravi decision Q2 if he wants BL-SEQ instead. |

**Honest verdict:** a faithful B046-050 v3 build in one fragment is **impossible today** — the preceding stretches it stands on (b036-040 room/rays/plaques/print, b041-045 tag) are empty shells, and B040 print, cam-b036, label-history/speed, MUSIC-EXT score and CRT model do not exist in live/Drive. What *can* be built fragment-only is the smallest rough-visual version below, passing objective defects, clearly carded rough, with stand-ins named. That matches HQ "rough visuals OK, fragment only" but deviates from B046-050.md jobs 5–8/11 in method; Ravi should confirm (Q1–Q3) — EXECUTE can proceed on the rough scope without waiting only if Ravi's HQ rough-pass instruction is taken as covering stand-ins; otherwise blocked on his reply.

## Clock conversion sheet (master = placed fragment clock)

Placed beats/voice are master and **voice clips do not move**: B046 296.985–301.281 (voice 297.085–300.485), B047 301.281–307.379 (301.381–306.582), B048 307.379–311.875 (307.479–311.079), B049 311.875–320.891 (311.975–320.094), B050 320.891–329.091 (320.991–326.991).

| Beat | final_script estimate | B046-050 plan scene | Placed (master) | Placed − script | Placed − plan |
|---|---|---|---|---|---|
| B046 | 312.39–316.79 | 293.778–297.578 | 296.985–301.281 | −15.405 | +3.207 |
| B047 | 316.79–323.29 | 297.578–303.045 | 301.281–307.379 | −15.509 | +3.703 |
| B048 | 323.29–330.32 | 303.045–~310.10 | 307.379–311.875 | −15.911 | +4.334 |
| B049 | 330.32–340.02 | ~310.10–319.40 | 311.875–320.891 | −18.445 | +1.775 |
| B050 | 340.02–347.29 | 319.40–327.045 | 320.891–329.091 | −19.129 | +1.491 |

- No single offset converts any source clock: durations differ per beat (placed B048 is 4.496 s vs plan ~7.1 s; B050 placed has a 2.20 s tail gap). **Method: re-anchor every event to its beat/voice cue, never copy absolute plan/script times.** Each key is written as beat-relative (e.g. `B049.voice+1.20`) in the job doc and converted once to placed seconds in JSON; cues named `say-<word>-b04N` in fragment `cues` so a retime is a few numbers (P071 objective).
- Event re-basing rule: plan event at fraction *f* of its beat's speech window → placed voice start + *f* × placed voice duration, then clamp to standards (≥0.2 s before naming word, ≥1 s settled after camera moves, no still >3 s). B048 camera must fit 307.379–311.875 with ≥1 s settled before B049 print entry: push 307.6–310.6, settle 310.6–311.9. B050 tail 326.991–329.091 is a hold: slow orbit drift/plane shimmer only, no new primary event.
- Pulses (JSON-P playbook): in EXECUTE, forced-align the **placed** Ravi clips (`assets/audio/voice/placeholder-ravi/B04x_voice.wav`) with vosk/whisper, refine onsets by energy rise (30% above local min; stress=2 where needed), scene onset = clip start + onset. Words: fourth (B046), perpendicular + three (B047), size + history + direction (B049), plane (B050). Signal `at` = onset − 0.15 attack − 0.02 peak lead; +10% scale, no colour change; check ≥0.5 s spacing, never two at once. If alignment tooling is absent on Noema's machine, estimate onsets from waveform envelope in Python and label them estimated in the report — do not copy plan pulse times.
- Node-local clocks: any space3d/sequence node gets `clock` identity to film time unless the spike proves otherwise; PLAN playbook CND-1 example (2.133 s offset) must not be assumed here.

## Chosen approach (rough, fragment-only)

One COMPOSITE execute job on branch **`muse/sz-noema-b046-050`** (HQ name wins over docs' `muse/sz-b046-b050`), cut from live head at execute start (record SHA; plan-time head a7d3709). Touch **only** `section-zero/muse-polish/system/scenes/section-zero/b046-050.json` plus new assets under `system/scenes/assets/opening/muse/b046-050/` and job docs under `section-zero/jobs-noema/`. No root, neighbour-fragment, player, or voice-clip edits. Visuals: B046 own tag row gains comma+`?`; B047 three axes + right-angle marks over room; B048 JSON CRT push to centred dot, fade to void; B049 real B033 snapshot print grows, lifts to 13 rays + size/history axes/plaques + houseboat label; B050 orbit-equivalent (space3d if spike passes, else 2D projection keys) reveals speed axis/plaque, tips lift above/below plane, framed card instead of missing B040 print. Every beat has eased motion; no still >3 s.

Effectiveness metric (PLAN playbook): BEFORE = 0 visual nodes, 32.106 s of voice over inherited/empty picture; AFTER = validator 0/0/0, still-gap ≤3.0 s, label cap ≥34 px & contrast ≥4.5:1, pulse peak −40…0 ms, diff confined to fragment+own assets. Measured by validator + JSON-first script + contact sheets in VERIFY list.

## EXECUTION checklist (ordered; different worker; each row = one atomic/composite step)

1. **CHK / identity baseline** (REVIEW/RND-R, target 15 min): checkout live head, record SHA, render warm-PNG frames at 296.9/301.3/307.4/311.9/320.9/329.0 (1280×720 + 412×915) to see inherited picture; decide overlay-vs-own-room-plate; save sheets to Drive review-clips. Stop/report if picture at B046 is not room-like.
2. **JSON-M spike: space3d in fragment** (target 10 min): minimal `spaces`+`space3d` test in fragment only; validator + one frame. Pass → use space3d for axes/rays/orbit. Fail/root-edit needed → 2D fallback, note deviation, HQ question to Ravi (do not edit root).
3. **IMG-T plaques** (target 20 min): make `label-history`, `label-speed`, `label-houseboat-void`, `chip-q` cream plaques, cap ≥34 px at 720p, contrast ≥7:1 on plate; assets in `assets/opening/muse/b046-050/`; reuse root `label-size` src for Size.
4. **JSON-M B046 tag** (median 0:22 edit + checks; budget 15 min): nodes `tag-row-b046`, chips Size/History/Speed, `tag-q-comma`, `tag-q`; bracket slide + slot entry re-based to B046 voice, decelerate, 67 ms stagger; pulse target = `tag-q`.
5. **JSON-M B047 axes** (budget 20 min): `axis-size/history/speed` lines from common origin + plaques + `rightAngle` marks (space3d) or 2D paths; draw-on in pre-voice gap, marks before "perpendicular"; one speed axis only; dim nothing foreign.
6. **JSON-M B048 CRT push** (budget 25 min): `crt-screen-b048` glow/rectangle + `void-origin` dot; one eased q track 307.6–310.6 (trapezoid/standard, peak ≤6 px/frame, push ≤4%/s), room/tag fade as screen fills, settle ≥1 s; no hard cut, no BL-SEQ.
7. **JSON-M B049 print+lift** (budget 30 min): asset `print-b049` → `assets/opening/muse/b031-035/J0065-snapshot-6322.webp`; print grows from dot ≥90% width, then lift to 13 `ray-<boat>` (coords/colours copied as data from b031-035, houseboat #79E0DC / speedboat #EFA17E), size/history axes+plaques, plane grid, houseboat label with leader/keep-out; fan ≥540 px.
8. **JSON-M B050 speed/lift** (budget 25 min): reveal `axis-speed`+plaque, framed axes card (no fake B040 photo), 13 tips lift above/below plane with 30 ms stagger, slow drift through 2.20 s tail; end pose documented for B051 (0 px jump target, nodes stay owned here).
9. **JSON-P pulses** (median 0:42 + alignment; budget 20 min): align placed clips, write 7 signals + scale `add` entries per clock sheet; spacing/overlap script check.
10. **RND-R self-check + fix loop** (budget 20 min): validator, assetcheck, contact sheets, JSON-first still/pop/label/pulse checks (VERIFY list below, self-check only); fix objective FAILs in same run; upload frames/clip to Drive `Section Zero/review-clips/`; report to HQ with branch+commit, times, known rough items. **No integrate** — Ravi verifies/integrates; never push `muse/section-zero-polish`, never force-push.

Total execute estimate: ~3 h elapsed incl. renders/waits (vs P071.md 45–75 min, which assumed prerequisites existed). Waiting >2 min on render/lock = write resume step, mark PAUSED, release (COMMON).

## VERIFICATION checklist (separate worker; P071 V-A…V-I re-based)

- V-A: `python3 tools/validate_scene.py system/scenes/section-zero-b001-035.final.json` (from muse-polish) = 0 errors / 0 warnings / smoothness 0.
- V-B: `sz_job.py assetcheck` — every referenced asset exists on branch, incl. reused snapshot/label-size srcs.
- V-C: warm-PNG contact sheet ≤40 frames (start/mid/end + every key event), 1280×720 **and** 412×915; reviewer looks at every frame.
- V-D: JSON-first + frame-diff: no still >3.0 s, no opacity step >0.32/frame, no jump >12 px/frame at 30 fps, camera peak ≤6 px/frame.
- V-E: every word cap ≥34 px at 720p (27 floor = FAIL here, plaques are ours), contrast ≥4.5:1 sampled incl. grade; leaders present.
- V-F: voice continuous, clips unmoved (times/gain byte-identical to plan-time fragment), gaps as placed; music = **known blocked** (score ends 240.145, MUSIC-EXT not landed) — report as FAIL-blocked, not pass. ASR recovers lines if tooling exists.
- V-G: 7 pulses, peak −40…0 ms vs measured onsets, ≥0.5 s apart, none simultaneous, only on named on-screen nouns.
- V-H: diff confined to b046-050.json + own assets/job docs; identity frames before 296.985 and after 329.091 unchanged; B050 end pose = documented B051 start pose.
- V-I: card/report says "rough visuals", lists stand-ins (own tag, JSON CRT not BL-SEQ, no B040 print, no music) — objective V-A…V-H (except music) must PASS.

## Risks / questions for Ravi

- Q1: Confirm rough stand-in scope above vs waiting for b036-040/b041-045 to land first (faithful path). Plan recommends rough now, faithful rework later as fix jobs.
- Q2: B050 without B040 print and B048 without BL-SEQ/crt.blend — accept framed-card + JSON CRT for rough pass?
- Q3: If space3d needs root `spaces`, may Noema edit root additively, or stay 2D fallback fragment-only? Plan defaults to fallback.
- Branch name assumed HQ `muse/sz-noema-b046-050`; fragment grouping assumed live `b046-050.json` only (no b045-048/b049-052 regroup).
- Inherited picture at 296.985 unknown until EXECUTE step 1; if room is covered/faded by earlier groups, own room plate node may double the room — identity frames decide.
- Voice is Ravi placeholder; pulses timed to Ravi clips only. Hadi variants = later job, clips unmoved either way.

## Release

PLAN complete. EXECUTE must be a different worker, and only on the rough scope above (or Ravi's amended scope). This worker releases now.

---

# P071 — EXECUTE phase (side-chat lane, different workers)

- Start: 2026-12-11 05:13:47 EST. Authority update: Ravi r-004 supersedes PLAN Q1-Q3: rough stand-ins YES, no B040 print / no BL-SEQ YES with slow drift + narration line in big legible type, root spaces/cameras additive ONLY. Drive HQ master. P110 slates B046-B109 building on Ravi machine; build real picture on top, fragment replaces slate.
- Pushback note: plan step 2 said do not edit root on spike fail; r-004 now allows additive root spaces/cameras/include. Still prefer fragment-only if it validates, because additive root edits create merge conflicts with other builders; use root only if spike proves fragment spaces do not load.
- Workers dispatched in parallel for independent prep; main lane integrates, one phase per worker, separate verify later.
- Prep B schema spec done 05:14:13-05:15:41 EST: hidden_files/P071-exec-B-schema-spec.md. Pushbacks accepted: fragment nodes invisible without additive root include in-film-8 (check P110 head first); 12 rays not 13, cutter missing, do not invent; identity colours unknown except houseboat/speedboat, brighten dark shafts on void as named deviation; narration band y548-688; no text/rect/line node types, plaques=images, lines=paths; pulse convention verify.
- Prep C plaques/pulses done 05:14:14-05:15:56 EST: hidden_files/P071-exec-C-plaques-pulses.md, assets in hidden_files/p071-assets/ (SVG+PNG+WebP, cap36, contrast 9.82:1). Pulse onsets measured B046/B047; B049 clip fetch hit GitHub HTTP 429 hard stop, B049/B050 onsets are proportional estimates +-0.35s, must re-measure before VERIFY V-G pass. Do not retry GitHub API hammering; respect rate limit.
- 05:18 EST Hadi update via main: stop asking permissions/reviews; Drive/GitHub authorized as needed, proceed checkout/branch/build/uploads/push own branch without asking. Never live branch, never force-push. Respect GitHub 429, batch reads, local checkout.
- Builder D dispatched to stage fragment JSON + narration assets locally while checkout/spike A finishes.
- Prep A PAUSED 05:14-05:19 EST: shallow clone timed out 240s/102MB, execution-risk check flagged clone content; do NOT run/checkout/git-operate repo-p071. Live head 937520c, fragment blob a63f7a6 unchanged, no P110 slate yet. Validator/identity frames/space3d spike not run. Decision: continue by other means - local staging build + GitHub connector fragment/root-include edits + own JSON-first checks; renders/validator in checkout paused pending explicit go-ahead on processing checkout content. Blender not needed rough scope; chromium sandbox wrapper exists, capture venv missing, another lane installing chrome-headless-shell.
- 05:19 EST update via main: headless Chromium solved user-space chrome-headless-shell screenshot/WebGL verified (render-tooling.md); Blender not installed awaiting Ravi version, not needed P071 rough. Ravi r-005 job branch muse/sz-jobs live, main adopting; keep job doc local, will be copied. HQ n-005..n-008 overwritten by stale append, re-summarised n-010; pull-fresh before HQ write, main serial only - this lane does not write HQ.
- Builder D staging complete ~05:21 EST: p071-build/b046-050.built.json 109 nodes, 12 SVG assets, narration segmented (one plaque/beat cap>=40 impossible measured), 17/17 self-checks pass, voice identical, 12 rays cutter missing, schematic lift, estimated B049/B050 onsets. Live head rechecked 937520c, fragment blob a63f7a6 unchanged, root blob 677241a identical to audit copy, in-film-8 include absent. Integrating via GitHub connector: branch muse/sz-noema-b046-050 from live, push fragment+assets+additive root include+job doc. No checkout content processed.
- Integration guard caught live move: branch muse/sz-noema-b046-050 created from live 649f6da (B036-040 rough build landed, in-film-8 now b036-040). Stale root patch would have reverted it - NOT pushed. Renamed our slot in-film-8 -> in-film-9, root patch rebased on fresh root blob 0cb9780, fragment blob unchanged a63f7a6, zero id/asset/cue collisions vs b036-040.
