# REV-U4-GEN-C2 — verdict: shortcut (must-fix carries; as-is draft shipping was correct)

Reviewed built picture: chunk 615f / joined 9474f / C1 NE-1 671f / joined 8859f (ffprobe counted),
contact sheet work/rev-u4-gen-c2/contact.png (f681, photo697, glow1059/1064/1073, size1104,
speed1140, end), glow crop, GEN dump unit4-build/dump-gen-c02 (678f), film-checks/gate/compare logs.
Whole-unit rebuild supersedes a C2-only redo; below is what carries into it.

## Passes (viewer-correct, carry as-is)
- NE-4 peaks exact: SIZE f1104, EARLIER/RECENT f1118, 1.12x, drawn at peak.
- Speed glow plateau f1139-1141: 1.5724 vs 0.1274 either side, on "speed"; no added pulse.
- Leaders: 13 word labels min=max all C2, leaders drawn f681-1298 — needed (story-order rule).
- B023 rods: 10 objects, 0 drawn. Focus rings: none in C2. Spindle drawn C2 (Z intro f58).
- C1 NE-1 re-draft: film checks PASS, axes kept, .before-ne1 kept.
- CHUNK-NOTES lists every fail; no false PASS claim. Lengths exact.

## Must-fix (carry into whole-unit rebuild)
1. (a+c) Houseboat glow NaN: only 6 NaN channels in the whole dump, all
   `Map | houseboat | line | glow C6` Body+Bounce, 678/678 frames. Pixel peak f1064: cutter
   line brightens, houseboat line shows no pulse; no black/magenta corruption — viewer loses
   one half of the paired "it comes close" acknowledgment, nothing worse. Owner running:
   U4-HOUSEBOAT-GLOW-NAN.
2. (a+b) Photo B040 f708-791 shows packed v3 image; spec/photo.json: packed v3 never shows.
   CHUNK-NOTES owner "U4-PHOTO-C2" is not a register job (only text mentions) — register gap.
3. (b) DOF off vs Hadi 18:28 "background must be blurry". Owner U4-DOF-APPLY scheduled.
4. (a) G11 at f681 only: houseboat rim vs trireme head -21.5px, vs carrack -20.3px (join frame).
   Owners U4-G11-APPLY / U4-C1-G11-FIX-REDO.
5. (c) Gate G8/G9 is a gate-scope defect, not a film defect: spec sets.json grid leave=f94
   (v3 same, declared reason), axes/tags carry C2. Gate's blanket arrows=>grid contradicts
   per-grid story decision. Fix gate to judge declared grid window; do NOT add a grid to C2.
6. (c) Compare FAIL 52062 with judged_difference 0: intended C2 differences undeclared.
   Camera worst 0.0039px — not a viewer defect; declarations required before lock.

## Archive / Hadi calls
- Cutter step f1298->1299 is outside the C2 chunk (first C3 frame), declared plan->focus;
  dim-in-C3 is Hadi/U4-GEN-C3's call, not a C2 defect.
- Speed-glow strength/timing: Hadi's call in this watch.
- film_checks_c2 leader pass uses max labels (>=9) not min; live min=max=13 so film is fine,
  but the check would pass leaders persisting into a few-label stretch. One-off check script.
