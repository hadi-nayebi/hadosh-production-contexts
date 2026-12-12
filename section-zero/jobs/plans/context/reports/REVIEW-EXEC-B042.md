# REVIEW-EXEC-B042 (row 5596) — verdict on EXEC-B042 row 5570

2026-12-12 00:02 EST. Effective: **yes** (partial, disclosed). FIX-2155: new_items 5 (2 fragment JSON + 2 active
chips + MANIFEST, all new keys/files on staging), duplicates 0, gaps_closed 3 (OPEN-1 dim timing,
OPEN-2 cards, OPEN-3 plate colour measured). No -R redo: effective; blocked steps named/owed.
**LANDED on staging** muse/sz-next batch cedd9e4 (23:53:23 EST, with ALT-ADD-B066). NOT live.

Verified claims (7 ok / 0 wrong, local evidence only, zero GitHub):
1. Base chain: worker bases d0870309 / 325a4383 / 37baa13d = git hash-object of work/exec-b041-mirror
   files = EXEC-B041 landed blobs (batch 4c8c2cb 23:48:40); state.json rem now = acdfd46b / 50b53a7c /
   0e8fac4b = report blobs. Key-by-key: ATOM-SPACE3D 44ce9f22 → EXEC-B041 d0870309 removed 0 leaves;
   d0870309 → acdfd46b removed 4 leaves only (width.base scalar 8/12 on pair rays+halos, replaced by
   keyed tracks starting at the same 8/12), changed only _why/_readme strings; all other keys additive.
   b040-045: only B042 skeleton removed (skel-cap-b042, skeleton block) and skel-black renamed
   b043-045 from node 284.532667 (= film 286.666, B043 onset); B043-B045 untouched. Root not enqueued.
2. JSON/assets only: queued file list = 2 fragments + 2 PNGs + MANIFEST; player.js untouched.
   Generic support exists: player.js:84/532 keyed base+add, :525 color track, :247 out 'glow' — no
   do-nothing switch.
3. Validator re-run by reviewer on work/exec-b042-mirror (root 711de25e): SUMMARY 0 errors, 38
   warnings, 124 beats; music_fill --check: edits current.
4. Cut match (review-cut-2e35928.mp4 271.70 / 273.50): camera fixed, 11 rays+tags dimmed, pair plates
   light green (1485 px ≈171,201,169 at 273.5 vs 290 at 271.7) = build (focus ease film 284.07→284.75,
   alpha 0.26, pair #205f4d 8→12 px, active light-green plates). Departure: cut keeps a keepsake-card
   sliver on the table bottom-left; ours removes it — correct under D5 (no boat picture with tags).
5. Boat tags vs pictures: houseboat/speedboat sprites fade out node 271.72 (film 273.85); print-b040
   card fades node 281.2767→281.8067 (film 283.41→283.94) before B042 start 284.0; no boat picture
   live in B042 window, 13 tags legal.
6. Pulses: signals at cue−0.15, attack 0.15/release 0.20 → peaks 284.44 / 285.62 = H/C −20 ms per
   report onsets; cutter ring ends 285.82 < B043 286.666 (bleed killed); exactly 2 rings.
7. Audio: no audio node added/changed; only sfx-shutter-b040 (camera-shutter) in these fragments —
   no new SFX.

Plan steps: T0 done · A1 done (2 active chips; 13 cream Regular from EXEC-B041; 16th question chip
not rendered, unused — disclosed) · J1 done · J2+J3 merged into one ease (plan allows) done · J4 done
· J5 done · J6 done · R1 BLOCKED (no playwright, cold render timeout 170 s). OWED: R1/VERIFY render +
0.5 s ours|cut sheet + waveform sync census (H onset 0.46 vs ASR 0.52), Ravi phone/ear, live.

events_added recount: B042.md EVENTS table 6 rows (pre-existing; report's 3 corrected). EXEC wrote
no line into B042.md — reviewer added "## EXEC — landed on staging" (5 checked rows + 1 PROPOSED).

playbook fix: EXEC jobs must append an exec.landed/queued row (blobs, batch, owed) to <BEAT>.md in
the same job — EXEC-B042 left the beat file silent about a landed picture.
