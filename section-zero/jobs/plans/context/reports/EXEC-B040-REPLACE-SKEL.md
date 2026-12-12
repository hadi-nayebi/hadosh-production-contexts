# EXEC-B040-REPLACE-SKEL — held B040 replaces skeleton on staging (queued)

2026-12-11 23:28-23:32 EST, row 5486. ZERO GitHub calls; stage-enqueue only.
Queued: 1797049909016-EXEC-B040-REPLACE-SKEL (3 files, spool snapshot at enqueue).

## What
Held package found locally: plans/jobs/BA-B040/wt5 (voice-b040 279.077 = CLK held value for
muse/sz-beat-B040@6bcf6c5; pushed.json last pushed 7fbc856, wt5 not proven byte-equal to 6bcf6c5).
Transplanted print-b040 + flash-b040 nodes, b040-snapshot asset + snapshot-b040.webp, and
sfx-shutter-b040 into current b036-040.json (base blob a3ca2ea8 = state.json rem at head 70dc97e);
removed skel-cap-b040 + retimed skeleton black to B041 start (skel-black-b041-045) in
b040-045.json (base blob 5496c492 = rem). Root untouched (ALT union preserved; queued
ATOM-PULSE-P4P5 touches disjoint fragments). Generic player untouched; decisions in JSON/assets only.
13-ray map + chips persist from B039 (boat pictures already faded in B039, tags only after).

## Clock (deviation from brief, measured)
Brief said start 278.907 = B039 end; that was pre-SKEL-FIX. Current staging B039 ends 278.237,
skeleton B040 278.237-281.173, voice 278.487-280.523 (SKEL-FIX-B040 dacffb7). Kept current clock
(contiguity + gap bands) instead of re-opening a 0.67 s hole.
"picture" onset on placed take = clip 0.48 s (20 ms RMS scan) -> film 278.967.
Flash peak = round((278.967-0.12)*30)/30 = 278.833 (workshop/timeline.py:26; PLN-B040-043-v2 r2-J2);
held nodes shifted +0.6333 node-time; shutter start 278.761 (first click 10 ms before peak).
Held flash was 0.94 s BEFORE voice (1.71 s before "picture", wrong vs cut) -> now on "picture"-0.13.
No picture pulse: flash is the cue (r2-D2); held pulse add-entries stripped.

## Files (sha256 / blob)
- system/scenes/section-zero/b036-040.json 626dd2c635fa... blob 5265ca8f9797
- system/scenes/section-zero/b040-045.json 0943cdea11d5... blob f61b4e3f4e36
- system/scenes/assets/cut-parity/b036-040/snapshot-b040.webp c384f1aa32eb... blob fe6618650a09

## Checks
validate_scene.py --no-smooth on mirror root: SUMMARY 0 errors, 39 warnings, 124 beats.
music_fill.py --check: edits current. Diff vs base mirror: only _readme/assets/audio_runs/nodes
(b036-040) and _readme/assets/beats/nodes (b040-045). Mirror work/exec-b040-mirror, script work/exec-b040/apply.py.
Not rendered/ear-checked; staging landing + Ravi phone/ear check owed. NOT live.

## Remaining vs cut (named, not hidden)
1 card bottom-right vs cut 2 cards bottom-left + 2D radial card (r2-D6); snapshot rendered from
held picture (grid/sticker era) -> remake from current frame (r2-A1); cards persist past B040
under B041 skeleton black until B041 is built.

STATS new_items=3 sourced_items=5 events_added=3 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=2 plan_ready=yes
CLAIMS:
1. Held wt5 is the local B040 package, voice 279.077 matching CLK held - src: plans/context/B040.md:40; plans/jobs/BA-B040/wt5/.../b036-040.json audio_runs
2. Current B039 end 278.237 not 278.907 - src: b036-040.json beats B039 (blob a3ca2ea8 = stage state.json rem); reports/SKEL-FIX-B040.md
3. Flash 278.833 = picture 278.967 frame-rounded -0.12 rule - src: workshop/timeline.py:26 via plans/context/B040.md:21; RMS scan this job
4. Validator 0 errors / music current - src: tools/validate_scene.py --no-smooth + tools/music_fill.py --check on work/exec-b040-mirror root, 23:31 EST
5. Queued id 1797049909016-EXEC-B040-REPLACE-SKEL, 3 files - src: stage_writer.py enqueue output 23:32 EST
