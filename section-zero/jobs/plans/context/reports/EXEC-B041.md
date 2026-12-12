# EXEC-B041 — settled-flower still hold replaces skeleton (queued, partial)

2026-12-11 23:34-23:45 EST, row 5536, PLN-B041 (row 5431). ZERO GitHub; stage-enqueue only.
Queued: 1797050653370-EXEC-B041 (16 files). Mirror work/exec-b041-mirror, script work/exec-b041/apply.py.

## S0 (measured)
Bases = newest landed per path: b036-040 blob 44ce9f22 (ATOM-SPACE3D-LINES landed mid-job;
rebased onto its mirror copy so its leader/axis/lens changes are carried, not overwritten),
b040-045 blob f61b4e3f (EXEC-B040-REPLACE-SKEL 1797049909016 landed), root untouched
(ALT union preserved; queued ALT-ADD-B056 root disjoint). Flower/camera/print-card nodes
already end at 1e9 in b036-040 — B041 was only covered by skel-black+caption. Voice
281.173-283.609, speech end 283.348, pace 5.06, gap before 0.65 (SKEL-FIX-B041, untouched).
"arrows" onset clip 0.30 s (10 ms RMS scan) = film 281.473 [F].

## Done (film order)
- A1: 13 chips re-rendered Noto Sans Regular (not F3-A2 Bold), cream 246,235,210 /
  text 39,59,51 / outline 91,95,78, r5, cap 34.0 px@720p, contrast 10.08, same canvas
  sizes as landed set; assets/cut-parity/b041-045/chip_*.png + MANIFEST.json (sha256 each);
  b039-chip_* assets repointed so Regular set is on screen from B039/B040 exit (no swap
  at B041 boundary, PLN-B041 D4).
- P1: generic pulse ability already in player (signals pulse + track add; player.js
  pulse()/val()), no player edit, no B041 code in HTML.
- J1: skel-cap-b041 node+asset removed, skel-black retimed to B042 (skel-black-b042-045,
  node 281.866667); settled flower/fixed camera extend across boundary, no re-grow.
- J2: D2 entry colours on 13 rays (houseboat #288055, cutter amber #c18324, speedboat
  #93461f, rest ink #27535b, halo #f8e7c6 already); 13 rays/13 plates/13 leaders inherited;
  boat pictures opacity 0 since node 271.7167 (tags stay, no duplicate words).
- J3: print-b040 card held opaque through B041 (opacity 1, end 1e9), no depart keys.
- J4: cue say-arrows-b041 281.453, signal pulse-arrows-b041 at [cue,-0.15] amount 0.10
  attack 0.15 release 0.20 (peak = onset-20 ms); width +10% on 13 rays (base 8 gain 8)
  + 13 halos (12/12), origin-dot scale +10%; plates no pulse; NO "same" pulse, no
  sweep/dim/rings. Deviation: width/scale pulse, not radial lengthen — player arrow head
  does not follow pivot-origin shaft scale, so lengthening would poke shafts past heads.
- J6: root score untouched, continuous/ducked by existing music plan; music_fill current.
- J5 (partial): deliberate-silence _why (PLN-B041 D6 text) on B041 beat + voice-b041.

## Blocked / partial (named)
- J5 timing: gap after still 0.652 s (B042 onset 284.0 after SKEL-FIX-B042 compression),
  target 1.64 (onset 284.988). Shifting B042+ cascades every downstream fragment + music
  anchors and invalidates queued SKEL-FIX/ALT bases; owed to SKEL-FIX chain re-run with
  the why-tag target. Voice/pace/gap-before untouched.
- A2: second card (2D radial 176x86 @(26,594)) still missing — only print-b040 card
  bottom-right (known r2-D6 debt from EXEC-B040); popping a new card in at B041 would
  break D8 entry identity, so not invented here.
- R1: review render blocked — system python has no playwright; venv-capture cold render
  timed out >180 s with no file. No frames/sheet; VERIFY must render (warm server).
- Not landed/live at report time; Ravi phone/ear after landing owed.

## Files (sha256 / blob)
- system/scenes/section-zero/b036-040.json 1fb3d42d1cef... blob d08703097329 (base 44ce9f22)
- system/scenes/section-zero/b040-045.json e2868ffcb455... blob 325a4383beb6 (base f61b4e3f)
- system/scenes/assets/cut-parity/b041-045/chip_*.png x13 + MANIFEST.json 1cd86c20674b...
  (per-chip sha256 in MANIFEST.json)

## Checks
validate_scene.py --no-smooth: SUMMARY 0 errors, 40 warnings, 124 beats.
music_fill.py --check: edits current. Root/player untouched; decisions JSON/assets only.

✅ Fixed: B041 was caption-on-black hiding the settled flower, with Bold plates and teal
cutter/houseboat rays → skeleton removed, Regular plates from B039 on, D2 cut colours
(cutter amber), arrows pulse keyed (validator 0 errors, queued 1797050653370).

STATS new_items=16 sourced_items=9 events_added=1 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=2 plan_ready=yes
CLAIMS:
1. Bases newest landed: b036-040 44ce9f22 ATOM carried, b040-045 f61b4e3f B040 landed - src: stage state.json rem + spool/queue check 23:44 EST
2. "arrows" onset film 281.473, pulse peak 281.453 = onset-20ms - src: 10ms RMS scan B041_ravi.wav clip 0.30s + voice-b041 281.173
3. Chips Regular cap 34.0 contrast 10.08 - src: apply.py PIL render, MANIFEST.json in mirror
4. Validator 0 errors / music current - src: tools/validate_scene.py --no-smooth + music_fill.py --check on work/exec-b041-mirror 23:44 EST
5. Queued 1797050653370-EXEC-B041, 16 files, ZERO GitHub - src: stage_writer.py enqueue output 23:45 EST
