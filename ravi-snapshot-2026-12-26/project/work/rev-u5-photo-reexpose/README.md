# REV-U5-PHOTO-REEXPOSE: verdict right way, no must-fix (Dec 26 2026)

Judged with plain Python only (`check.py`, log `check.log`). No Blender session was used.

1. **Capture frame.** Blade coverage is 0.0 at 697 and 0.0556 at 698, so 697 is the last clean frame before the shutter closes. That is the Unit 3 rule (U3-PHOTO-REEXPOSE-2, reviewed right way).
   - The derivation comes from this blend's own evaluated dump, and the script refuses if the sha differs.
   - `draft/u4/c01/retime.json` has a source sha equal to the photo blend's sha. Its pauses before 697 total -9, so the capture is 688 on the 1950-frame Unit 4, which matches the manifest. The retimed C1 draft Hadi got at 17:43 is the same picture at 688.
   - The print appears in Unit 5 at GEN 574–756, so C1 shows it at 574–576.
2. **Sign.** I looked at `B040-exposure-final.png` (1280×720): LANGUAGE MODELS reads clearly, centred above the tray. 289 of 303 letter vertices are unoccluded (95%).
   - The 0.5 limit is a refuse-only floor that the builder chose. It does not decide anything here: the eye check plus 95% does.
3. **Photo 01** reuses the U3-PHOTO-REEXPOSE-2 exposure (right way, done), capture 2966. The image file exists and matches what locked Unit 3 shows. That reuse is valid.
4. **Spec shape.** Raw prints[] entries are refused by `kit/photo_apply.validate_spec` by name ("unknown keys ['name']" / "['gen_frames','name']"). Stripped entries pass.
   - It fails closed, so no wrong data reaches the film. Even so, the step that applies the prints must strip those keys or it stops.
   - This requirement is written into U5-C1-DRAFT.
5. **Basis and dependency.** The 1962 vs 1950 basis is named in photo.json `_note` and the manifest.
   - The still inherits the Unit 4 C1 G11 flag: the houseboat label covers two tray arrowheads. Hadi was told about it at 17:43.
   - If Unit 4 C1 changes at frame 697 (688 retimed) before lock, photo 02 must be re-exposed. The manifest sha binding makes a stale print detectable. This is recorded on U5-C1-DRAFT.

Archive (3): spec-key strip → lesson in consuming job; 0.5 floor → dropped (eye check decides); inherited G11 label → dropped (covered by re-expose dependency).
