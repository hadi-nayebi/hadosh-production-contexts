---
id: JOB-CONTEXT-ChatGPT-established
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: yes
  sourced_items: ?
  minutes: ?
start: "?"
end: "?"
branch: ?
---

# JOB CONTEXT — ChatGPT-established Section Zero (ALL fix workers must follow)

Status: OBSERVE+PLAN working memory. Every job = pending→observe→plan→execute→verify→condense in its document. Doing the job AND making the document are both the job. Documents alone = garbage; work without this context = garbage. Worker cap 5 min/task. Zero shortcuts, no conditional pass on a promise.

## Sources (read these, do not reinvent)
- Live film: v86 `3a2e836`, branch `muse/section-zero-polish`, repo `hadi-nayebi/hadosh-production-contexts`; player hadi-nayebi.github.io/section-zero. J0250 anchored visual storytelling in scene JSON (`story.visual_spine/motifs/rules`, units U04–U08, 66 beats); J0241 (Hadi 09:02) removed everything after B035 for rebuild from ChatGPT original assets — current film B001–B035, ends 240.952s.
- Root scene: `section-zero/muse-polish/system/scenes/section-zero-b001-035.final.json`; fragments `.../scenes/section-zero/b001-005.json` … `b031-035.json`. Three-way split: generic player / JSON holds EVERY decision (placement,timing,motion,camera,style,audio) / `assets/` media. If not in JSON, it does not exist. Never pixel patches, baked animated plates, ChatGPT cut MP4 as plates, or ChatGPT embedded Blender scripts (own scripts only). ChatGPT source stills/.blend/ceramics/fleet PNGs + DATA as text = fair game.
- Script truth: `plans/jobs/P062-full-video/final_script.json` (P065 lock); local `hidden_files/brief-p071/final_script.json`; PLN `hidden_files/brief-p071/PLN-P062-full-video.md` (J0086). Transcript Docs per Ravi r-006. Changed B007/B015/B027/B030/B036, recorded B032/B033 — exact wording only, no paraphrase in voice/captions.
- Standards: `hidden_files/brief-p071/STANDARDS.md` v1.1. Material: `hidden_files/brief-p071/MATERIAL_PROGRESSION.md` (Ravi 2026-12-10, Hadi rule). Dispatch/locks: `brief-p071/DISPATCH.md`, `ALLOCATION.md`, `NOEMA_GUIDE.md`. Defects: `hidden_files/earlier-audit/DEFECTS_B001-035.md`, `OBS_motion-meaning_B001-035.md`. Current audits: `hidden_files/ravi-zero-b001-015.md`, `ravi-zero-b016-035.md`, `ravi-takes-inventory.md`, `ravi-zero-player-patch.md`, `json-review-b001-035.md`, validator `validate_ravi_zero.py`.

## OBSERVE — established story/visual spine B001–B035
Pedagogy: audience discovers embeddings, never lectured definitions first. One primary event/beat, question before answer, picture proves each claim.
- U01 B001–B008 workshop opening: words→numbers without losing meaning; stop where idea breaks; try next move before answer. Photoreal room, floating 3D letter/number props — outside material progression, leave as established.
- U02 B009–B020 1D one number: canoe=2 yacht=4 galleon=8 on tray; lookup/name-tag (B010–B011); ratios are numbers not words — trade labels (B014), "twice" belongs to numbers (B015); order by size, farther right=larger (B016); era cannot fit size line (B017–B020). Flat printed numerals, brass rule/tray.
- B021 transition: add second number, camera lift, point on plane. Designed sticker→object moment required (peel/lift, volume, growing soft shadow) — cross-dissolve ghosting = defect.
- U03 B021–B035 2D two numbers (size × history): above line=long history, below=recent (B023); yacht modern/large, runabout modern/small (B024–B025); arrows from centre, direction > single value (B027); canoe/kayak alike direction, yacht different (B028–B030); more vessels (B031); canoe/hovercraft opposite yet both boats (B032); photograph/shutter B033 keep picture; houseboat/speedboat alike but speed differs, slide changes size/history (B034–B035) → forces third number next. Motifs: tray, arrows/direction, photograph recall, boats as controlled examples. Motor yacht (not sailing) everywhere; runabout ≠ speedboat.

## Material progression (Hadi rule, dimensions drive material)
1D B009–B020: flat stickers, die-cut edge, tight outline shadow. 2D from B021 lift B021–B035: 3D objects (ChatGPT turntables canoe/galleon 82f; motor-yacht turntable from spatial/yacht.blend, never sailing yacht). 3D B036–B048 refined/glass-like. Inside computer B049+: wireframe/alternating. Labels: on tray/boat/object = handwritten ink, NO plaque, leader if moved off; void category/axis tags backing only if contrast needs. Axis/area names on tray: ink on tray plane, no plaque ever.

## Voice modes (Hadi 02:57, P063/P064/P068)
Each line `{ravi, clone|null}`. MIXED default: clone only where take of CURRENT exact wording exists, else Ravi; clone starts same cue. RAVI ONLY: **all Ravi, ZERO clone, ZERO other, ZERO unknown**. Timeline timed to Ravi takes; placed voice clips never move without Ravi-serialized time insert. Ravi TTS speed 130 = 4.8–5.4 syl/s, −20.1 LUFS takes, 48k mono; never time-stretch clone. Current hard FAIL: 41 clips B001–B035, 20 Ravi, 21 missing B011–B031; root `voice_modes.modes.ravi.order=[ravi,hadi,previous]` fallback = designed defect. Fix order=[ravi] strict fail-closed (silence+FAIL list, never substitute), generate/place B011–B031 exact text, `voices.ravi` every clip, fix B033-01 mislabel. SFX only shutter B033/B040. Music continuous, bar-line edits, ducked 10–14 LU under voice, final −14 LUFS ±1, TP ≤−1 dBTP.

## Standards every sense
Motion: eased meaningful only, no still >3s, no pops/stop-start, one attention event at a time, ≤3–4 new elements/beat, stagger ~67ms, rest ≥25f before pulse/move again. Pulses: one per spoken mention of on-screen thing, one at a time ≥0.5s apart, peak −40..0ms before stressed syllable (target −20ms, from placed clip waveform), +10% scale, no colour change, never on moving/entering object. Camera: peak ≤6px/frame @1280×720, push ≤4%/s, ≥1s settled around moves, one shared transform per surface (props+camera never separate), centred framing, real depth/parallax. Labels: cap ≥34px @720p target, 27px hard floor, contrast ≥4.5:1 floor / ≥7:1 target over imagery, leader to named thing, move with object, 1–3 words never narration sentences, legible 412×915 portrait, no unmotivated dim/fade. Graphics/axes/arrows ≥3:1. Narration gaps preserved, unit pause 1.5–2s, do not shorten existing pauses. Known FAILs to fix/recheck on v86: late pulses B007/B021/B032/B034, B021 tilt ghost+tag unlock, B021–035 labels 13–16px, music join jumps, B022 6s dead hold, B035 unmatched slide, low-res canoe 132×53 (use 561×221 ceramic), B031–035 labels-only vs 3D rule.

## PLAN — how every fix worker works
1. Read this doc + your beat rows in final_script + fragment JSON + defect/audit rows before touching anything. State in job doc: beat, exact narration, visual claim picture must prove, material stage, voice identity.
2. Execute only asset creation / JSON update / JSON review in ≤5 min chunks; write result, files, hashes, durations into job doc same chunk. Pause in doc if blocked, move next job.
3. Never edit another lock's fragment without allocation; never push live branch/force-push; Ravi integrates; report every root touch. Heavy files Drive, never git.
4. Verify is separate worker, JSON-first then eyes/ears in player at phone size. Rough look OK only if objective defects pass; promise defects (Ravi-only, wording, identity) never conditional.

## VERIFY CHECKLIST — zero shortcuts, all must pass
- [ ] Validator: non-Ravi count = 0 (clone/other/unknown/missing/mislabel/unresolved all FAIL); root order=[ravi] strict; listen start-to-end Ravi-only, no other voice at any second.
- [ ] Every clip: exact final_script wording (ASR/listening), Ravi identity evidence, slot/duration/LUFS/sha256, no overlap, gaps preserved.
- [ ] Captions = narration verbatim; on-screen text 1–3 word labels only.
- [ ] Picture proves narration claim per beat; material stage correct; motor yacht; sticker→3D B021 designed, no ghost/double-exposure.
- [ ] No still >3s, no pop/jump, eased motion, camera ≤6px/f peak, shared transforms, centred.
- [ ] Pulses measured from placed Ravi onsets, −40..0ms, ≥0.5s apart, +10%, one at a time.
- [ ] Labels ≥34px cap (27 floor w/ written reason), contrast measured, leaders correct, portrait 412×915 legible, ink-no-plaque where required.
- [ ] Music bar-line continuous, ducking, −14 LUFS/TP; shutter only B033.
- [ ] Assets exist, hashes match, resolution sufficient; JSON parses, validator 0 errors/warnings, playUntil contiguous.
- [ ] Job doc condensed: what changed, evidence, lesson into playbook, remaining FAILs named. No PASS if any box unchecked.
