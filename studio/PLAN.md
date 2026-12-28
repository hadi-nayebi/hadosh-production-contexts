# Quadrillion, rebuilt as a studio would make it (Blender only)

Dec 26, 2026. Replaces the round 1-28 pipeline (web-player engine drawing motes over a painted Blender backdrop). That pipeline kept two copies of the city that drifted apart (the 2:11 river break), found the story and the camera on final renders (28 rounds), and graded renders instead of approving boards. Retired.

## How studios do it (and what we take from it)
Sources: Blender Studio pipeline docs (https://studio.blender.org/tools/pipeline-overview/introduction): use Blender for everything, rely on its linking system, departments in order editorial/previz, concept, assets, shot assembly, animation, lighting, rendering, review, grading. Editorial runs a story edit in the Video Sequencer (https://studio.blender.org/tools/pipeline-overview/editorial-and-previz). Industry pipeline: script, voice, boards, animatic (story reel), layout/previs, assets, animation, lighting, render in passes, composite, mix (https://cgspectrum.com/blog/guide-to-animation-pipeline).

Rules we take:
1. Each stage is locked before the next starts, and every stage after the script is checked against the stage before it. Story and camera are decided where changes cost minutes (boards, animatic, layout), never on final renders.
2. One scene owns everything: the camera and every element live in the same Blender shot file. Nothing is drawn on top by another program.
3. Assets are built once, in their own .blend files, and linked into shot files (library overrides where a shot needs to change one).
4. Build only what each shot's camera sees.
5. Every count, stream and growth is a Geometry Nodes system with exact, seeded numbers tied to the script (no randomness beyond 1%).
6. Review by fresh workers at four points: animatic, layout, style frames/lighting, final. Hadi approves nothing; his standing notes and the review gate (/mnt/project-files/quadrillion/review-gate-checks.md) are the bar.

## Measured on this machine before planning (no graphics card, 4 CPU cores)
Test frame 1920x1080: Workbench 1.1 s, Cycles (CPU, 16 samples, denoised) 9.1 s, Eevee 67.7 s (software OpenGL). So:
- boards, animatic and layout/previz render in Workbench (seconds per pass);
- final frames render in Cycles CPU with low samples and denoising, not Eevee;
- a real test shot is measured in stage 5 and the render schedule is set from it (budget: about 4,440 frames at 30 fps for 2:28, provisional until the v8 take is timed).

## Stages
| # | Stage | Made by | Output | Locked when |
|---|---|---|---|---|
| 0 | Method | lead | this plan, a studio-pipeline skill | - |
| 1 | Script | transcript team: writer + reviewer | script v8 (80% Hadi's words, at most +20%, his phrases kept, transitions added), line-by-line diff against his original; voice: v7 take kept where the words are kept, new take only for changed lines; word timings | reviewer finds no line that breaks his rules |
| 2 | Boards + animatic | board team + reviewer | one board per beat (Grease Pencil in boards.blend), PDF contact sheet, animatic edited in the Video Sequencer to the voice (animatic.mp4) | reviewers agree each picture serves its line, the arc builds, scale logic holds, no move-stop-move is planned |
| 3 | Style frames | look team + reviewer | 3-5 finished Cycles stills: city, cloud, token streams, electricity, type, palette | reviewers pass figure-ground, softness, legibility |
| 4 | Layout / previz | layout team + reviewer | layout.blend: grey boxes, the real camera, every move timed to the voice; previz.mp4; a frame-by-frame camera scan (speed, heading, turn) | camera scan clean, one continuous camera plan, no cuts |
| 5 | Assets | asset team | assets/*.blend, each built by a Python script; a test shot measured for seconds per frame | each asset passes a turntable check |
| 6 | Shots, animation, lighting | shot team | shots/shNNN.blend linking the assets, animation from the layout, lighting | lighting test frames pass review |
| 7 | Render + composite | render | view-layer passes, composited in Blender, edit in the Video Sequencer | gate checks pass |
| 8 | Sound + final review | mix + fresh reviewers | voice, music and effects mixed to the audio rules; the full review gate | review gate passes, 50+ score, no objective fault |
Delivery: the Pages link plays the Blender render (720p watch copy with seekable controls), plus the Claude Drive folder.

## File structure (branch quadrillions/claude-scale)
```
studio/
  PLAN.md                  this file
  method.md                the studio method, step by step (also a skill)
  01-script/               script-v8.md, diff-vs-original.md, voice/ (take, word timings)
  02-boards/               boards.blend, boards.pdf, beat-sheet.md
  03-animatic/             animatic.blend (Video Sequencer), animatic.mp4, reviews/
  04-style/                style.blend, frames/*.png, reviews/
  05-layout/               layout.blend, previz.mp4, camera-scan.md, reviews/
  assets/                  city.blend, cloud.blend, power_grid.blend, river.blend, room2017.blend,
                           tokens_gn.blend, type.blend, materials.blend
  shots/                   sh010.blend ... (link assets, overrides)
  scripts/                 build_<asset>.py, make_boards.py, make_animatic.py, layout.py,
                           assemble_shot.py, render_shot.py, scan_camera.py, comp.py
  comp/                    comp.blend, edit.blend, mix/
  reviews/                 every worker review, by stage
watch/                     the delivered 720p render and poster
```
Rendered frames stay out of git (local disk and the Claude Drive folder); the branch keeps the .blend files, scripts, documents and the watch copy.

## Dec 28 change of order (after Hadi's 10/100 on camera and detail)
Hadi watched animatic v7: the big arc holds; camera angles, attention to detail and the rest are 10/100. An independent cinematographer scored it 14/100 (03-animatic/review-camera-v7.md) and a fresh art reviewer scored the style frames 28/100 (04-style/review-style-v3.md). Cause, in our process: the camera was solved from rules (speeds, stops, text size) and frames were checked against rules; no frame was composed as a picture for its line, and no style was defined beyond palette and contrast. Our story and rules reviewers scored 90 because they checked rules, not pictures.

What studios do here, and what we now do:
- **Visual development before style frames** (04-style/bible/): a one-page style bible with a reference board (painted-storybook 3D, in the spirit of Blender Studio's open films), one design for the token cloud used everywhere, character designs, a colour script across the film, and a render-rule test (lighting and shading approach) recorded here before any asset.
- **Key frames before the camera path** (05-keyframes/): 20-25 composed hero frames, each with a stated subject, angle, height, lens and depth planes, drawn as layout thumbnails and then painted to the bible; each must score at least 7/10 from a fresh cinematographer and a fresh art reviewer, frame by frame.
- **Layout then solves the one continuous camera through the approved key frames** (05-layout/), dropping any camera rule that fights a good frame (e.g. always facing west), and keeping the client's motion rules.
- **Reviewers are calibrated to Hadi's scores**: every review scores pictures as he does (his 10/100 on v7 is the anchor), not only rule compliance.
