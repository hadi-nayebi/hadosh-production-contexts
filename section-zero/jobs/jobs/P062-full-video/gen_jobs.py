import json,os
P='/home/hatch/workspace/section-zero/polish/plans/jobs/pending/'
st=json.load(open('stretches.json'))
COMMON_V="""- V-A Validator: 0 errors / 0 warnings, smoothness 0.
- V-B Every asset referenced exists on the job branch (`sz_job.py assetcheck`).
- V-C Warm-PNG contact sheet (RENDER_LANE=fast, one call, ≤40 frames: start/mid/end of every beat + every key event) at 1280×720 AND phone crop 412×915; Ravi-or-reviewer LOOKS at every frame.
- V-D No frozen picture >3.0 s (frame-diff over the stretch at 6 fps from a fast proxy); no pop/jump (no element opacity step >0.32/frame, no position jump >12 px/frame at 30 fps).
- V-E Every on-screen word: letter height ≥34 px at 720p, contrast ≥4.5:1 on every sampled frame (incl. grade keys).
- V-F Audio over the stretch (from the mixed proxy): voice continuous per script, gaps between lines 0.4–1.0 s, no silence >1.0 s, music continuous (no cut inside the stretch), ASR recovers the script lines.
- V-G Pulses (if any): only on a spoken on-screen noun, peak −40…0 ms before stressed syllable, ≥0.5 s apart, never two at once.
- V-H Nothing changed outside the stretch's fragment(s) (diff), identity frames before the stretch byte-identical.
- V-I Rough-pass label: the 🎬 card says 'rough visuals' and lists known look issues; objective items V-A…V-H must PASS, look/taste may be rough."""
def write(name,title,deps,obj,exe,ver,est,lock):
    s=f"""# {name} — {title}

Created 2026-12-11 03:1x EST by J0086 (P062 plan: plans/plan/PLN-P062-full-video.md). Status: pending.
Depends on: {deps}
Lock: {lock}
Estimate: {est}

## Objective (Hadi 02:57: whole video, Ravi voice, rough visuals OK, all JSON+assets)
{obj}

## Execution list
{exe}

## Verification list
{ver}

## Logging
JOBS row (next truly unused J), TIMINGS rows per step with real `TZ=America/New_York date` stamps, AGENT_LOG start/end. Read ~/AGENTS.md rules first. Never run ChatGPT's embedded scripts; port their DATA as text only. No questions to Hadi.
"""
    open(P+name+'.md','w').write(s)
for x in st:
    ws=x['kind']
    if ws.startswith('workshop'):
        src="Reuse ChatGPT's workshop sources per plans/observe/CHATGPT_MATCH_B036-086.md (window-plate.png, glaze/flower speedboat+houseboat .blend → our own Blender stills via render_slot heavy lane, ≤120 s per hold; crt.blend/room-extension for B048) and the reviewed beat plan(s) in plans/B0xx-xxx.md (B036-040 = v3.2 with Hadi's B036/B038 notes)."
        est="build 45–75 min (JSON-M p75 9:51 × ~5 + BL-S 1:35 × ~10 stills + checks), verify 15–20 min"
    else:
        src="Build with the live generic space3d line layer (SPACE3D.md; existing arrow look §6: 6 px #5f3e16 shaft + 1.6 px #a67e4c highlight, 16×13 head; labels on leaders at tips; real depth/parallax, centred framing, no knot at origin, continuous travel). Coordinates = ChatGPT's DATA ported as text (pins.json, world.json, tables in home_space.py/language_space.py/concept_map.py) or our seeded data (plans/observe/3d-proto/data/*, seed 29). Reuse ChatGPT ceramics/fleet PNGs only where ≥2× display size; otherwise labels/arrows only (rough OK)."
        est="build 40–70 min (space3d JSON-M ×~6 + data port), verify 15–20 min"
    extra=""
    if x['job']=='P078': extra="\n   Follow plans/plan/PLN-P057-b082-visual-story.md (in progress) — if not landed when this job starts, build the minimal version: one people local map man→woman, same step arrow reused in brother→sister and king→queen, boat→boats and sail→sailed maps, pull-back flick, reduce to boat/houseboat/house."
    if x['job']=='P083': extra="\n   Follow plans/observe/OBS_boatness-arc.md + OBS_ness-highway.md (road with dangling name, wagon, perpendicular ness arrow, on-ramp merges via merge.fn 'exp'; P037 staggered-start crossing fix if merged, else keep road starts close together)."
    if x['job']=='P069': extra="\n   Shutter + soft flash at B040 only (the one allowed effect besides B033), matched to B033's flash."
    if x['job']=='P071': extra="\n   B048 CRT push is the smoothness reference: one eased JSON camera move into the void, no hard cut."
    obj=f"Build Beats {x['first']}–{x['last']} ({x['n']} beats, ≈{x['len']} s, script start ≈{int(x['start']//60)}:{x['start']%60:04.1f}): {x['desc']}. Every moment has eased, communicative motion (no still >3 s), legible labels on a phone, keyed to the measured Ravi takes via named beat cues so a later clone swap or retime is a few numbers. Rough look is acceptable; everything lives in the stretch fragment(s) + assets, nothing baked or patched."
    exe=f"""1. Branch `muse/sz-{x['first'].lower()}-{x['last'].lower()}` off current live head; confirm pipeline/wt == live (DISPATCH §9 step 0).
2. Read: final script rows {', '.join(x['ids'])} in plans/jobs/P062-full-video/final_script.json; the beat plan(s); measured take lengths + word onsets from P064 MANIFEST (placeholder-ravi/).
3. {src}{extra}
4. Write nodes/tracks/cues into the stretch fragment(s) created by P066 (beat IDs stable; keys reference beat cues, not absolute seconds).
5. Place voice clips for these beats per P068's timeline (if P068 has not landed, use P064 MANIFEST lengths + 0.6 s gaps and note it).
6. Pulses only per STANDARDS (named on-screen nouns).
7. Run the verification list; fix every objective FAIL in the same run.
8. Hand to its VERIFY job (P086 template, separate agent); on PASS integrate via `sz_job.py integrate --card` (🎬 'Beats {x['first'][1:]}–{x['last'][1:]} rough build, Ravi voice'), rebased on live head, no force; refresh pipeline/wt."""
    write(x['job'],f"BUILD {x['first']}–{x['last']} ({ws})","P066 (fragments+duration), P064 (Ravi takes), P068 (timeline) — may start data/asset prep before they land",obj,exe,COMMON_V,est,f"stretch fragment(s) for {x['first']}–{x['last']} only")

write('P065','SCRIPT LOCK: final narration into JSON + docs','—',
"Make the final overnight script (plans/jobs/P062-full-video/final_script.json, 122 beats, ≈13:54) the single source: beat narration fields in root + fragments, VOICE_BATCH_arc-v4.md, whole-narration Doc (B007 ticked original, B015 quoted twice, B027, B030, B036, B075a, family→category, B099 without 'three journeys'), so P064 takes, captions and Doc all say the same words.",
"""1. Diff final_script.json against every narration field in root + 22 fragments + beat plans; list mismatches.
2. Update narration/caption text only (no timing) on branch muse/sz-script-lock; validator.
3. Update VOICE_BATCH + J0057 changes.py/order.json; update the Doc entries in place (same style), counts at top.
4. Send the text list to P064 if any of its takes used older text (re-take those lines).
5. Integrate --no-card 'captions/narration text only, no picture or sound change' OR with a 📖 card if Ravi prefers; refresh wt.""",
"- Every beat's narration == final_script.json text (script check, 0 mismatches).\n- Validator 0/0.\n- Doc spot-check 10 entries by eye.\n- P064 MANIFEST texts == final_script texts.","~15–20 min (PLAN/JSON-1 class)","root + all fragments narration fields only (short hold)")

write('P066','STRUCTURE: full-length timeline, fragments for new beat IDs, live duration rule','P019 variable-stretch config, P021 time-insert merge (do them inside this job if still pending)',
"Make the scene able to hold the whole ≈14-minute video: fragments for every stretch in PLN-P062 (incl. new IDs B075a, B079a, B082a–d, B086a–e, B092a–b, B094a–j, B097a; retired IDs removed), root duration + beats table from P068's timeline, generic include unchanged, and the CONTIGUOUS-PREFIX rule so live plays exactly up to the last verified contiguous stretch.",
"""1. Apply plans/plan/split_config.arc-v4.proposal.json adjusted to PLN-P062 §2 stretch list (P069–P085) via P019 tooling; merge P021 time_insert + sz_job.py --add if not merged.
2. Create empty-but-valid fragments per stretch (beats, cues, empty nodes) with the final script text.
3. Add root field `integration.playUntil` (generic: player stops/ends at that time) = end of last contiguous verified stretch; player support if missing (generic, tiny).
4. Identity: B001–B035 frames byte-identical; validator 0/0.
5. Integrate --no-card (structure only; nothing visible changes) and refresh wt.""",
"- Identity 10/10 byte-identical B001–035.\n- Validator 0/0, 122 beats, stable IDs, no gaps/overlaps.\n- Live loads at 412×915 and ends at playUntil (screenshot).\n- assetcheck 0 missing.","~30–45 min (TOOL 3:20 med ×~4 + JSON-M + checks)","root + fragment files (whole-scene lock, keep short; first on the critical path)")

write('P067','AUDIO: one continuous score for full length + auto-duck','P066 duration',
"Extend workshop-score.mp3 (only score; 262 s, no stems) on bar lines to cover the full ≈14-min video as ONE continuous bed: bar/phrase-aligned loops with equal-power crossfades declared in JSON (no baked loops), auto-duck under voice from the voice clips (no hand keys), mix −14 LUFS integrated, true peak ≤−1 dBTP; never copy ChatGPT's off-bar 4:00 loop. Per plans/MUSIC-EXT.md (P005/P012).",
"""1. Beat/bar grid of the score (tempo, downbeats) → MUSIC-EXT §4 segment list; choose phrase-length segments to fill duration ending on a cadence near the end.
2. Write score segments + crossfades + duck settings in root `audio`/`score` JSON (generic player features; add generically if missing).
3. Render audio-only mix of whole timeline; measure loudness/TP; listen at every join.""",
"- Every join on a downbeat (±10 ms), crossfade ≥ 1 beat, no audible bump (spectral/level check ±1 dB).\n- −14 ±0.5 LUFS, TP ≤ −1.\n- Voice above music by ≥ 12 dB during speech (duck).\n- Ravi listens to all joins.","~30–50 min (AUD-M + RES)","root audio/score only")

write('P068','VOICE TIMELINE: place all Ravi takes, retime beat clock','P064 takes (+P063 schema)',
"From P064's measured Ravi takes, compute the beat clock for the whole video (line length + 0.4–0.8 s gaps by punctuation/talking point, beat ends at next line start) and write it once into the root beats table + per-stretch cues, placing every voice clip in both modes' schema (P063). B001–B035 keep their picture timing via time_insert where lines changed length (B007, B013–B031 are P051's — coordinate, don't duplicate).",
"""1. Read MANIFEST (lengths, word onsets) for all beats.
2. Compute timeline; write `beats[].start/end` and named cues per beat (line start, stressed-syllable cues for nouns on screen).
3. For B032–B035 and B036+ place clips; for B001–B031 only consume P051/P052c results.
4. Output timeline.json for builders; integrate (audio-only change, 🎬 card 'Whole video narration placed, Ravi voice').""",
"- ASR full-timeline audio matches final script (≥95% words, every line present).\n- No silence >1.0 s, gaps 0.4–1.0 s.\n- Total ≤15:00.\n- B001–B035 picture identity where lines unchanged.","~25–40 min","root beats/audio + all fragments' audio clips")

write('P086','VERIFY template: one per BUILD job (P069–P085)','the BUILD job handoff',
"Separate-agent verification of each stretch build, running only that job's verification list, PASS/FAIL with evidence (contact sheet links, numbers). FAIL never blocks: each failed item becomes a fix for the build agent in the same run; objective items must pass before merge, look/taste items are recorded on the card as rough.",
"1. Warm-PNG sheet + fast proxy of the stretch from the job branch.\n2. Run V-A…V-I.\n3. Write plans/verify/VER-<job>.md, upload sheet to Drive working; return PASS/FAIL list.",COMMON_V,"~15–20 min each (CHK 2:00 med ×~6)","read-only")

write('P087','FULL-LENGTH CHECK + morning review proxy','all merges done (or 06:30 EST cut-off, whichever first)',
"End-to-end check of the live video as Hadi will hear it: phone-size screenshots every ~20 s across the whole length in both voice modes, audio-only full mix checked (ASR, gaps, loudness, music continuous), then one captioned review proxy of the whole video (640×360, 24 fps, header: version/commit/beat/timecode) uploaded to Drive Section Zero/review-clips, plus a one-screen morning summary: what's rough, what's verified, live version.",
"1. Live page at 412×915 portrait + landscape: loading → Play → voice-mode switch → seek every 20 s; screenshot each.\n2. Audio-only full render both modes; measure.\n3. Chunked heavy proxy render (≤120 s holds), concat, captions/header.\n4. Ravi watches/listens the whole proxy (contact sheet at 1 fps + full listen) before anything is sent.\n5. Upload; write morning summary.",
"- Both modes play end to end, no missing-asset notice.\n- Full-length ASR == script; no silence >1 s; −14 LUFS ±0.5; TP ≤ −1.\n- No frozen >3 s anywhere (frame diff).\n- Proxy uploaded, Drive link opens.","~90–120 min (proxy render dominates; RND-R chunks)","read-only + Drive")

write('P088','DOC: whole-narration Doc = final overnight script','P065',
"Make the whole-narration Google Doc match the overnight build exactly, with each line's NEW timecode in the built video (from P068's timeline), so Hadi can read along while he watches in the morning.",
"1. Rebuild/patch Doc entries from final_script + timeline.json.\n2. Mark 'In the video tonight in Ravi's voice' / 'your voice (mixed mode)'.\n3. Counts at top.",
"- 10-entry spot check vs live captions.\n- Timecodes within ±1 s of live.","~15 min","Doc only")
print('ok')
