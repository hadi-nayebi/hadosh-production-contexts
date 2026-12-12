# REVIEW-EXEC-B041 (row 5569) — verdict on EXEC-B041 row 5536

Effective: **yes** (partial, disclosed). FIX-2155: new_items 16 (2 fragment
JSON + 13 Regular chips + MANIFEST, all new keys/files), duplicates 0,
gaps_closed 1 (B041 caption-on-black → settled-flower still hold queued).
No -R redo: effective, and blocked steps are named/owed below, not hidden.
Stage enqueue 1797050653370-EXEC-B041, 16 files, ZERO GitHub, NOT live.

Verified claims (6 ok / 0 wrong, local evidence only):
1. Bases newest landed: queue bases b036-040 44ce9f22 and b040-045 f61b4e3f
   equal state.json rem exactly; chips are new paths (base null); root NOT
   enqueued by this job, so no stale-root overwrite. Newest queued root
   (ALT-ADD-B062 1797050789927, after B041) carries music.gainKeys (3 keys)
   and ALT variant refs (19 alt-bNN); worker mirror root is stale (no
   gainKeys) but was never queued. Fragments carry SKEL chain:
   skel-cap-b042..b045 + skel-black-b042-045 remain, B042-B045 skeleton.
2. A1 chips: 13/13 sha256 match MANIFEST.json in spool; font
   NotoSans-Regular (apply.py /usr/share/fonts/truetype/noto/NotoSans-Regular.ttf),
   cap 34.0 px@720p, contrast 10.08, cream 246,235,210 / text 39,59,51 /
   outline 91,95,78; b039-chip_* repointed to b041-045/chip_*.png (no
   boundary swap). No Bold.
3. J1/J2/J3/J4: skel-cap-b041 node+asset gone; skel-black-b042-045 local
   281.866667 = film 284.0 (root clock local = film-2.1333), so black starts
   at B042, flower holds through B041. 13 rays (cutter #c18324 amber,
   houseboat #288055, speedboat #93461f, rest #27535b), 13 halos, 13 chip
   sprites, 13 leaders; no boat-hull sprites in b039-map (boat pictures
   absent, name plates stay per PLN-B041 D3/D4, no duplicate words).
   No window-plate.png/stage.jpg reference in either B041 fragment
   (grep 0 hits; inherited room plate only, stage.jpg trap avoided).
   print-b040 held opaque (opacity 1 from local 276.95, end 1e9), no depart.
   Pulse: cue say-arrows-b041 281.453 film, signal at cue-0.15 attack 0.15
   release 0.20 amount 0.10 → peak 281.453 = onset 281.473-20ms; width
   tracks on 13 rays + 13 halos + origin-dot scale; no "same" pulse.
   P1: generic pulse exists player.js:237 pulse(), no player edit queued.
4. Validator/music: worker mirror validate_scene.py --no-smooth SUMMARY
   0 errors, 40 warnings, 124 beats; music_fill --check edits current.
   Re-ran on newest assembly (queued ALT-B062 root + spool B041 fragments +
   queued SKEL-FIX-B061/ALT fragments): music current; validator 1 error,
   B056 contiguity (362.651 vs B055 end 368.063) from queued SKEL/ALT work,
   0 errors attributable to B041.
5. S0/J6: voice-b041 281.173-283.608667, B042 voice 284.0, gap after speech
   end 283.348 = 0.652 (J5 target 1.64 not met, disclosed); root score
   untouched by this job, music_fill current on newest root.
6. Queue: STAGE_QUEUE.jsonl entry 1797050653370-EXEC-B041 lists exactly the
   16 files above; spool copies match report blob shas d0870309/325a4383.

Plan steps: S0 done · A1 done · A2 BLOCKED (2nd 2D radial card missing,
r2-D6 debt; popping in at B041 would break D8) · P1 done (existing generic)
· J1 done · J2 done · J3 done for print card (2nd card = A2) · J4 done
(width/scale pulse deviation disclosed, heads would poke) · J5 partial
(why-tag on beat+voice done; 1.64s shift BLOCKED, gap 0.652, cascade owed
SKEL-FIX chain, target B042 onset 284.988) · J6 done · R1 BLOCKED
(playwright absent, cold render >180s timeout; VERIFY must render warm,
phone/ear after landing owed).

events_added recount: B041.md EVENTS table 6 data rows (pre-existing);
EXEC added 1 exec.queued line, now maturity checked.

playbook fix: EXEC reports must state node-clock vs film-clock on every
retimed skeleton node (281.867 local = 284.0 film) so reviewers do not
misread a correct retime as covering the beat.
