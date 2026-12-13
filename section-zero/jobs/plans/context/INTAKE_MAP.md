# INTAKE_MAP.md — which assets-intake dirs/files cover which beats

Started by CTX-W-B001 (job 0001, 2026-12-11 11:51). Later W workers extend it: add the dir/file, the beats it covers, and one line of evidence. Paths are relative to `~/workspace/section-zero/assets-intake/`.

## Package-level (from INTAKE.md)

- `review/` — full review source: revised takes voice/1, 7, 10, 11, 18, 30 + later beats; `review/spec.json` (beats 1–124 narration + times), `review/final_clock.json` (beat start/end, ChatGPT clock, total 748.8 s vs master 736.0 s).
- `oned/` — 1D approved package: voice-01…20 takes (B001–B020), all opening/tabletop/centered-workshop art, `Transformer.blend`, `transcript.txt` (B001–B020 lines), `timeline.json`, `video.json`, sfx. Covers B001–B020.
- `twod/` / `twodrev/` — complete 2D package (earlier 2D wording, through Beat 34) / revised 2D package. Covers B021–B034.
- `mix/` — `voicework/clean-dialogue.wav` (262 s voice-only stem, B006 + B021–B029 + B031 + B033–B038 segments), `workshop-score.mp3`, `bulbwork/`, `labelswork/` (axis-label recipe `labels.py`).
- `glaze/` — B034–B038: camera drop, grid rise, Speed; `scene/scene.py`, hull view PNGs, tray/photo/guide plates, NotoSans fonts.
- `flower/` — B039+ map; `vessels.json`, `38.wav` (B039), `39-search.wav` (B041), `39-pair.wav` (B042), `voice-level.wav` (B036, identical to glaze copy).
- `radial/` — Beats 31/31A: `pins.json`, `Radial-map-snapshot.png`, take0/1 (older wording).
- `spatial/` — spatial workshop scene; `yacht.png` / `yacht.blend` (motor yacht, B021–B025 area).
- `computer/` — computer entry; `score.mp3`; `fleet/` wireframes; `ceramics/`; pins/world JSON; voice46–voice69 takes (B050, B054–B061, B063, B065–B067, B071–B072, B075–B078, B080, B082).
- `workshop/` — `crt.blend`, `mesh.npz`, `world.json`, `stage.jpg`, `room-extension.jpg`, `voice/takes.json` (cloned-voice recipe), later-beat takes (`voice/snapshot.wav` B040, `cutter.wav` B043, `home.wav` B044, `moves.wav` B045, `fourth.wav` B046, `perpendicular.wav` B047, `entry.wav` B048).
- `entry/` — Beats 45–48.
- `voidblend/` — Beats 46–47.
- `pair/` — Beats 40–41.
- `comment/` — cost and phrase source: `cont-takes/30` (B030), `68–70` (B068; 69/70 unused), `87–89` (B087–B089).
- `overlay/` — text-calculator takes (49, 67b, 68, 70, 71, 77).
- `continuity/` — relative-history recut; `rel/assets/wood.wav` (B102).
- `five/` — five revisions: `053/090/092/098/103.wav` (B053, B090, B092, B098, B103).
- `grounded/` — late river exit; takes voice57 (B064), voice64/65 (B073/B074), voice167 (B080), voice68 (B081), voice80–93 (B093–B107 ex B098/B102/B103).
- `master/` — master cut, 12:16.03, 1280×720/30.
- `_downloads/` — the 26 original Drive files (md5-verified); `INTAKE_index.json` lists all 4,471 intake files.

## Beat-level findings (added per W pass)

- **B001** (W-0001): `review/spec.json` beats.1 + `review/final_clock.json` beat 1 (0.0–5.267); `oned/transcript.txt` line 1; `oned/voice-01.wav` clean take (cut @ 0.000, ncc 0.998); `opening/` package: `opening/README.md`, `opening/spans.json` (preview spans 0–7859 ms), `opening/pages/opening.mp4`, `opening/pages/original-flight.mp4`, `opening/early/early.mp4`, `opening/mix.py`, `opening/workshop-score.mp3`, `opening/Ceramic-tags-in-the-film.jpg`. Opening package as a whole covers "Section Zero through Beat 39" (its README title).
- **B036–B038** (W-B036/B037/B038): `glaze/scene/scene.py` (+ README, production-notes, checkpoint.json); `flower/voice-level.wav` = `glaze/voice-level.wav` (B036); B037/B038 clean only inside `mix/voicework/clean-dialogue.wav` stem.
- **B003** (W-0003): `oned/timeline.json` chapters sentence-03 frames 281–437 = 9.367–14.567 s @30fps (but `review/final_clock.json` beat 3 ends 14.1 — 0.467 s end discrepancy, unresolved); cue `meaning-turn` at 14.57; cues list is name-only (163 cues). `oned/transcript.txt` paragraph 3 = narration verbatim. `oned/assets/voice-03.wav` clean take (cut @9.367, ncc 0.984). `review/spec.json` newScript has no B003 entry (only revised beats). `opening/spans.json` video spans in ms; B003 window falls in `early/early.mp4` span. `oned/assets/amber-digits.webp` present but not yet confirmed as the B003 "1, 2, 3..." group.
- **B002** (W-0002): `review/spec.json` beat 2 (0:05.260–0:09.360) + `review/final_clock.json` beat 2 (5.2667–9.3667); `oned/timeline.json` sentence-02 frames 159–281 (5.3–9.37 s @30fps); `oned/transcript.txt` line 3 (no comma after "English"); `oned/assets/voice-02.wav`. Picture: `opening/README.md` — dictionary sheets turn frames 170–203 / 185–216, ENGLISH flight touches table frame 210, one rebound, settles; `opening/pages/original-flight.mp4` (book + English launch footage); `oned/README.md` word landings — ENGLISH central landing mark, WORDS released into left lane at 5.17 s; final landings in `oned/fabrication/tabletop-polish/landings.py` (not yet read). All four clocks agree within 0.007 s (offset ~0 at B002). Open: sfx-english (@6.997 in our fragment) source in intake not yet found; opening frame numbers' clock basis unverified.
- **B004** (W-0004): `oned/timeline.json` chapter sentence-04 frames 437–483 = 14.567–16.100 s @30fps; cues question-start 14.5667 / card-reveal 14.71 / pencil-entry 14.82 / attempt-motion 15.1467 (timeline.json:280,498). `oned/transcript.txt` line 7 verbatim. `oned/assets/voice-04.wav` clean take (cut @14.567, ncc 0.989, INTAKE.md:111). Writing art: `oned/assets/card-poses.webp`, `oned/assets/pencil-poses.webp`, `oned/Writing-Set.blend`. `review/final_clock.json` beat 4 = 14.1–16.267 (beat window, voice starts 14.567); `review/spec.json:21` line matches.
- **B039** (W-0039): `flower/flower.py` image38() = B039 picture recipe (ChatGPT calls it beat 38: `flower/checkpoint38.json` speech = B039 line, frames 7298–7517 of `flower/Section-Zero-Glazed-Workshop.mp4`); `flower/vessels.json` 13 pins + speed offsets; `flower/38.wav` voice; ChatGPT "beat 39" (`checkpoint39.json`) = our B041+B042. `review/final_clock.json` key 39 = 259.933–264.867.
- **B040** (W-0040, extended): `workshop/` holds the snapshot beat — `voice/snapshot.wav` + `voice/takes.json` (take), `timeline.py` (flash = 'picture' − 0.12 s, shutter mix), `ending.py` memories() (flash exposure, photo slide to (210,580) 200×112, 2D card at (26,594) 176×86, depart before B042), `ending-cues.json`, `camera-shutter.oga`, `Radial-3D-snapshot.png`, `Radial-map-snapshot.png`, `HANDOFF.md` row 4:21.51, `beat-notes/Beat-40.pdf` (unread). Numbering trap: `pair/beat40.json` = a different line (older numbering); `beat_notes.py` calls the snapshot 38A. Cut flash measured at 265.133.
- B046 ← workshop/ending.py strip()/coords() fourth-slot reveal; workshop/beat_notes.py id '42' = our B046; voice/fourth.wav; final_clock '46' 291.633–295.433 (CTX-W-B046 12:00)
- B044: `pair/beat41.py` + `pair/beat41-assets/` (ChatGPT 'beat 41' = older wording of our B044; cabin-light recipe), cut times `workshop/HANDOFF.md` L21 (4:37.58). (CTX-W-B044)
- **B043** (W-0043): `workshop/ending.py` endframe() L131 + coords()/strip() = coordinate strip '[size, history, speed]' at (132,562), fades in at 'size'−0.46, per-word highlight; `workshop/voice/cutter.wav` + `voice/takes.json` name=cutter (words); `ending-cues.json` cutter origin 9.7 s rel. frame 7970; `review/final_clock.json` 43 = 274.067–280.933. Trap: `pair/checkpoint40.json` 'beat 40' is an older wording of this pair section, not B043.
- B047 ← workshop/ending.py corner() L94–113 axis recall; workshop/beat_notes.py id '43' = our B047; voice/perpendicular.wav; final_clock '47' 295.433–300.9 matches cut (spec/HANDOFF 3.37 s early) (CTX-W-B047 12:03:13)
- B050: computer/ beat "46" (notes.py L10, render.py L174–183 frame() t 9.7–19.5, shot_clock.py L13, review-word-timing.json [1], voice46.wav). ChatGPT computer ids: 45=B049, 46=B050, 47=B051 (matched by narration). (CTX-W-B050)
- `computer/` — ChatGPT beats '45'–'76' (our B049 onward; '45' = B049 'Remember this photograph?', '46' = B050 speed photograph). render.py frame(), notes.py shot_notes, review-clock.json durations, shot_clock.py poses. (CTX-W-B049)
