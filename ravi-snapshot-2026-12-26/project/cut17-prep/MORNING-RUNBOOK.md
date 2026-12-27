# Cut 17 morning runbook — publish Units 1–5 (–6) in ~1 hour after Hadi locks

Section Zero / "Direction". Written Dec 23, 2026 ~07:28–07:45 EST (ops/docs, text only).
**Nothing in this runbook has been run.** Do not publish, push, upload, share, delete or
move anything until Hadi has locked the units in §0. Companion files: `PLAN.md`
(§12 one command, §13 scene re-time), `CHECKLIST.md` (tick with evidence + time),
`inputs-final-TEMPLATE.json`, `drafts/README-Cut17-section.md`,
`drafts/AGENTS-Cut17-handoff.md`.

State when written: Units 1–2 locked (Cut 16, PR #81, branch `ravi/direction-cut-16`,
head `a1dfa437`). Unit 3 v2, Unit 4 v1 (review fixes done), Unit 5 v1 delivered to
Hadi, awaiting locks. All three scenes re-timed to their movies
(`*-RETIMED.blend`, 0 curve mismatches; overlay test passed). Unit 6 v1 build (J10)
running: apply-on-upgrade items only, music Option B delivered + Option A mix for
comparison, 4 calls as questions. Clean-music plan P2 (`clean-music/PLAN.md`):
restarts at 2→3 and 4→5, seamless 3→4 and 5→6, no effect inside any bed.

---

## 0. Gate — record before touching anything (2 min)

- [ ] Hadi's lock words + time for Unit 3 v2, Unit 4 v1, Unit 5 v1 (and Unit 6 v1
      if he locks it too). A unit he has not locked does not go in as "new".
- [ ] His answer to every decision in §1 that he chooses to decide now. Anything he
      defers stays exactly as delivered — do not apply recommendations unasked.
- [ ] Which film this is:
      - **Cut 17 as planned:** Units 3–5 new, Unit 6 = Cut 16 picture (2,340 f),
        music A or B (§1, D-U6-M). Film **15,541 f, 8:38.033**.
      - **Cut 17 incl. Unit 6 v1** (only if built, reviewed and locked): Unit 6
        2,346 f (+6 net pauses), film **15,547 f, 8:38.233**, music B as built.
        This variant needs the §2.3 fill-in changes — the scripted `--u6` flag alone
        does **not** cover a new Unit 6 picture/mix.
- [ ] Units 1–2 untouched. No Drive moves, ever (each move = an approval card).
      Create-only in Drive; one commit, no force-push, on GitHub.

**The 1-hour clock starts after locks and after any §1 change he approves is built
and re-checked.** §1 costs are extra and are stated per decision so he can see what
each "yes" does to the morning. If he locks everything as delivered (recommendations
only where they cost nothing), go straight to §2.

---

## 1. Decision table — every open call, what each answer changes, apply order

Costs are render/edit estimates from the unit logs/inventories; "frames" = film-length
change. **Any length change** (marked ⏱) also forces, for that unit and every
seamless-music successor: update `clean-music/logs/plan.json` (`frames`, `pauses`),
rerun `clean-music/build_units.py` for the affected beds, rebuild the unit mix,
re-time the scene (`kit/retime_scene.py`), and let the script re-derive guides/
transcript/offsets. Never hand-shift offsets. Picture-only changes force a re-render
of the stated stretch + splice seam check + the unit's QA re-check, and a new
`*-RETIMED.blend` only if keys moved in time.

### Apply order (do not reorder)

1. **Film-wide label size/style first** (D-LABEL) — it touches every tag stretch in
   Units 2–6; doing it after anything else re-renders the same frames twice. If
   Hadi wants it, Cut 17 that morning is no longer a 1-hour job: say so plainly and
   offer (a) publish Cut 17 as delivered, labels as a following cut, or (b) wait.
2. **Length-changing pauses next, earliest unit first** (⏱ rows), one worker per
   fix, timed; rebuild beds/mixes/scenes once after all of them, not per fix.
3. **Picture-only accents/retimes** (no length change), batched per unit into one
   render each; prove each on one frame / short range first.
4. **Music-only choices last** (D-U6-M, D-U6-CHIME, D-U3-DIP) — they only choose
   which already-built bed/mix the assemble uses.
5. Re-run the affected unit QA + both joins, re-deliver the changed unit to Hadi if
   the change is visible/audible beyond what he approved, **then** §2.

### Unit 3 (v2 delivered; `unit3-ravi-v2/deliver/CHANGES-LOG.md`, `QA-REPORT.md`)

| ID | Call (moment) | Options → what changes | Frames / cost | Ravi rec. |
|---|---|---|---|---|
| D-LABEL | Label size + boat-name style, film-wide (test frame: Oswald ~16 px / Oswald ~24 px / Unit 2 lowercase Lora; also Unit 4 taste item 2, Unit 6 "common origin") | Keep 16 px Oswald: nothing. 24 px Oswald or Lora plaques: every tag frame in Units 2–6 re-rendered (Unit 3 alone ≈ full re-render ~16 min; crowded 7-word map needs re-layout, plaques ~49 % wider in Lora); kit font map + label builders already support both (`kit/labels.py`, `cap_px` 16/24) | 0 f; **hours, not minutes** — separate cut unless Hadi insists | Lora at readable size (one style per label kind); defer to its own cut |
| D-U3-HEAD | Arrowhead colour on "both" (local 1:36.4): deep honey `#B16D19`, 3.6:1 on cream (kit honey was 2.0:1, failed review) | Confirm: nothing. Different colour: colour-only edit + render video f 2886–2929, splice, contrast re-measure ≥3:1 + eye check | 0 f; ~15 min | Confirm deep honey |
| D-U3-BEAD | Shimmer on "perpendicular" (local ~2:11) is now a visible travelling bead (rim 8.4:1), not a faint tint — faint version passed numbers, invisible by eye | Keep bead: nothing. Fainter/remove: render video f 3915–3949 (bead stretch 3929–3936), splice | 0 f; ~15 min | Keep bead |
| D-U3-HALO | Glow (on "direction.") + arrowheads pass ≥3:1 but are less contrasty than at rest (3.55/3.6 vs 9.7/5.9) | Keep: nothing. Halo around shape: new geometry in tray renderer, build + test frames + render f 1499–1525 & 2886–2929 | 0 f; ~1 h+, unbuilt | Keep; halo only if he asks |
| D-U3-DIP | Music volume curve floored at −24.84 dB: raised 6.95 s (Unit 3), 1.72 s (Unit 4), 3.87 s (Unit 5) vs Cut 16 dips that hid old file boundaries. Volume-only | Accept: nothing. Restore a dip: rebuild that unit's bed envelope + mix, re-prove 1 LSB, re-check joins per 0.5 s (a dip below −55 dB >1 s under voice fails the gate) | 0 f; ~20 min/unit | Accept (dips were boundary patches) |
| D-U3-LISTEN | Two closer voice/music spots, local ~1:42 and ~2:12 (~9.5 dB vs 22/16 dB before, quiet word endings) | Listen only; if he hears masking, treat as D-U3-DIP for those seconds | 0 f; 2 min listen | One listen each |

### Unit 4 (v1 delivered; `unit4-ravi-v1/deliver/TASTE-ITEMS.md` — full context there)

| ID | Call (moment, v1 local) | Options → what changes | Frames / cost | Ravi rec. |
|---|---|---|---|---|
| D-U4-1 ⏱ | "Where could its arrow go?" 0:55.3 → "There's" 0:56.3: 0.66 s question pause | Split the take in its silence: **+28 f**, ~1.6 s, no words cut; new pause map entry, bed/mix/scene re-time (⏱ knock-ons), Units 5–6 shift +28 f. Leave: nothing (Units 1–3 only moved whole takes) | +28 f; ~30 min incl. knock-ons | Split (+28 f) |
| D-U4-2 | = D-LABEL above | — | — | — |
| D-U4-3 ⏱ | Pause after "…pattern, too." 0:24.5 → "Which" 0:25.7: 0.90 s | +6 f → 1.10 s (held still photo, proven): ⏱ knock-ons, Units 5–6 +6 f. Keep: nothing | +6 f; ~20 min incl. knock-ons | +6 f |
| D-U4-4 | Cutter exit starts as "up?" is spoken (0:42.1, word ends ~0:42.3; pause after 1.58 s) | Keep: nothing. Give back 8 f: exit after the word, pause 1.85 s (above researched range), ⏱ knock-ons | +8 f if changed; ~20 min | Keep |

### Unit 5 (v1 delivered; `unit5-ravi-v1/deliver/HADI-QUESTIONS.md` Q1–Q6)

| ID | Call (moment, v1 local) | Options → what changes | Frames / cost | Ravi rec. |
|---|---|---|---|---|
| D-U5-Q1 | Arrows bend 0:52.0, ~1 s before "Or bend" 0:54.9; straighten ends 1:06.2, after "need it." 1:05.4 | Retime bend to "Or"→"origin." (0:54.9–0:56.1), straightening ends on "need it.": 429 arc objects + camera, render ~430 f (~1 min render) + splice/QA. Keep: nothing | 0 f; ~30 min | Retime |
| D-U5-Q2 | Glow on 13 arrowheads on "direction." 0:07.4 (tried, rejected: contrast 53→25 levels on cream photo) | No accent: nothing. Glow on amber origin point instead (dark bg, 5.1:1 as at 0:34.5): build + test frame + short render | 0 f; ~20 min if B | No accent |
| D-U5-Q3 ⏱ | Pause "…come back to that." → "Now look back" 1:33.8–1:34.7: 0.76 s | +10 f → ~1.1 s section turn: ⏱ knock-ons; **Unit 5 length change also moves the Unit 6 clean-music in-point** (`run_cut17.sh --u6 B` refuses until plan.json + beds rebuilt). Keep: nothing | +10 f; ~25 min incl. knock-ons | +10 f |
| D-U5-Q4 | Faint "02" photo ghost on "second photograph" 1:39.4–1:42.8 (3.4 s end hold) | Keep (live arrows are the photo): nothing. Ghost ~15 % opacity in/out: new element + render end stretch | 0 f; ~30 min if B | Keep |
| D-U5-Q5 | LANGUAGE MODELS sign inside speed-arrows photo 0:17.9–0:23.5 (Unit 4 live shot shows it; photo doesn't) | Swap texture from current Unit 4 frame + re-render 5.6 s stretch (169 f) + splice/seam. Leave: nothing | 0 f; ~20 min | Swap (sign never disappears) |
| D-U5-Q6 ⏱ | Pause "…below it." → "Here, each boat…" 0:17.6: 0.48 s, mid-crossfade | Keep: nothing. Lengthen properly = retime crossfade +7 f, ~30 f re-render + ⏱ knock-ons (never freeze mid-crossfade) | +7 f if changed; ~25 min | Keep |

### Unit 6 (inventory done; v1 building — `unit6-inventory/unit6-inventory.md`)

| ID | Call | Options → what changes | Frames / cost | Ravi rec. |
|---|---|---|---|---|
| D-U6-M | Music if Unit 6 picture stays Cut 16: **A** keep Cut 16 sound vs **B** clean seamless run from Unit 5's end (recording 162.206→240.206 s) | A (`--u6 A`): 5→6 dip returns (2.5 s < −55 dB, lowest −76.7 dB) + ~2 s music-free ending; chimes/fades stay baked in. B (`--u6 B`, default): dip + silent ending gone, picture untouched; flags: duck 1.6 dB low (step at join), last-62 f envelope held flat, fade-out not authored. If Unit 6 v1 is locked, B is already built properly (duck raised, fade authored) and A is only a comparison mix | 0 f; flag only | **B** |
| D-U6-CHIME | 7 sine chimes + 4 ticks baked into `u6-score.wav` (drum locks "price/capacity/time aboard", copy, "house.", average glint; peak −43…−48 dB). Film rule: no SFX except shutter; embedded-in-music is the structure Hadi rejected Dec 23 04:50 | Clean bed only (chimes gone): nothing extra under B. Chimes as separate effects track on same moments: build effects stem, add to inputs `effects`, prove bed clean, listen check. Under A they stay embedded (not recommended) | 0 f; ~30 min if rebuilt | Gone, unless he wants drum locks to ring |
| D-U6-1 ⏱ | Pause after "a different three." 2.51 s (drums roll through it; section range 1.1–1.5 s) | Keep anticipation: nothing. Trim to ~1.5 s: cut ~30 f of drum roll, every later lock moves; ⏱ knock-ons + Unit 6 scene re-time. (Not in v1 apply list) | −~30 f if trimmed; ~40 min | His taste; Ravi: keep unless it drags for him |
| D-U6-2 | Fast camera swing F1333–1459 (film ~8:05–8:10, diff peak 8:07.7) inside 3.07 s silence | Keep: nothing. Slow it: retime move to start ~F1315 inside same silence, render ~145 f + splice. No length change | 0 f; ~30 min | His taste |
| D-U6-3 | "common origin" label: smallest in unit (~⅔ "boatness" height), full F1825 after "origin." F1709, fades out early | Enlarging = D-LABEL. Timing/grow harmonise is in v1 apply list. Keep size: nothing | 0 f; with D-LABEL | With D-LABEL |
| D-U6-4 | = D-U6-CHIME (inventory U6-44) | — | — | — |

Already applied in Unit 6 v1 (not decisions): 13 apply-on-upgrade items incl. pauses
"axes?" +17 f and "come from?" −11 f (net **+6 f → 2,346**), label grows, arc/glint
landings, still accents, clean bed B. If Hadi locks Unit 6 v1, D-U6-1/2/3 remain
open exactly as above; D-U6-M is answered B by the build, D-U6-CHIME by his answer.

**Stop condition for §1:** if approved changes total > ~45 min of build+QA, tell
Hadi the new publish time before starting; never silently eat the hour. Re-deliver
any unit whose picture/sound changed beyond his approval and get a fresh lock.

---

## 2. Fill `inputs-final.json` (5 min) — exact values from delivered files

Paths are relative to `~/workspace/projects/section-zero-blender/` (the assemble
script's base). Frame counts and hashes below were measured Dec 23 ~07:35 EST from
the delivered files; **re-measure any file §1 changed** (`ffprobe -count_frames`,
`sha256sum`) and update this table in the run log.

```sh
cd ~/workspace/projects/section-zero-blender/cut17-prep
cp inputs-final-TEMPLATE.json inputs-final.json   # then edit the TBDs to §2.1
grep -n TBD inputs-final.json                     # must print nothing when done
```

### 2.1 The six units (Cut 17 as planned; Unit 6 = Cut 16 picture)

| # | frames | video | mix | bed | scene (in package) / stem | scene_src |
|---|---|---|---|---|---|---|
| 1 | 1356 | `cut14-build/out/Direction-01-FINAL.mp4` | — (locked prefix) | — | unchanged | — |
| 2 | 2748 | `cut16-build/out/Unit-02-FINAL-video.mp4` | — (locked prefix) | — | unchanged | — |
| 3 | 4084 | `unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4` | `unit3-ravi-v2/work/audio/u3-v2.wav` | `unit3-ravi-v2/work/audio/u3-v2-music-bed.wav` | `opening/Picture-03-Ravi-v2d-RETIMED.blend` / `Direction-03-Ravi-v2` | `unit3-ravi-v2/work/project/opening/Picture-03-Ravi-v2d-RETIMED.blend` |
| 4 | **1928** | **`unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4`** | **`unit4-ravi-v1/work/audio/u4-v1-reviewfix.wav`** | `clean-music/units/u4-clean-bed.wav` | `opening/Picture-04-Ravi-v1-RETIMED.blend` / **`Direction-04-Ravi-v1`** | `unit4-ravi-v1/work/project/opening/Picture-04-Ravi-v1-RETIMED.blend` |
| 5 | **3085** | **`unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4`** | **`unit5-ravi-v1/work/audio/u5-v1-mix.wav`** | `clean-music/units/u5-clean-bed.wav` | `unit-05/Direction-05-Ravi-v1-RETIMED.blend` / **`Direction-05-Ravi-v1`** | `unit5-ravi-v1/work/project/Direction-05-Ravi-v1-RETIMED.blend` |
| 6 | 2340 | `work/cut14-movies/Direction-Unit-06-Cut-13.mp4` | — (`cut16_region: [13232, 15572]`) | — | unchanged | — |

Bold = the template's TBDs. Two traps the template does not know about:

- **Unit 4 effects:** template says `clean-music/units/u4-effects.wav` — that is the
  **pre-review** shutter (onset out 693.7). The delivered v1 shutter moved +7 f with
  the flash (onset out **700.7**, peak on "keep" out 701). Set
  `"effects": "unit4-ravi-v1/work/audio/u4-v1-effects-reviewfix.wav"`.
  Unit 3 effects stay as templated: `shutter-x0346.wav` at `sample_offset 4745643`
  (onset out 2969.7, flash peak/"keep" 2970).
- **Unit 4 mix** is the review-fix mix above (bed+voice identical, shutter +7 f),
  not `u4-v1.wav`. Unit 5 mix is `u5-v1-mix.wav` (leader fix re-used it bit-identical).

All Units 3–5: `"pause_map": "plan"`. Top level: `"suffix": ""`,
`"u6_music": "clean"`, `"u6_clean_p_sample": 7785864` (the `--u6` flag rewrites
these into `inputs-effective.json`; keep them consistent anyway).

Expected film: 1356+2748+4084+1928+3085+2340 = **15,541 f = 8:38.033**;
unit film ranges 1–1356 / 1357–4104 / 4105–8188 / 8189–10116 / 10117–13201 /
13202–15541; starts 0:00.000 / 0:45.200 / 2:16.800 / 4:32.933 / 5:37.200 / 7:20.033.
(Plus §1 ⏱ deltas if approved: D-U4-1 +28, D-U4-3 +6, D-U4-4 +8, D-U5-Q3 +10,
D-U5-Q6 +7 — recompute, don't hand-edit ranges anywhere else.)

### 2.2 Hashes to compute / verify (record in run log + PR body)

Measured at runbook time — a mismatch means the file changed since delivery; stop
and find out why before assembling.

```
bc38f827…d2dce7  cut14-build/out/Direction-01-FINAL.mp4        (1356 f, 12,118,066 B)
881269db…f07f    cut16-build/out/Unit-02-FINAL-video.mp4       (2748 f, 15,435,747 B)
b9dce300…92c47a  unit3-ravi-v2/deliver/Unit-03-Ravi-v2.mp4     (4084 f, 25,988,529 B)
5b8774c4…e48765  unit4-ravi-v1/deliver/Unit-04-Ravi-v1.mp4     (1928 f, 14,396,015 B)
033e6c87…8b0cfd  unit5-ravi-v1/deliver/Unit-05-Ravi-v1.mp4     (3085 f, 18,619,356 B)
871dbcf4…4188    work/cut14-movies/Direction-Unit-06-Cut-13.mp4 (2340 f, 8,691,487 B)
7c1a1a42…dcaf    Picture-03-Ravi-v2d-RETIMED.blend   (2,631,136 B)
5f1ef78b…5b9a    Picture-04-Ravi-v1-RETIMED.blend    (1,697,039 B)
a4ac311f…ad4fe   Direction-05-Ravi-v1-RETIMED.blend  (26,286,163 B)
0afb0d8d…c58a1   unit3-ravi-v2/work/audio/u3-v2.wav
a38fffdb…6549    unit4-ravi-v1/work/audio/u4-v1-reviewfix.wav
003f4014…e400    unit5-ravi-v1/work/audio/u5-v1-mix.wav
```

After the build, compute and record: film MP4 SHA-256 + bytes (Drive-only if
>100 MB; hash goes in PR body), `final/package/SHA256SUMS`, stems `SHA256SUMS`,
per-unit movie hashes for Drive read-back (§5).

### 2.3 If Unit 6 v1 is locked too (variant — scripted since Dec 23 ~08:37 EST, see REHEARSAL.md "Folded")

Do **not** just flip `--u6`. Unit 6 becomes a real unit like 3–5:

- `frames: 2346`, `video:` Unit 6 v1 deliverable, `mix:`/`bed:` its built files,
  `"pause_map": "plan"`, `scene`/`stem`/`scene_src:` its re-timed scene
  (scene length must equal 2,346; renderer hard-coded frames routed via overlay,
  PLAN §13). Remove `cut16_region`.
- `clean-music/logs/plan.json` unit 6 already reads frames 2346, pauses
  [[365,+17],[1613,−11]], p_sample 7785864 (builder `unit6-ravi-v1/items/WM/`) —
  confirm it still matches the locked build; if §1 changed Unit 5's length, the
  5→6 in-point moves and beds must be rebuilt before assemble.
- Film = **15,547 f, 8:38.233**; Unit 6 range 13202–15547. `--final` gate:
  music-free end ≤0.5 s and fading (authored fade) for a real Unit 6; 0 s for B on Cut 16 Unit 6. Chimes per D-U6-CHIME (effects stem or none).
- **Both variants are now scripted** in the real `run_cut17.sh` / `assemble_cut17.py` /
  `cut17_steps.py` (rehearsal fixes 1–4 folded Dec 23 ~08:37 EST; regression in
  `REHEARSAL.md` "Folded"). With a real Unit 6 the script uses Unit 6's own built
  mix/bed and ignores `--u6` (report says `own`); the production step adopts its
  scene; cue edges in cut pauses map correctly; `--final` accepts its authored fade
  landing on silence in the last ≤0.5 s, but fails anything longer or a flat tail.
  Template: `inputs-rehearsal-u6v1.json` — re-point `video`/`mix` at the final
  locked Unit 6 files and re-hash before running.
- If the script still rejects the locked Unit 6, stop and tell Hadi; do not
  improvise in the morning.

---

## 3. Build — one command (10 min) + expected output + stop conditions

First drop the hand-written handoffs into the package source the script copies
(`work/cut16` package README/AGENTS — `--final` `sums` step fails unless both
contain "Cut 17"; drafts in `drafts/`, insertion points marked there). Keep a copy
of the pre-edit files. Then:

```sh
cd ~/workspace/projects/section-zero-blender/cut17-prep
./run_cut17.sh inputs-final.json final --final            # Unit 6 music B (recommended)
# or, only if Hadi chose A:  ./run_cut17.sh inputs-final.json final --final --u6 A
```

Steps in order, stop at first failure (`set -e`, every step asserts; log
`final/run.log`, reports `final/report.json`, `final/steps-report.json`):
**assemble** (`--qa` framemd5) → gate → **package** → **production** →
**guides** → **transcript** → **audio** → **master** → **sums** → **verify**.
Resume with `--from STEP` after fixing the cause; never edit outputs by hand to
make a step pass. `--no-qa` is refused with `--final` — do not work around it.

Expected (dry-run measured; final similar):

| Step | Expect | Stop if |
|---|---|---|
| assemble ~2–3 min (+QA ~8 min alone, less uncontended) | 15,541 f (or §2.3/§1-adjusted total); `u6_music = clean 7785864` | frame total ≠ sum of units; any input probe differs (h264 High yuv420p 1280×720 30/1) |
| gate | `assemble gate: pass \| frames 15541 \| music-free end 0 s` (B) | locked Units 1–2 audio diff ≠ 0; first video PTS ≠ source (+21 ms bug); framemd5 mismatches ≠ 0; loudness outside −15.5…−13.5 LUFS or peak > −1 dBTP; any join music FAIL (in `--final` joins fail, not flag); B with music-free end > 0 |
| package ~3 s | `final/package` = Cut 16 package copy + overlay, no caches/.blend1 | — |
| production | production.json Cut 17 names/frames/mix_frames; Units 3–5 RETIMED scenes copied in, old scenes + Cut 16 timeline dropped; each scene loads (Blender `-t 1`), links resolve inside package, scene `retime` = production `retime` | any TBD/placeholder (fails loudly); scene frames ≠ unit frames; unresolved link |
| guides | re-timed Cues/Words/Direction-Cues + `Direction-Cut-17.srt`; words + cue order + SRT text identical to Cut 16 (times only); `check_rows()` pass | any word/order/text diff |
| transcript | 70 cues + 6 unit ranges re-timed, Cut 16→17, duration updated; words asserted unchanged | word diff |
| audio ~1–2 min | 13 `Audio/Mix-*.flac` re-cut from film track; pcm/film/prefix hashes written; **Unit 1 prefix hash = Cut 16 `e75daf04…`**; stems in `final/stems/` (Music-bed, Effects, Voice-PRIVATE + SHA256SUMS); proofs: mix = voice+bed+effects; at each shutter the effects track has energy and bed HF ≤ 2× prior second (no baked-in effect) | prefix hash ≠ Cut 16; shutter energy in bed; stem sums mismatch |
| master | `Direction-Cut-17.blend` linked + `-- check` pass | scene/marker assertion (scene ≠ movie) |
| sums | package `SHA256SUMS`; README + AGENTS contain "Cut 17" | handoff missing → insert drafts, rerun `--from sums` |
| verify ~30 s | `verify.py --film` pass: hashes, cues, narration vs approved.json, FLAC mix vs film audio, master check (Cut 16 mechanics test: 217 files, 73 cues) | any verify failure; also confirm a mismatched film **fails** verify (CHECKLIST) |

Join music expectations (per 0.5 s, none >1 s below −55 dB under voice):
1→2 −58.0 dB/1.0 s (locked, unchanged), 2→3 −52.7, 3→4 −45.3 seamless,
4→5 −55.6 one block, 5→6 −49.6 seamless under B (FAIL −76.7/2.5 s + ~2 s
music-free end under A — expected only if Hadi chose A; then the gate must be
told so explicitly, never silently waived).

---

## 4. QA before publish (15 min) — CHECKLIST.md, each pass/fail/flag + evidence

Scripted already (read the reports, don't re-derive): frames/samples (1,600 stereo
samples/frame), framemd5 0 mismatches, locked prefix diff 0 + prefix hash, guide
words, loudness/peak, join music, music one-run proofs (1 LSB, unit QA), shutter
not-in-bed proof, verify.py.

By eye/ear/measurement now:

- [ ] Spelling: text objects identical to approved scenes (unit QA: U3 91, U4 102,
      U5 19 objects) — confirm no §1 change touched text.
- [ ] Sync ±1 f: landings on spoken words (unit QA reports); flash peaks on "keep"
      (U3 out 2970, U4 out 701), shutter onsets 5.7 f after flash start
      (U3 2969.7, U4 700.7), nothing at old spots (U3 2911, U4 693.7).
- [ ] Legibility/contrast/text size: accents ≥3:1 on real background **and**
      visible at phone size (640 px); 16 vs 24 px is D-LABEL, a flag not a fail.
- [ ] Safe areas; clipping. Flicker/stutter/black frames (kit qa; only expected
      large steps: U3/U4 flashes, U4 CRT dive).
- [ ] Clicks: only shutter attacks. Music level every 0.5 s across all 5 joins +
      whole-film longest low run + music-free end (B: 0 s).
- [ ] Curve scans blink/overshoot/exit-drift, scanner proven on Unit 2 v1 known
      bugs first; leftover-key audit; exit neighbourhood (same asset type, same
      exit within 5 s, across joins); first/last-frame brightness vs neighbours
      (a unit can pass alone and step at the join).
- [ ] Environment: workshop light/shadows identical; LANGUAGE MODELS sign present
      wherever the back bench is in view (U5 photo per D-U5-Q5).
- [ ] Stitch: 5-frame previews straddling each changed join; **watch + listen to
      every join at normal speed**; D-U3-LISTEN spots; clean-copy reopen of package;
      `test_join.py` pass.

Any fail → fix worker, re-run from the affected step (`--from`), re-check. Do not
publish on a flag Hadi has not seen.

---

## 5. Publish (25 min) — GitHub, then Drive, create-only

### 5.1 GitHub (10 min) — token helper, reread its CONNECTOR.md first

Repo `hadi-nayebi/hadosh-production-contexts`. Helper
`~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py` (raw REST,
one-commit multi-file push, binary <100 MB, **never force-push**; stop on 429;
on 422 read the ref and rebuild on the new head; after any timeout read the ref/PR
before retrying).

```sh
GH=~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py
python3 $GH get /repos/hadi-nayebi/hadosh-production-contexts        # harmless read first
python3 $GH get /repos/hadi-nayebi/hadosh-production-contexts/git/ref/heads/ravi/direction-cut-16
# expect head a1dfa437… (Cut 16). If it moved, stop and ask — do not stack on a surprise.
python3 $GH commit --repo hadi-nayebi/hadosh-production-contexts \
  --branch ravi/direction-cut-17 --base ravi/direction-cut-16 \
  -m "Cut 17: Units 3-5 upgraded (Unit 6 music B)" \
  --file <local>:<repo/path> [--file …] [--delete <repo/path> …]
python3 $GH pr --repo hadi-nayebi/hadosh-production-contexts \
  --head ravi/direction-cut-17 --base ravi/direction-cut-16 \
  --title "Cut 17: Units 3–5 upgraded" --body-file <body.md> --draft
```

- Commit = the `final/package` contents (production.json, scenes incl. RETIMED
  blends, guides, transcript, Audio/Mix-*.flac, master blend, README, AGENTS,
  SHA256SUMS, overlay). Film MP4 and anything >100 MB: **Drive only**, SHA-256 +
  bytes in the PR body. Voice-PRIVATE stem: never in repo or public package.
- PR body: what changed per unit, locks + times, §1 answers applied/deferred,
  frame total/duration, film SHA-256, Drive folder name (ID once created),
  QA summary with evidence paths, known flags (D-LABEL, Unit 6 flags under B).
- **Read back:** head SHA = printed commit SHA; PR is draft, base
  `ravi/direction-cut-16`; file list matches package inventory. Record PR number.

### 5.2 Drive (10 min) — create only, NO moves, NO sharing changes

Root: `1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv` ("Workshop Outline — After 3.2
Quadrillion Tokens"). CLI `/opt/hatch/bin/hatch_gws_cli drive …`
(pattern: `cut16-build/scripts/drive_upload.sh`). Check for an existing
"Direction • Cut 17…" folder first — never create a duplicate; if one exists from
a partial run, reuse it and upload only what's missing (compare names/hashes).

```sh
D=/opt/hatch/bin/hatch_gws_cli
$D drive files list --params '{"q":"name contains '\''Cut 17'\'' and trashed=false","pageSize":20}'
$D drive files create --params '{"ignoreDefaultVisibility":true}' \
  --json '{"name":"Direction • Cut 17 • Units 01–06 • Production","mimeType":"application/vnd.google-apps.folder","parents":["1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv"]}'
# then subfolders Movies / Scenes / Guide / Audio the same way, parent = new folder ID
$D drive +upload /absolute/path/file --parent <folder_id>   # absolute paths only
$D drive files copy --params '{"fileId":"<cut16_id>","ignoreDefaultVisibility":true}' \
  --json '{"name":"<name>","parents":["<dest_folder_id>"]}'  # server-copy unchanged
```

Upload: film MP4 → Movies; per-unit movies Units 3, 4, 5 (and 6 if its sound/
picture changed; Units 1–2 server-copy from Cut 16) → Movies; RETIMED scene
blends + master `Direction-Cut-17.blend` → Scenes; `Direction-Cut-17.srt` +
SHA256SUMS → Guide; stems Music-bed + Effects → Audio (**Voice-PRIVATE stays
private — do not upload to a shared folder; if unsure of sharing, keep it local
and say so**). Exact folder name above — repo notes find folders by name.

**Read back:** list each subfolder; for every upload compare Drive-reported size
(and md5Checksum where returned) against local SHA-256/size table (§2.2 + film);
fetch `webViewLink`s from Drive responses — never construct URLs. Any mismatch →
re-upload that file only; never move/delete to tidy up.

### 5.3 Hand over (5 min)

- [ ] Deliver to Hadi: short text + voice note (every message), PR link, Drive
      folder link, film link, what changed, §1 answers still open, known flags.
- [ ] Update `~/MEMORY.md` + `~/memory/topics/section-zero.md` (Cut 17 state,
      locks, PR/folder IDs, frame total); tick `CHECKLIST.md` with evidence+times;
      note completion in `job-queue.md`. Local ops history stays local until the
      daily-review sync protocol — Cut 17 publishing is separate and authorised
      by his locks.

---

## 6. Timing budget (after locks, no §1 build work)

| Step | Est | Cumulative |
|---|---|---|
| §0 gate + §2 fill inputs + hash check | 7 min | 7 |
| §3 build one command (assemble+QA+steps) | 12 min | 19 |
| §4 QA eye/ear + checklist | 15 min | 34 |
| §5.1 GitHub commit + draft PR + read-back | 10 min | 44 |
| §5.2 Drive create + uploads + read-back | 10 min | 54 |
| §5.3 handoff + memory + voice note | 5 min | ~59 |

Overrun rule (Hadi): no block past 2× its estimate — stop, keep outputs, say what
blocks, re-estimate, restart. One Blender render at a time; ≤2 Blender processes
beside renders (memory). If a step fails twice the same way, stop and report with
the log path instead of trying a third variant silently.


## Added 2026-12-23 14:33 EST (open-items sweep)
- Add Unit 1 per-unit movie (new sound) to the Cut 17 upload list; Cut 16 per-unit Unit 1 still has old sound.
- Arrow standard reopens every unit with arrows: "lock as delivered then Cut 17 in ~1 h" no longer holds. Order: Hadi answers all decisions -> one build + one render per unit (arrows, labels, gap animations, accepted fixes) -> review -> lock -> Cut 17. Rehearsal inputs/hashes must be refreshed.
- Photo order: Unit 4 first, then Unit 5 photo 02 (also fixes sign), then Unit 3 print.

## Rollout refresh — Dec 23, 2026 ~19:50 EST (supersedes §2.1/§2.2 inputs and hashes)
- Inputs: start from `inputs-final-TEMPLATE.json` (rollout version: U3 v5, U4 v3, v2 mixes, Unit 6 real unit `u6_music: own`, U5/U6 placeholders until grid renders). Current-candidate dry-run file: `inputs-rollout-dryrun.json`.
- Hashes: the table in REHEARSAL.md "Rollout refresh" replaces §2.2 for Units 3–6 (Units 1–2 unchanged and re-verified). Check with `python3 rollout/dryrun_inputs.py inputs-final.json`.
- Film length with current frame counts: 15,591 frames, 8:39.7 (Unit 6 range 13246–15591, if U5/U6 frame counts stay 3,095/2,346).
- Before the build: read-only DEPS/retime probe on each final scene (Blender `-t 1`, under the render lock); see REHEARSAL.md "Not yet proven".
