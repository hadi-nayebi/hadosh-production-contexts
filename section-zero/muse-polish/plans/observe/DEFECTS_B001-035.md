# OBSERVE — Defects in live build v18 (a7e1b7a), Beats 001–035

Job: OBSERVE, defect hunt (continuation of 3a02fc84's run, finished by 40045842), 2026-12-10 22:38–23:0x EST. Read-only. Nothing was changed or pushed to the video.

**Scope and what was reused (no new renders):** 5 fps frames 0–120 s (v16 = v18 there apart from B030/B033) and 120–240 s (v18); 30 fps frames 0–20 s, 186–197 s, 209.5–212.5 s; per-beat contact sheets; live 412×915 sweep and v17/v18 checks in `VERIFY_v17_v18.md`; the v18 mix render. 83–128 s (Beats 016–020) only lists items missing from `b016-020/PLAN.md` and `OBS_motion-meaning_B001-035.md` (none found beyond those two docs, apart from the B021 hand-off at 128 s, listed here).

**Counts:** 11 defects (4 high, 4 medium, 3 low) · 9 checks clean · 2 carried over from earlier audits, not re-verified here.

## 1. Ranked defects

| # | Beat | Time | Defect | Evidence | Standard broken | Fix location |
|---|---|---|---|---|---|---|
| 1 | B007, B021, B024, B032, B034 | 26.2, 127.9, 150.7, 199.4, 220.7, 221.5 s | **Pulses land late.** 6 of the 9 pulses outside B011–015 peak 130–245 ms *after* the word starts (picture behind sound). Cause: their cue `at` = Whisper word start and peak = at + 80 ms attack, instead of peak = stressed onset − 20 ms. | `defects/pulse_align*.json` (table §2) | Pulse rule (peak −40…0 ms of stressed onset); ITU-R BT.1359 (sound-first lag noticeable > 125 ms) | JSON: retime the `say-*` cues so peak = onset − 20 ms |
| 2 | B021 | 128.2–129.2 s | **Tilt hand-off is a double exposure.** Two camera stills cross-dissolve: tray and boats ghost double, the galleon sticker's pale box shows at 128.2 s, background luma steps +7.5 then −7.5 within 0.8 s, and the `[8, −5]` tag stays fixed on screen while the tray moves ~40 px. Stickers then swap straight to 3D boats. | `defects/ev_B021_128s.jpg` | One shared camera transform (AGENTS "objectively correct" rule, as in B009); no ghost doubling or brightness jumps (never-copy rule); material progression (stickers rise and become 3D at B021) | JSON: one shared camera warp through the tilt, tag follows the tray warp; sticker→3D transition as a JSON cross-scale during the rise (assets exist) |
| 3 | B021–B035 | 123.8–240 s | **Labels too small on a phone.** Tray labels have ~13–16 px x-height at 1280×720; in portrait (412×232 video) that is ~5 px tall, unreadable; landscape full screen ~9 px. Contrast is fine (5.2–10.3 : 1). | `defects/ev_label_size_B035.jpg` | Apple HIG minimum text 11 pt; WCAG 1.4.4 intent. **Proposed minimum:** label cap height ≥ 22 px at 1280×720 (3 % of frame height ≈ 12 px on a 390 px-tall landscape phone ≥ 11 pt). Portrait player is a preview and cannot reach 11 pt for in-frame labels. | Assets: re-typeset label/chip images larger; JSON: boxes and B031–035 word-map layout re-spaced so 13 chips don't collide |
| 4 | B001–B035 | 30.3, 72.9, 121.5, 169.5, 191.6, 212.2 s | **Music jumps at every score join.** 7 score clips, each join jumps the score's own timeline (−2.14, −0.38, +1.18, +1.90, −0.54, **−17.2 s**) under a 1 s cross-fade, not on bar lines. (121.5 s is already in the B016–020 plan as item F.) | scene `audio` score-1…7 `sourceStart` vs `time` | Continuous-music decision (Hadi 13:55): one score timeline, edits on bar lines | JSON: top-level `music` section with bar-line edit list + auto-duck (job F10) |
| 5 | B032 | 199.30 / 199.66 s | **Two pulses 0.36 s apart** (canoe, kayak). | `defects/pulse_align.json` | Pulse rule: ≥ 0.5 s apart; if closer, pulse only the object the sentence is about | JSON: keep the canoe pulse, drop kayak (canoe is the sentence's first subject and is re-pulsed at 204.77 s) |
| 6 | B007, B010, B021, B024, B032, B034 | as #1 | **Pulse shape off-spec:** amount 0.12–0.15, attack 0.08 + release 0.35 = 0.43 s. | scene `signals` | Pulse rule: scale ≈ 1.10, ≈ 0.35 s total | JSON: amount 0.10, attack 0.15, release 0.20 (as B011–015) |
| 7 | B026–B030 | 160.8–195.7 s | **Low-resolution canoe** (132×53 copy) beside sharp boats. | MATERIAL_PROGRESSION.md §gaps 3 | Asset quality rule (no low-quality assets) | Asset: swap to ceramic canoe original 561×221; JSON box unchanged |
| 8 | B031–B035 | 195.7–240 s | **2D stage shows labels only.** Material rule says the 2D stage is 3D objects; B031–035 has 13 word chips and no objects. Decided default (coherence + legibility at phone size): keep labels only, enlarged per #3; objects would be ~10 px at phone size. | `work/sheets/v18_B035.jpg` | Material progression rule (story rules in JSON) | JSON story note recording the decision; no object assets |
| 9 | B022 | 133.2–139.2 s | **6 s dead hold.** After canoe and yacht fade, only the galleon and "Size" stay; nothing moves while the narration asks "Where could we move it to show its history?" | `work/sheets/v18_B022.jpg` | Mayer signaling: cue the object the narration asks about | JSON: one pulse on "galleon" (onset to be aligned) — no new motion |
| 10 | B035 | 237.6–239.6 s | Speedboat chip slides to the origin and back with no matching words (same item as OBS motion-meaning #3, double ring pulse). | `work/sheets/v18_B035.jpg` | Pulse rule / coherence | JSON (already ranked in OBS doc) |
| 11 | B009 | ~36.6–39 s | 4 one-frame jumps reported in the v16 sticker job (present in v15 too). Not re-verified here: no 30 fps frames for 20–40 s exist. | v16 worker report | One-frame pops (never-copy rule) | JSON, after a 30 fps check of 36–40 s |

## 2. Pulse alignment (forced alignment of the placed voice clips)

Whisper base.en word times plus an energy-onset refinement, at the exact JSON placement. Offset = pulse peak − onset; + = picture late. Measured twice for B010/B021 (first match picked the wrong word).

| Pulse | Word | Word start | Energy onset | Peak | Offset vs onset | Verdict |
|---|---|---|---|---|---|---|
| B007 numbers | numbers | 26.045 | 25.985 | 26.195 | **+210 ms** | late |
| B010 four | four | 47.097 | 47.302 | 47.275 | −27 ms | OK |
| B021 numbers | numbers | 127.715 | 127.720 | 127.905 | **+185 ms** | late |
| B024 galleon | GALleon | 150.510 | 150.620 | 150.660 | +40 / +150 vs word start | late |
| B032 canoe | caNOE | 199.245 | 199.230 | 199.375 | **+145 ms** | late |
| B032 kayak | KAYak | 199.585 | 199.730 | 199.735 | +5 / +150 vs word start | late, and < 0.5 s after canoe |
| B032 canoe (2) | caNOE | 204.710 | 204.865 | 204.850 | −15 ms | OK |
| B034 houseboat | HOUSEboat | 220.463 | 220.408 | 220.653 | **+245 ms** | late |
| B034 speedboat | SPEEDboat | 221.303 | 221.243 | 221.463 | **+220 ms** | late |

Caveat: energy onset and Whisper start disagree by up to 150 ms on B024/B032 kayak; the PLAN should verify each retimed pulse against the waveform plot, as done for B011–015 (71 s measured).

## 3. Checked and clean

1. B001–005 at 30 fps (0–20 s): no one-frame pops and no stalls (frame-diff scan, 784 frames).
2. Global brightness steps at 5 fps 0–240 s: only at 39.2–40.6 s (B009 push, smooth ramp, approved), 85.2–85.6 s (in B016–020 plan), 110.6 s (in OBS doc), 128.2–129.2 s (#2 above), 210.8 s (B033 flash, single flash, within WCAG 2.3.1).
3. B030 axis labels (v17): PASS live and local, contrast min 4.72 : 1 (`VERIFY_v17_v18.md`).
4. B033 shutter (v18): PASS, sound leads first bright frame by 10 ms, covers no word.
5. Voice: no speech overlaps between any two clips (energy activity of all 40 voice clips at their JSON placement), though B032 clip windows overlap by up to 0.48 s in silence.
6. Loudness 0–240 s: −14.2 LUFS, −1.2 dBTP, LRA 3.8 LU.
7. Word-map chip contrast at 230 s: speedboat 6.6, houseboat 6.6, canoe 10.3, "Longer history" 5.2 : 1.
8. Live 412×915 sweep B021–035 every 2.5 s: no missing layers, broken frames or stale banner.
9. Audio content: voice + score + the one shutter; no other effects in the JSON.

Not checked: listening for ghost words beyond 0–36 s (earlier speech-to-text pass only), and 30 fps motion outside 0–20 / 186–197 / 209.5–212.5 s.

## 4. Observations ready for PLAN jobs, by stretch

- **B001–005:** none.
- **B006–010:** pulse B007 retime and reshape (#1, #6); 30 fps check and fix of B009's 4 one-frame jumps (#11).
- **B011–015:** none new.
- **B016–020:** already covered by `b016-020/PLAN.md` + OBS motion-meaning (pipeline run in progress). Music join at 121.5 s belongs to F10.
- **B021–025:** B021 tilt hand-off as one shared camera + tag locked to tray + sticker→3D rise (#2); B021 and B024 pulse retime/reshape (#1, #6); B022 galleon pulse in the dead hold (#9); label size floor (#3).
- **B026–030:** canoe asset swap to the 561×221 original (#7); label size floor (#3).
- **B031–035:** B032 drop the kayak pulse and retime canoe (#1, #5); B034 retime/reshape houseboat and speedboat (#1, #6); B035 speedboat chip move (#10, OBS doc); enlarged chips with re-spaced word map (#3); record the labels-only decision (#8).
- **Cross-cutting:** continuous music section, F10 (#4); label-size floor as a STANDARDS.md entry (#3).

Effectiveness measures for the PLAN to adopt: pulse offsets all within −40…0 ms and spacing ≥ 0.5 s; zero luma steps > 2.5 between 5 fps frames at 128–129.5 s and the tag's position error vs the tray < 2 px; label cap height ≥ 22 px at 1280×720 in every B021–035 frame; score timeline continuous except bar-line edits.
