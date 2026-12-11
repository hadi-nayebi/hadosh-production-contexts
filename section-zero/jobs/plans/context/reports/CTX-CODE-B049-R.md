# CTX-CODE-B049-R — CODE read-only half (SPLIT, 3rd attempt rule)

Job: CTX-CODE-B049-R · beat B049 (= ChatGPT computer/ beat '45', first beat of "Beats 45–76") · row 2095.
Start 14:55:45 EST, end 14:57:xx EST. READ ONLY: no beat-file edit; a WRITE half pastes
`## PICTURE (from code)` from this report next run. json_writes=0.

## Authority / clocks
- Live fragments on muse/section-zero-polish (gh.py GET contents, status 200): b001-005 … b036-040 only.
  B049 is NOT built in live — no live STABLE to compare; authority_read=y (package read, live absent).
- SOURCE_MAP: B049–B063 → computer/ (README "Beats 45–76", notes.py, render.py, reveal.py, fleet.py,
  review-word-timing.json, voice46…56.wav). All cited files verified to exist; wc -l run before citing.
- Clocks (plans/context/CLOCK.md): cut 307.68–315.40 (CLK-ALL/CLK-2: "Remember" 307.58/307.80,
  "direction." ends 315.30); final_clock "49" 307.933–317.633. Scene t below is ChatGPT pose time
  (shot_clock.py poses '45':0, '46':9.7); scene t 0 ≈ cut 307.68.
- Hadi walkthrough (mandatory, B036–B070): step 7, HADI_WALKTHROUGH_20261211-1352.md:15 —
  "First photo grows (B049). as soon as we enter the computer immediately starts growing to become ...
  the first image that we took and then we replace the plot the arrows on the image with colorful
  arrows that are in the 3D void space they are flat for the 2D image" — src: hadi-chat 2026-12-11 13:52.
  No conflict with code found; code matches the walkthrough.

## PICTURE items (for the WRITE half to paste into B049.md `## PICTURE (from code)`)
- **photo.grow**: the single dot grows steadily into the first photograph (the radial-map film cell).
  render.py:166-171 — branch `if t<9.7` (beat '45', scene t 0–9.7); `scale=min(1,.008+(i+68)*.992/215)`
  grows the cell from ~0 to full size over frames i=-68..147; `layer(im,cell,p2,C,np.eye(2)*s2*scale,…)`
  with s2=.84 (render.py:59-61); cell2 = film('Radial-map-snapshot.png') (render.py:55).
  src: computer/render.py:166-171 — pass: CTX-CODE-B049-R — maturity: raw
- **photo.names-colour**: at scene t 4.95–5.6 the flat nameplates take their identity colours.
  render.py:170 — `cell=cv.addWeighted(cell2,1-ease(t,4.95,5.6),tinted_flat,ease(t,4.95,5.6),0)`;
  tinted_flat = tint_flat_nameplates(cell2,p2,s2) (render.py:61); palette identities.py:6-7 —
  13 boats, hex→BGR, e.g. canoe #77d4ae, kayak #b6a4fc, galleon #efb26a, houseboat #efa17e, cutter #bbd180.
  src: computer/render.py:170, computer/identities.py:6-7 — pass: CTX-CODE-B049-R — maturity: raw
- **photo.dissolve-halo**: the photograph dissolves with the tile from scene t 5.65–8.75, revealing the
  coloured arrows and a diffuse halo at the common origin.
  render.py:168 `extraction=ease(t,5.65,8.75)`; render.py:169 `im=plot(0,halo=True) if extraction else void.copy()`;
  render.py:171 layer opacity `1-extraction`; notes.py:8-9 shot note '45': "They dissolve with the tile,
  revealing the colored arrows and a diffuse halo at their origin."; halo = reveal.py:39-47 glow(),
  radius 124, BGR (62,83,75), called as glow(im,C,124,1) in plot() (render.py:123-124).
  src: computer/render.py:168-171, computer/notes.py:8-9, computer/reveal.py:39-47 — pass: CTX-CODE-B049-R — maturity: raw
- **arrows.flat-2d**: while the photo is up, the arrows are the flat 2D plot (plot(0)): 13 arrows from the
  common origin C=(640,360), width 3.6, colours from identities.color (render.py:121-130, plot() at
  render.py:118-131; `arrow(im,C,C+tip,color[n],3.6+1.4*progress)`; cutter hidden at progress==0,
  render.py:125-126 — cutter is first seen in the speed photograph, B050). No 3D turn yet in this beat.
  src: computer/render.py:118-131 — pass: CTX-CODE-B049-R — maturity: raw
- **words**: beat '45' narration clock (review-word-timing.json, beat "45", start 7.14, duration 9.7 per
  review-clock.json:3): Remember 7.27, photograph? 7.81, size 11.22, history. 12.33, direction. 14.82.
  (File is minified single-line JSON — wc -l 0; cited by beat key, not line.) Narration clock runs
  7.14 s ahead of pose time (entry beat occupies 0–7.14); word onsets above are narration-clock values.
  src: computer/review-word-timing.json beat "45", computer/review-clock.json:3 — pass: CTX-CODE-B049-R — maturity: raw
- **void.base**: background is the void — Computer-void-start.png with the 23-px centre dot inpainted out
  (render.py:20-23: mask circle (640,360) r=23, cv.inpaint), i.e. a dark empty 3D space, not the tabletop.
  src: computer/render.py:20-23 — pass: CTX-CODE-B049-R — maturity: raw

## GAPS (for the WRITE half / later passes; not resolved here)
- Cut-vs-code timing of the name-colour swap (scene t 4.95–5.6 ≈ cut 312.6–313.3) vs the spoken
  "size"/"history" words (cut ≈ 311.1/312.2 by CLOCK.md offsets) is unmeasured at 0.5 s — C pass owed.
- pose_time() mapping (shot_clock.py) between narration clock and pose clock not verified line-by-line;
  the 7.14 s entry offset above is inferred from starts, not from pose_time source.
- B049.md GAPS already list: cut_t0 unmeasured, C pass 304–315 at 0.5 s, take word times (now read above).

## SOURCES READ
| source | read | what it gave |
| live fragment dir, muse/section-zero-polish | y (gh.py 200) | fragments end b036-040; B049 unbuilt |
| computer/render.py (238 lines) | y | t<9.7 branch, plot(), film cells, halo call |
| computer/reveal.py (48 lines) | y | glow(), pose(), stream() |
| computer/notes.py (91 lines) | y | shot note '45' |
| computer/identities.py (123 lines) | y | 13-boat palette, tint_flat_nameplates |
| computer/shot_clock.py (44 lines) | y | poses '45':0,'46':9.7; starts |
| computer/review-clock.json (166 lines) | y | beat '45' duration 9.7 |
| computer/review-word-timing.json | y (by beat key) | beat '45' word onsets |
| computer/Direction-section-transcript.txt (83 lines) | y | "0:07. Remember this photograph? …" |
| HADI_WALKTHROUGH_20261211-1352.md:15 | y | step 7, first photo grows |
| CLOCK.md B049 row | y | cut 307.68–315.40 |
| cut every 0.5 s | n | read-only split half; C pass owed (not this job) |

## STATS
STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Dot grows into first photograph: scale .008→1 over frames i=-68..147, cell2 Radial-map-snapshot at s2=.84 — src: computer/render.py:166-171
2. Nameplates take identity colours at scene t 4.95–5.6 via tinted_flat; 13-boat hex palette — src: computer/render.py:170, computer/identities.py:6-7
3. Photo dissolves scene t 5.65–8.75 (extraction ease), revealing coloured arrows + halo radius 124 BGR (62,83,75) — src: computer/render.py:168-171, computer/notes.py:8-9, computer/reveal.py:39-47
4. Arrows are flat 2D plot(0), 13 arrows from (640,360), width 3.6; cutter hidden at progress 0 — src: computer/render.py:118-131
5. Beat '45' word onsets (narration clock): Remember 7.27, photograph? 7.81, size 11.22, history. 12.33, direction. 14.82; duration 9.7 — src: computer/review-word-timing.json beat "45", computer/review-clock.json:3
6. Void base is Computer-void-start.png with centre dot inpainted out (r=23 at 640,360) — src: computer/render.py:20-23
