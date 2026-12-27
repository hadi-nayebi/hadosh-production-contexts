# U3-COMPARE-HARDEN evidence

Job: REV-U3-GEN-BUILD archive items + archive line 19 re-disposition + REV-U3-GEN-C6
leader-presence plant. Boundary: compare judge + intended-differences declarations +
re-pin/re-record; out of scope scene/draft (delivered files frozen, untouched).

Sequencing: U3-INTENDED-DIFF-FIELDS was re-pinning compare inputs when this job
started (07:55 EST). Compare-script edits landed first; the intended-differences
edit and all pin writes waited until that job reached code-done, then re-pinned
honestly through draft/pin_compare.py (traced runs, never hand hashes).

## What was wrong, measured (known-bad first)

`probes.py` (synthetic dumps, live compare code, SPEC monkeypatched to a copied
spec; `pre/compare_gen_u3.py` is the before copy). Before: 13 of 22 cases PASSed
silently or judged nothing (`probes-before.log`):

- replaced_by empty list: v6 key silently dropped, PASS.
- camera lens 35 -> 50 channel-only: PASS (_chan stub returned None, 35 mm
  hardcoded both sides in _project).
- shared bevel channel change / NaN, one-sided GEN channel, look (material node)
  value change: all PASS (ch.f32 never read).
- presence drop covered by any entry naming the object: PASS (leader plant).
- GEN-only drawn object (the linked sign shape): PASS, never judged — the
  ref-drawn gate skipped keys drawn only in GEN, so sign-place judged 0 frames.
- judge declaration unknown kind / no objects, objects as string
  (substring match), empty-objects entry: PASS / silent.
- a correctly time-shifted object FAILed matrix: no judged branch existed.

## Changes

`unit3-build/compare_gen_u3.py`:
1. Declaration shape validation refused by name (replaced-by-empty,
   declaration-shape): replaced_by values non-empty lists of names, built_names
   values names, entry id unique, objects a list of names, span lo-hi,
   presence flags bool and non-contradicting, judge kind/params validated.
   Invalid pieces are excluded from judging so their objects fall back to plain
   judging (fail-closed). Malformed/missing dump or declaration input writes a
   FAIL proof (input-malformed), never a traceback.
2. Presence: a difference is covered only by an entry declaring
   presence_difference (the linked sign) — any other entry covering presence
   was a silent exemption. Entries with objects=[] are named in the proof's
   declared_unjudged.entries (emphasis-on-word, exit-shrink-14f,
   text-face-constraint: declared, not yet built; filling them belongs to the
   job that builds each change, per the proposal warning — filling now would
   exempt presence for objects that currently match v6).
3. Judge branch: judge {kind: time-shift, shift_frames: N} judges the entry's
   objects' presence/matrix/colour on frame f against v6 f-N. Unknown kinds
   refuse by name; face-camera / scale-warp kinds are added by the job that
   builds that change, with its parameters, in the edit that fills the entry.
4. Camera: lens/sensor_width/shift_x/shift_y read from each dump's camera
   channels, judged equal every frame (camera-lens), projection uses each
   side's own lens/sensor/shift.
5. Channels: shared non-look ch.f32 channels judged by exact name every frame
   (bevel trim, body_hash exact, shape keys, geo summary, light, camera clip);
   one-sided non-look channel of a drawn undeclared owner FAILs
   (channel-unjudged); look params judged through spec/look.json owner/path/
   index mapping to both dumps' names (GEN all-NaN = material absent from the
   chunk, counted; partial NaN FAILs). Unmapped look channels and GEN sz_fade
   counted in declared_unjudged.
6. GEN-only drawn keys enter judging (sign); a declared presence difference
   still judges sign-place on the GEN side.

`unit3-build/spec/intended-differences.json`: leader-rig-ends gains
presence_judged: true (like bead-on-arrow); workshop-sign-linked gains
presence_difference: true with sign-place proof text. No objects/spans changed;
the three empty entries stay empty until their changes are built.

Re-pin: unit + c01-c06 through pin_compare.py --by U3-COMPARE-HARDEN --write
(`repin.log`: 7 honest PASS, 6 traced inputs — look.json now a pinned input).
Re-record: film_gate record u3 c01..c06 every-frame-compare (`rerecord.log`).

## Proof

- Probes after (`probes-after.log`): every silent PASS above now FAILs by name;
  honest, presence-difference-decl, judge-time-shift-ok, look-honest,
  sign-declared-place-ok PASS; empty-objects entry PASSes with the entry named
  in declared_unjudged.
- Live: all six chunk compares PASS inside the traced pin runs and the
  film_gate re-records (frames c01 1-842 ... c06 3432-4084).
- Census behind channel/look judging (commands in this job's transcript;
  derived entries in the register code_done record): shared non-look channels
  identical on all six chunks before the edit; look params 847 mapped, finite
  values identical, GEN all-NaN 193/193/181/0/0/0 per chunk, partial NaN 0;
  one-sided drawn undeclared channel owners 0 on all chunks; presence
  differences covered live only by workshop-sign-linked.

## Named limits (rule 12)

- sz_fade GEN channels (28 on c01) are counted in declared_unjudged, not
  judged here: consumer grep — GEN fade opacity is judged by the fades checks
  (kit/test_drawn_opacity.py, check_fades) and v6's fade alpha is a look param
  judged above; no must-fix (a) viewer-wrong beyond those checks, (b) no Hadi
  rule, (c) no downstream consumer reads compare's sz_fade verdict.
  Disposition: dropped with reason.
- Unmapped look channels (c01: GEN 28 = the sz_fade set, ref 274) counted in
  declared_unjudged: ref extras are v6 material/node-group/world animated
  props with no look.json param (not in the GEN spec's look contract); the
  mapped 847 params are the spec's declared look surface. A GEN look channel
  outside look.json would raise look_unmapped_gen above the sz_fade count in
  every proof. Disposition: dropped with reason, visible per proof.
- Judge kinds face-camera / scale-warp unimplemented, refused by name:
  parameters do not exist until text-face-constraint / exit-shrink-14f are
  built; implementing guessed semantics now would judge the wrong transform.
  Owner: the job that builds each change (entry fill + kind in one edit).
- Channel tolerance 1e-4 (body_hash/geo-n exact): float32 channel storage;
  live shared channels are bit-identical, so the tolerance hides nothing live.
