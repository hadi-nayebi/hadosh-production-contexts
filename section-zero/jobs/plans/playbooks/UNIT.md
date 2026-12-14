Load first: plans/CONTEXT_HUB.md

# UNIT — unit PDF storyboards: create, iterate, alternate, apply, verify
Source: Hadi 2026-12-12 12:35 (unit PDF = approval anchor), 12:45–12:47 (15-min iterations, ≤2 balloons/panel, multi-page, atomic jobs Ravi+Noema), 13:24 (first-glance score + ETA, comic test, collage), 13:46 ("this format … continue to complete its information … when this is marked it releases a lot of new jobs … alternate versions of the unit PDF feed different JSON units … the video should start improving because we consolidate these PDFs"). Cite `src: hadi-chat 2026-12-12 13:46 UNIT`.

## The loop in one picture
FRAMES → DESC → PANELS → COMIC → BUILD (score) → ITER … until score ≥ 90% → Hadi review → approved = 100% → APPLY (PDF ↔ beat files/JSON mismatches → ATOM/ALT rows → staging) + VERIFY (live frames/audio measured against the approved PDF).
Side branch: ALT = a reasoned alternate unit PDF → a proposed `variants` block → ALT-ADD rows (playbooks/ALT.md) → circle-button A/B in the player. Never blocks on Hadi's pick (Hadi 2026-12-11 23:02).

## Reference kit (Unit 1, copy the shape; never the content)
`plans/context/units/unit-01/`: PANEL_SPEC.md (A4 landscape, 2×2, 16:9 panels, ≤2 balloons / ≤30 words per panel, ≤20 words per balloon, balloons only on still background, ≤20% of panel, exact transcript placed by code, grey strip panel·beat·spoken time), panel_list.json, build_pdf_ravi.py (cover score + checklist + change log + transcript, storyboard pages, timeline strip, description, appendix; `DESC=<desc.json> python3 build_pdf_ravi.py <frames_dir> <out.pdf> <version>`), consolidation.json (weighted checklist, score computed by the builder, never typed), desc_v2.json, groundtruth/ (captions.json word times by ASR, events.json + TIMELINE.md = every JSON key in scene seconds with its JSON path, v1/ frames + INDEX.csv), comic_test/RETENTION.md (restyle recipe + 10-point retention checklist).

## Ground truth rules (every family)
- Truth = OUR player render from the scene JSON (live branch for approved/live beats, `muse/sz-next` for staged beats), never ChatGPT's cut, never earlier generated images. Prove the scene used equals the branch head (blob sha of root + fragments) or say "unproven" on the cover.
- Times = scene seconds as seen on screen. Where a node clock lags (Unit 1: camera keys ~2.13 s behind), write both and add a one-clock row.
- Narration = what the audio actually says (ASR words), checked against JSON. A mismatch is a finding, never silently picked.
- No-frame stretches (beats not yet built, ~after the cut's useful 10–12 min): JSON layout sketch method (below), never text-only drawing (text-only kept 60% in Unit 1 Test B).

## Lettering
Balloon prose follows plans/context/units/LETTERING_STANDARD.md (Hadi 2026-12-12 13:49: Noema's handwritten dyslexia-friendly lettering, keywords bigger/bold, toned down — recognisable, not exaggerated).

## Quality bar
Score from consolidation.json (same 10 items + weights as Unit 1, unit-specific evidence). ≥ 90% before a version goes to Hadi as "ready for approval"; every ~15 min a version still goes out in whatever state (Hadi 12:45). Hadi approval = the last 1 point = 100% (Hadi 2026-12-12 15:33: "real 99%… I will be the last 1%").

## Families (all: owner as in the row; reviewer = a DIFFERENT fresh worker reading only artifacts, CORE R18; one enqueued commit at the end via `context/jobcommit.py <ID> "<what>" --files <exact list>`; binaries ≤ review size, PDFs also copied to Drive Section Zero `review-clips/`)

### UPDF-FRAMES-<unit> (T2, ~20–30 min, longer allowed)
In: scene JSON (branch head), UNITS.md window, captions/events from `tools`/capture2.py via `tools/render_slot.sh` (render cap 1).
Do: write `units/unit-NN/groundtruth/{captions.json,events.json,TIMELINE.md}` like Unit 1; render frames at each line's onset/peak/end and each animation key start/peak/end into `groundtruth/v1/` + `INDEX.csv` (time, beat, json_path, why) + `contact_v1.jpg`. No-frame beats: render the JSON layout sketch instead (`groundtruth/sketch/sNN.png`): flat 16:9 blocking drawing of every node visible at that time from its x/y/scale/opacity tracks, labelled boxes, camera from the camera keys.
Done: every spoken line has ≥1 frame or sketch; INDEX.csv rows = files; blob-sha proof line or "unproven".

### UPDF-DESC-<unit> (T2, ~20 min)
In: groundtruth/ files + frames. Do: `desc_vN.json` — one entry per panel: spoken text (ASR = JSON), start–end, what moves meanwhile in plain words with scene seconds and JSON path, findings (clock lag, mismatches). Written independently of any other description (two writers → a third worker diffs; the frame settles disagreements).
Done: every line of the unit covered; every movement in TIMELINE.md inside the unit window mentioned or marked `non-visual: why`.

### UPDF-PANELS-<unit> (T2, ~10 min)
In: desc, captions, PANEL_SPEC.md. Do: `panel_list.json` (panel, beat, frame/sketch, balloons exact text, linked balloons split at commas). Done: ≤2 balloons and ≤30 words per panel, every word of the unit's narration appears exactly once, hinge sentence of the next unit is the last panel.

### UPDF-COMIC-<unit> (T2, ~25 min per ≤8 panels; split rows by panel range)
In: frames/sketches, RETENTION.md recipe (frame as the only input image; prompt names every prop and quotes on-screen text exactly; no text/balloons/SFX; not newspaper). No-frame panels: sketch as base image + approved comic panels of earlier units as the asset sheet.
Do: `comic/cNN.png` 2048×1152 + per-panel retention score (10-point checklist) in `comic/RETENTION.md` + `comic/contact.jpg`. Done: every panel ≥ 9/10 and the range average ≥ 90%; any drift fixed or listed with its panel.

### UPDF-BUILD-<unit> (T2, ~15 min)
In: all of the above. Do: copy build_pdf_ravi.py into the unit folder (unit id/paths only changed), build `~/workspace/your_files/section-zero/unit-NN-storyboard-vK.pdf`, consolidation.json computed, change log line per version. Look at every page rendered (pdftoppm) and fix overlap/cropping/empty half-pages. Done: PDF opens, score printed from consolidation.json, every page viewed.

### UPDF-ITER-<unit>-vK (T2, ~15 min, repeats)
Do: one iteration = fix the lowest-scoring checklist items you can reach in 15 min, rebuild vK+1, fresh worker marks every panel CONFIRMED/OFF/MISSING/NEW against frame + desc; OFF/MISSING → redo that panel. Done: score strictly higher than vK or a named blocker row; new PDF + change log line. Stops at ≥ 90% → main chat sends it to Hadi.

### UPDF-ALT-<unit>-<letter> (T4 low tier, ~40 min, longer allowed)
In: approved or current unit PDF, ARC file, Hadi's dated words. Do: an alternate unit PDF `unit-NN-storyboard-ALT-<letter>.pdf` changing ONE reasoned thing (story beat order, a camera move, a visual metaphor, wording) with a written reason + ARC step + source on its cover; plus `units/unit-NN/alt-<letter>/variants.proposed.json` in the VARIANTS.md shape (fork/rejoin beats, option container) and one ALT-ADD row per changed beat (playbooks/ALT.md). Never a silent replacement; the default keeps playing.
Done: alternate PDF + proposed variants block validates against VARIANTS.md fields; ALT-ADD rows minted with target files.

### UPDF-APPLY-<unit> (T1, waiting-hadi until approval; ≤1 slot; each child row ≤8 min)
Trigger: Hadi approves the unit PDF → set `unit-NN.json` `approved: true` + PDF sha. Do: diff the approved PDF (desc + panel times + balloons) against beat files `plans/context/<BEAT>.md` and the JSON; every mismatch → one ATOM row (JSON value/asset) or ALT row (wording/story) with target file + measurable change; land only via `context/stage_writer.py enqueue` to `muse/sz-next`. Done: mismatch list file `units/unit-NN/APPLY.md` with each mismatch → row id; beat files carry `unit_pdf: <sha>` anchor line.

### UPDF-VERIFY-<unit> (T1, waiting-hadi until approval; ≤1 slot, ~20 min)
Do: re-render the unit from the live (or staged) branch after APPLY rows land; measure each panel moment (frame diff vs approved panel frame, ASR words, pace 4.8–5.4 syl/s, caption times, one clock). Done: `units/unit-NN/VERIFY.md` table with numbers per panel; any miss → ATOM row. A machine-only pass is not a verify (needs ASR/ear/phone numbers).


## STANDARD — Unit 1 approved 100% (Hadi 2026-12-12 18:26 EST, "this becomes our standard")
Gold standard: `plans/context/units/unit-01/unit-01-APPROVED-v9.pdf` (sha256 3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98), shared on muse/sz-jobs (public with the video). Every reference/unit PDF lives in its GitHub job dir `plans/context/units/unit-NN/` (local copy in your_files allowed, never local-only). Cite `src: hadi-chat 2026-12-12 18:26 UNIT1-APPROVED`.

### UPDF-MATCH-U<NN> (T2, repeats; one row per unit)
Every other unit iterates its unit PDF to MATCH the approved Unit 1: same PANEL_SPEC, LETTERING_STANDARD, one clock (screen seconds + JSON key table), consolidation.json items/weights (approval = 1 point), fresh-worker panel check 0 content / 0 look, independent cross-check, Noema review. Runs FRAMES→DESC→PANELS→COMIC→BUILD→ITER underneath.
Boundary first: a unit's MATCH row stays `waiting-boundary` until Hadi agrees that unit's boundary (Hadi 18:26: define boundaries with him unit by unit, then start its jobs). Unit 2 = B009–B020 proposed 18:26 → rows 6997–7002 + 8424 pending; units 03–21 rows 8474…8654 waiting-boundary.
Done: consolidation.json ≥ 99.0 with every item but approval full; PDF in the repo unit dir + your_files; main chat sends it to Hadi for the last 1%.

### UALT-U<NN>-<n> (T4, ≤1 slot; never blocks a default)
An alternative version of a unit aimed at its PURPOSE in the video (Unit 1 = YouTube opening: hook, retention, the question). One lens per row (e.g. hook-first, question-first cold open, opening camera move), REASON.md with an outside source + ARC step, alternate unit PDF in the approved format, `units/unit-NN/alt-<n>/variants.proposed.json` with a unit-level fork (unit start) and rejoin (unit end / next unit hinge), then ALT-ADD rows → JSON variant playable through the A/B circles. Default keeps playing. Unit 1 rows: 8434, 8444, 8454 (7003 folded into 8454).

### UALT-ABUNIT (T2) — A/B machinery at unit scope
Generic `scope: unit` on the existing variants machinery (player stays video-agnostic, options are JSON). Validator accepts a planted unit-scope variant, refuses a rejoin outside the unit; default identity render unchanged. Row 8464.

### Unit concept
A unit = one talking point + its beats + its variants/alternatives: plans/context/units/UNIT_CONCEPT.md.

## Capacity
Approved units: APPLY/VERIFY ≤1 slot until first rows reviewed effective (Unit 1: rows 7168–7208 released 18:26). Unit N+1 creation rows run at T2 while unit N iterates. APPLY/VERIFY of approved units hold at most 1 slot (learning share) until their first rows prove effective in review. ALT rows only fill idle slots (T4).

## TRANSCRIPT FIRST (Hadi 2026-12-12 18:52)
Unit consolidation order: (1) the full unit transcript read straight through, exactly as spoken in the video (every beat, every sentence, from the live/staging JSON `written.narration`, plus A/B wording variants listed separately), no notes or visual talk; consolidate it with Hadi until all prose is there; (2) only then add the visual layer.

## STRENGTHS & WEAKNESSES (Hadi 2026-12-12 19:19)
Every unit gets plans/context/units/unit-NN/STRENGTHS_WEAKNESSES.md, written while its PDF drafts are built: what lands (keep, protect in every variant) and what is weak (each with screen time, evidence from frames/transcript, and the ARC step it hurts). Weaknesses are the seed context for that unit's ALT/A-B variant jobs; they never change the default until Hadi has approved the unit at 100%. Row family UNIT-SW, one per unit, released when the unit's boundary is agreed.

- ONE UNIT AT A TIME (Hadi 2026-12-12 20:23): never introduce the next unit until Hadi accepts the current unit after a full one-listen transcript. Units establish the transcript first so PDFs build on them as the visual reference for the rest of the video. No rushing.

- 80% VISUAL CHECKPOINT (Hadi 2026-12-12 20:36): when any unit PDF computed score passes 80%, stop polishing and show it to Hadi; he stamps the visual layer (accept as final) or gives feedback before more polish. Description = existing video motion per line; only new beats get new intentional motion design, labelled proposed.

## 80% GATE = ACTUAL VISUALS (Hadi 2026-12-13 00:23, binding)
A unit PDF cannot score 80 or above unless EVERY beat/panel has an actual visual: a frame from our player, or — where the film is a black card, empty void, placeholder, missing slot or not built yet — a NEW panel created in the established style (extended from our established shots/assets, consistent with the walkthrough/ARC), labelled "NEW VISUAL (not yet in film)". Proposals may sit beside visuals, never instead of them. Scoring rule: any panel without an actual visual caps the total at 79. Hadi only stamps visual layers that are fully visual.

## VISUAL NARRATION + WHY IT WORKS (Hadi 2026-12-13 21:41; standard context/units/VISUAL_NARRATION_STANDARD.md)
Every unit PDF at or aiming for ≥80 carries two written sections besides panels and transcript:
1. **VISUAL STORY** — continuous narration per beat with times: camera position and every move (toward what, push/pull/orbit, zoom out/in and why), every asset by name, its representation, frame position, how it appears/moves/transforms/leaves, transitions. One line per panel does not count.
2. **WHY IT WORKS** — what the picture carries that the words do not; how picture and narration land the idea together (setups/payoffs, recall, reveals).
Source: `unit-NN/VISUAL_NARRATION_v<N>.md` (headings `# VISUAL STORY`, `# WHY IT WORKS`), written from live/staging frames + desc json + beat files + appendix (what the film actually does; TARGET items labelled), rendered as text pages inside the PDF. Gate: `python3 context/units/visual_gate.py --narration <pdf> <score>` → score capped 79 if either section is missing/short (≥300 / ≥120 words). Fresh checker verifies narration against panels. Approved units (1, 3) get it as an appendix; approval unchanged.
**Per-panel descriptions (Hadi 21:48 reinforcement):** panels are still images, so EVERY panel gets its written visual description beside it — in VISUAL_NARRATION_v<N>.md a `## P<n> — <beat> <time>` block (≥25 words: what moves, how, camera move, timing within the beat), rendered on the panel's page (beside/under the panel) — plus the unit Visual Storytelling sections (`# VISUAL STORY`, `# WHY IT WORKS`). Applies to ALL unit PDFs (U12–U14 Noema; U06/U08/U11 at next rebuild; approved units as appendix). Gate `visual_gate.py --narration` checks every panel id in desc_v<N>.json has its block; `--panel-test` planted cases.
