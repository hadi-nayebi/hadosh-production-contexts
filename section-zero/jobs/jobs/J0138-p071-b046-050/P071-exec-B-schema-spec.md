# P071 EXECUTE prep B — JSON schema / build spec (rough B046–B050)

Worker B, one phase only. Start 2026-12-11 05:14:13 EST, end 05:15 EST (America/New_York; see report).
Sources read: `P071-job.md` (OBSERVE+PLAN+r-004 note), `audit/root.json`, `audit/b031-035.json`,
`brief-p071/repo-b046-050.json`, `playbooks/JSON-M.md`, `JSON-P.md`, `IMG-T.md`, plus
`audit/SPACE3D.md` and STANDARDS §6 for type/plaque numbers. No build/push/HQ/Hadi message.

## 0. Pushback first (objective defects in the plan as written)

1. **Fragment-only nodes are currently invisible.** Root `film.children` ends at
   `$include section-zero/b031-035.json#/nodes/in-film-7`. Root includes b046-050 only for
   `beats/assets/cues/signals/tracks/audio_runs` — **no `nodes` include**. Adding nodes to
   `b046-050.json` alone renders nothing. EXECUTE must either (a) use r-004's additive-root
   permission for exactly one include line
   `{"$include":"section-zero/b046-050.json#/nodes/in-film-8"}` appended after in-film-7
   (and, only if spike fails, additive `spaces`/`cameras`), or (b) confirm P110 slate work
   already added that slot at execute-time head. Re-check head first; do not assume.
   This is the single highest-risk item: validator may pass an invisible fragment.
2. **12 rays exist, not 13.** b031-035 word-map has 12 boat rays/chips (table §7). The 13th,
   `cutter`, is in the B046-050 plan/`identities.py` order but has no ray, chip, coords or
   colour in the audited files. Do not invent cutter geometry/colour. Build 12, report
   `ray-cutter` missing, or get identities/world data from Ravi. Claiming 13 = fake.
3. **Identity colours for 11 boats are not in audited files.** Every b031 shaft is
   `rgb(96,78,45)` width 2.6, head/pin `rgb(88,68,36)`/`rgb(46,80,56)`. Only houseboat
   `#79E0DC` and speedboat `#EFA17E` (swapped, plan §0v3.4) are documented. Use the measured
   shaft colour for the other 10 present boats (≥3:1 on void must be frame-checked; it is
   dark — on `#020409` it will likely fail 3:1, so brighten as a *named deviation* or use
   capsule colours `rgb(54,66,40)`+`rgb(135,150,92)`), never invent a palette.
4. **Big narration type conflicts with STANDARDS redundancy rule** (1–3 word labels, never
   full narration) and with label/ray legibility if overlaid on the picture. r-004 overrides
   for the rough pass, so: reserve a bottom band (picture action above y≈540), narration
   plaque in that band only, max 2 lines, cap ≥40px, and drop/shrink nothing else to fit it.
   If a beat cannot hold both, narration wins per r-004 and the beat's labels move up.
5. **Pulse `amount` discrepancy:** JSON-P/STANDARDS say +10% scale, attack 0.15, release 0.20;
   live b031 signals use `amount:0.15, attack:0.08, release:0.35`. Follow JSON-P for new
   pulses (0.10/0.15/0.20) and note it; copying b031 values silently breaks the playbook.
6. **No `text`/`rect`/`line` node type exists** in root+b031 (only `group|image|path`, plus
   documented `space3d`). All words = IMG-T image plaques; all rectangles/lines/dots = `path`.
   Any spec snippet with `"type":"text"` will not render.

## 1. Fragment envelope (exact, from repo-b046-050.json)

```json
{ "_readme": ["...unchanged..."], "stretch": {"id":"b046-050", "...": "unchanged"},
  "beats": [ /* 5 beats, unchanged */ ],
  "nodes": { "in-film-8": [ /* ONE list of top-level groups, see §2 */ ] },
  "signals": { /* pulse-* only, §5 */ },
  "cues":    { /* say-<word>-b04N -> seconds, §5 */ },
  "tracks":  { /* fragment-level named tracks only if needed; usually {} */ },
  "assets":  { /* ravi-b046..b050 unchanged + new plaques/print, §6 */ },
  "audio_runs": { "voice-b046-050": [ /* byte-identical, §6 */ ] } }
```

- `nodes` is a dict of **include slots**, each value a **list** of nodes
  (b031: `nodes:{"in-film-7":[wordmap-names, word-map, snapshot]}`).
  Name ours `in-film-8` (next after in-film-7) and add the root include (§0.1).
- Asset `src` paths are relative to the **root scene file**, not the fragment.
- Canvas 1280×720, fps 30, background `#020409` (root). All coords are frame px, y down,
  unless a node has `box`+`origin` local coords (ray-teal pattern, §3).

## 2. Node types (only these)

### group
```json
{"id":"b046-050-rough","type":"group","time":[296.985,329.091],
 "why":"P071 rough B046-B050; stand-ins named in report",
 "tracks":{"opacity":[[296.985,0],[297.285,1,"smooth"],[328.791,1,"hold"],[329.091,0,"smooth"]]},
 "children":[ /* beat groups in paint order: room overlay, axes, crt, void, narration */ ]}
```
Fields seen: `id,type,children,time,why,tracks,box,origin,grade,camera,clock`.
`time:[start,end]` gates visibility; use `1000000000.0` end only for things that truly live
on into later beats (b031 rays do; ours must end 329.091 or hand off explicitly to B051 —
ending at beat end with opacity already 0, or holding pose, avoids a pop at 329.091).

### image (plaques, chips, print, narration, room/CRT stills)
```json
{"id":"plaque-history-void","type":"image","asset":"label-history-b046",
 "box":[180,150,220,64],"origin":[0.5,0.5],"time":[311.875,329.091],
 "why":"History axis plaque, cap 36px as rendered",
 "tracks":{"opacity":[[315.0,0],[315.3,1,"smooth"]],
           "scale":{"base":1,"add":[{"signal":"pulse-history-b049","out":"scale","gain":1}]}}}
```
`box:[x,y,w,h]` is the rendered box. Pulse targets **must** have `origin:[0.5,0.5]`
(b031 pulsed chips do; unpulsed chips omit origin). Asset rendered at 2×–4× box (IMG-T;
label-size asset is 4×, node scale 0.25 in its original use — if reusing that asset, match
its box/scale convention or cap height will be wrong).

### path (lines, axes, rects, dots, leaders, grid, CRT screen)
```json
{"id":"axis-size-void","type":"path","time":[311.875,329.091],
 "path":{"d":"M 640 360 L 1080 360",
         "strokes":[{"color":"#e8e2d0","width":4,"cap":"round"}]},
 "why":"size axis",
 "tracks":{"draw":[[315.2,0],[315.9,1,"smooth"]],"opacity":[[315.2,0],[315.4,1,"linear"]]}}
```
Path fields: `d` (SVG path, absolute px or local if `box` given), `strokes:[{color,width,cap,
dash:"6 4"}]`, optional `fill:{color}`. Rect = closed path + fill, `strokes:[]`
(print-card pattern: `box:[0,0,100,100], origin:[0,0]`, tracks x/y/stretchX/stretchY).
Dot = arc path (ray pin: `M x y a 3.6 3.6 0 1 0 7.2 0 a 3.6 3.6 0 1 0 -7.2 0`, fill+stroke).
Leader = dashed 1.1px path `dash:"6 4"`, colour `rgb(88,84,66)` (brighten on void).
`draw` track 0→1 grows a path from its start (capsule/ray-halo pattern) — use for axes/rays
instead of opacity-only fades. `deliberateCut:"reason"` exists (flash) — do not use to hide pops.

### space3d (documented, zero live use — spike-gated)
```json
"spaces": {"void": {"camera":{"mode":"orbit","type":"perspective","fovY":40,
  "tracks":{"target":[0,0,0],"azimuth":[[320.891,0],[322.4,24,"smooth"]],
            "elevation":18,"distance":9}}}}
{"id":"void-3d","type":"space3d","space":"void","box":[0,0,1280,720],"depthSort":true,
 "prims":[{"id":"axis-speed-3d","kind":"arrow","from":[0,0,0],"to":[0,0,2.2],
           "color":"#efa17e","width":4,
           "head":{"shape":"triangle","length":16,"width":13,"fill":"#efa17e"}},
          {"id":"ra-size-speed","kind":"rightAngle","at":[0,0,0],"axes":[[1,0,0],[0,0,1]],"size":0.35}]}
```
Prim kinds needed here: `line|arrow` (from/to), `rightAngle` (at/axes/size), `grid`
(plane/extent/step), `leader`. Prim tracks: `draw,opacity,scale(+signals),color,solid,
headOpacity,carry,lift,dim`. Labels in space = image nodes with
`anchor:{space,point,offset:[px,px]}` — never canvas text. **Where top-level `spaces`
lives for a fragment is unproven** (root has no `spaces` key). Spike order: fragment
`spaces` → if ignored, additive root `spaces` (r-004) → if still failing, 2D path fallback
(precomputed projection keys; still JSON-only). Do not build B049/B050 twice: spike first.

## 3. Tracks / keys / easing (exact shapes)

- Scalar: `"x":0` · Keys: `"opacity":[[t,v],[t,v,"smooth"],...]` — first key may omit ease;
  ease names seen live: `linear`, `smooth`, `hold`. SPACE3D also documents `standard,
  decelerate, accelerate, emphasized, ["bezier",x1,y1,x2,y2], ["trapezoid",ramp]` —
  unproven in 2D tracks; prefer `smooth`/`linear`/`hold` in fragment tracks.
- Props: `x,y` (px offset added to box), `scale`, `opacity`, `angle` (deg, group with
  `box:[cx,cy,0,0],origin:[0,0]` — ray-teal pattern), `draw`, `stretchX,stretchY`.
- Pulse scale is a dict, never keys: `"scale":{"base":1,"add":[{"signal":"pulse-x-b049",
  "out":"scale","gain":1}]}`. Multiple pulses = multiple `add` entries (chip-canoe).
- Dense per-frame linear keys are the live norm for baked motion (camera/print). For authored
  rough motion use few `smooth` keys (JSON-M: few keys + named easing). Validator smoothness
  hits on stop-start/axis-stop/back-steps/pops: a `smooth` move must not reverse, and
  consecutive moves on one prop must not stop dead between them — overlap or hold ≥1s settled.
- Opacity steps: no step >0.32/frame (VERIFY V-D); fade ≥0.25s. `time` gate + opacity 1 at
  gate start = pop. Always fade in from 0 inside the gate.
- One transform per surface: children of a moving group inherit it; never animate a prop
  and its parent surface separately for the same move (JSON-M/STANDARDS).

## 4. Timing table (placed voice = master; voice never moves)

| Beat | Beat window | Voice | Visual events (rough, re-anchored) | Narration plaque |
|---|---|---|---|---|
| B046 | 296.985–301.281 | 297.085–300.485 | 296.985 tag row in (fade+slide, settled by 297.6); comma+`?` slot opens 298.6–299.4; slow drift to 301.281 | in 297.085, out 300.785 |
| B047 | 301.281–307.379 | 301.381–306.582 | axes draw 301.5–302.6; right-angle marks 302.6–303.4; hold/drift, `?` stays; dim tag row 306.6–307.379 | in 301.381, out 306.882 |
| B048 | 307.379–311.875 | 307.479–311.079 | CRT screen push 307.6–310.6 (one smooth move, peak ≤6px/fr); settle 310.6–311.875 on centred dot | in 307.479, out 311.379 |
| B049 | 311.875–320.891 | 311.975–320.094 | print grows 312.0–313.2; lift to rays 313.4–314.6; size/history axes+plaques 314.6–315.8; houseboat label 316.0; drift | in 311.975, out 320.394 |
| B050 | 320.891–329.091 | 320.991–326.991 | speed axis reveal 321.2–322.2; tip lift stagger 323.2–324.2 (30ms×12); slow drift through tail 326.991–329.091; end pose held | in 320.991, out 327.291 |

Rules: no still >3.0s anywhere (drift counts only if visible: ≥2px/s or opacity/draw change);
camera/push peak ≤6px/frame, scale ≤4%/s; ≥1s settled after B048 push before B049 print;
events ≥0.2s before their naming word; B050 tail is a hold, no new primary event.

## 5. Cues + signals/pulses

Cues are a flat dict name→seconds: `"cues":{"say-fourth-b046":<onset>, ...}`.
Signals reference cues by name (b031 pattern), so retiming = editing cues only:
```json
"signals":{"pulse-fourth-b046":{"type":"pulse","at":"say-fourth-b046","amount":0.10,
  "attack":0.15,"release":0.20,"mention":"B046: \"fourth\" (onset, placed clip)"}}
```
Wait — check semantics: JSON-P says signal `at` = onset − attack − 0.02, but b031 cues are
named `say-*` and signals point at them directly, so in live data the **cue** must already
hold onset−attack−0.02, or peak lands late. EXECUTE must verify against one b031 pulse +
word_times before writing ours, and state which convention the cue holds. Do not guess.

| Pulse signal | Word / beat | Target node (origin 0.5,0.5) | Onset source |
|---|---|---|---|
| pulse-fourth-b046 | fourth / B046 | tag-q | align B046 clip |
| pulse-perpendicular-b047 | perpendicular / B047 | axes-b047 group* | align B047 |
| pulse-three-b047 | three / B047 | axes-b047 group* | align B047, ≥0.5s after previous |
| pulse-size-b049 | size / B049 | plaque-size-void | align B049 |
| pulse-history-b049 | history / B049 | plaque-history-void | align B049 |
| pulse-direction-b049 | direction / B049 | ray-houseboat-void group* | align B049 |
| pulse-plane-b050 | plane / B050 | plane-grid-void* | align B050, after lift ends |

*Group pulse: scale dict on the group with `box:[cx,cy,0,0],origin:[0,0]` (ray-teal angle
pattern) so it scales about its centre; verify in spike, else pulse a plaque/chip instead.
Peak = onset−20ms, ≥0.5s apart, never simultaneous, +10%, no colour change.
Onsets must be measured on placed Ravi clips (vosk/whisper or envelope estimate labelled
estimated) — **no onset numbers are given here because none were measured in prep**.

## 6. Assets + audio preservation

New asset entry (IMG-T): `{"src":"assets/opening/muse/b046-050/<name>.webp","sha256":"<hex>",
"note":"..."}` — `w/h` in IMG-T playbook are not in live asset entries (only src/sha256/note
in 1671/1672 root assets); include sha256 always, w/h optional. Never overwrite a shared
asset in place; new files under `assets/opening/muse/b046-050/`.
Reuse by new id pointing at existing src: `print-b049` →
`assets/opening/muse/b031-035/J0065-snapshot-6322.webp` (sha dab18bd7…);
`plaque-size-void` → root `label-size` src `assets/opening/muse/b021-025/J0013-label-size.webp`.
Audio: `assets.ravi-b046..b050` and `audio_runs.voice-b046-050` (5 clips, gain 0.861,
times §4) must be **byte-identical** after edit — assert by script before/after, not by eye.

## 7. Ray / word-map data (b031-035, measured; 12 boats)

Origin cluster ≈ (688,489). Shaft `rgb(96,78,45)` w2.6 butt; head `rgb(88,68,36)`;
pin `rgb(46,80,56)` r3.6. Chip boxes are b031 screen boxes (reuse as B049 end layout only
if fan is registered to print; otherwise scale about origin to fan span ≥540px).

| boat | shaft start | tip | dx,dy | len | chip box |
|---|---|---|---|---|---|
| galleon | 691.38,487.14 | 896.19,364.47 | 204.8,-122.7 | 238.7 | [906,309,122,42] |
| yacht | 691.88,489.95 | 924.63,534.63 | 232.8,44.7 | 237.0 | [952,515,96,42] |
| runabout | 684.02,489.94 | 471.39,529.68 | -212.6,39.7 | 216.3 | [330,517,148,42] |
| kayak | 684.24,487.71 | 467.69,400.70 | -216.6,-87.0 | 233.4 | [347,361,101,42] |
| canoe | 684.39,487.38 | 518.23,402.72 | -166.2,-84.7 | 186.5 | [488,355,104,42] |
| coracle | 684.47,487.23 | 418.97,337.20 | -265.5,-150.0 | 305.0 | [306,311,119,42] |
| longship | 689.03,485.35 | 727.59,348.13 | 38.6,-137.2 | 142.5 | [558,291,139,41] |
| trireme | 690.20,485.89 | 798.90,326.41 | 108.7,-159.5 | 193.0 | [709,295,123,42] |
| carrack | 690.81,486.41 | 867.98,313.79 | 177.2,-172.6 | 247.4 | [794,257,121,42] |
| speedboat | 690.69,492.12 | 752.38,557.81 | 61.7,65.7 | 90.1 | [556,529,164,42] |
| houseboat | 691.00,491.79 | 772.39,560.85 | 81.4,69.1 | 106.7 | [744,573,166,39] |
| hovercraft | 691.58,490.88 | 906.57,590.69 | 215.0,99.8 | 237.0 | [930,561,160,42] |
| cutter | **missing** | **missing** | — | — | **missing** |

Void colours: houseboat `#79E0DC`, speedboat `#EFA17E`; others measured shaft colour
(§0.3 contrast risk). B050 lift sign/magnitude per boat (speed z) is **not** in audited
files — do not invent above/below assignments; get world/identities data or label the lift
schematic in the report. Fan span as-is: x 419–925 = 506px < 540px plan minimum, so scale
fan ×1.15 about origin (span ≈582px) or accept/report the shortfall.

## 8. Plaques + narration type (IMG-T)

- Axis plaques: cream `(248,239,216)`, ink `(60,60,38)`, NotoSans-Bold, cap 36px rendered,
  padding ≥0.38 cap, 2px darker rim, asset 4× (label-size note). Box height ≈64px at cap 36.
  Sentence case: Size / History / Speed. Contrast ≥7:1 by construction.
- Chips (boat words): stoneware plaque, NotoSans-Regular 28px in asset, box h≈42 — cap as
  rendered is below 34px target; chips are inherited art, do not shrink further; only
  houseboat label is required readable in B049 (void style: `#F2EEF6` Bold cap≥34, leader
  1px, backing plate if keep-out fails).
- Narration (r-004): one IMG-T asset per beat, 2×, transparent or solid dark plaque
  (alpha≥0.9), cream/near-white ink, cap ≥40px, ≤2 lines, box within `[90,548,1100,140]`,
  fade 0.3s in/out, hold ≥ chars/17 s. Text = exact beat narration (§4 / fragment beats).
  Generate with PIL/SVG script, measure cap on rendered frame, check 412×915.

## 9. Id list (new, fragment-owned; no collisions with audited ids)

`in-film-8` (slot), `b046-050-rough`, `tag-row-b046`, `chip-size-b046`, `chip-history-b046`,
`chip-speed-b046`, `tag-q-comma`, `tag-q`, `axes-b047`, `axis-size-b047`, `axis-history-b047`,
`axis-speed-b047`, `ra-b047-1..3`, `crt-screen-b048`, `void-origin`, `void-halo`,
`print-b049`, `fan-void`, `ray-<boat>-void` + `-shaft/-head/-pin` (12 boats),
`axis-size-void`, `axis-history-void`, `axis-speed-void`, `plane-grid-void`,
`plaque-size-void`, `plaque-history-void`, `plaque-speed-void`, `label-houseboat-void`,
`leader-houseboat-void`, `card-b050`, `narr-b046..b050`.
Assets: `label-history-b046`, `label-speed-b046`, `label-houseboat-b046`, `chip-q-b046`,
`narr-b046..b050` (assets), `print-b049`, `plaque-size-void` (reuse srcs §6).
Check every new id against root+b031 id sets by script before writing (validator catches
dangling refs, not necessarily duplicate ids across fragments).

## 10. Validator / pitfalls checklist

- `python3 tools/validate_scene.py system/scenes/section-zero-b001-035.final.json`
  (from muse-polish) → 0 errors, 0 warnings, smoothness 0. Copy SUMMARY line.
- Dangling asset/signal/cue ids; duplicate ids; `$include` slot actually reachable (§0.1 —
  render one frame at 315s and confirm fan visible, validator alone cannot prove this).
- Pops: time-gate starts, opacity steps >0.32/frame, scale jumps; stop-start/back-steps in
  key sequences; axis-stop at ease joins.
- Identity outside 296.985–329.091 unchanged (frames before/after); B050 end pose = B051
  start pose or explicitly handed off; no node with end=1e9 leaking into later beats.
- Voice byte-identical (§6); pulses §5 spacing/peak; labels cap/contrast on rendered frames
  at 1280×720 and 412×915; graphics ≥3:1 on void (dark shaft colour is the risk).
- Heavy frames/clips to Drive review-clips, never git; branch `muse/sz-noema-b046-050`;
  never push `muse/section-zero-polish`, never force-push.
