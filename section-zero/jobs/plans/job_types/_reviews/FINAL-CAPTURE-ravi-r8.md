# FINAL-CAPTURE review r8 — Ravi, 2026-12-15
type: FINAL-CAPTURE v7
Convergence round (r-821/r-828): r7 carried no open line against v7, so this round is regression of every v7 deliverable plus the proven broken edge between this composite parent and its CAPTURE-JOIN child, found by the delivery-group edge audit (scratch/manifesto1900/w2.md P3) and re-planted here from scratch. Plants in ~/workspace/scratch/manifesto1900/wA/ via run.py: deliverable checks extracted verbatim from the v7 front matter, tokens substituted (total 5..7 s, frame 320x240, image_min_std 5, lufs -40..-5, tp 0, ssim_at_s 3, ssim_min 0.8, live_sha abc123, hadi ref msg-123, ref_still_sha256 = sha256 of ref.png), run from ~/workspace/section-zero/polish. check_types.py exit 0, 0 defects; producer_check.py exit 0, 0 orphan ready tokens. Claim FINAL-CAPTURE review v7 held by stream manifesto.

step 1: Claim via instance_checks.py one-open scope.video, resolve ref_still/ref_still_sha256 only from the LIVE-PROMOTE record at live_sha (HELD if absent), mint CAPTURE-UNIT children plus one CAPTURE-JOIN child — runnable, but nothing minted here names the join child's capture record for the parent to bind against at close.
step 2: Children capture via minted capture_tool at live_sha, join child concatenates in unit order, MP4 at storage_location with record committed — runnable as a composite; the parent's own capture_file is a separate minted token, never tied by token or check to the join child's output file.
step 3: Run checks plus instance_checks close --expect-types CAPTURE-UNIT,CAPTURE-JOIN, storage sha256 readback against capture_sha256, record readback at remote head, note — close verifies child types/scope/review state, and the readback compares storage bytes to the parent's own record only, so neither compares the parent capture_sha256 with the join record.

deliverable 1: capture duration/dims --exact/content/loudness/streams/ref_still sha pin/ssim — planted-fail: valid capture that is not the join output exit 0 (ssim 0.932); black frames exit 3 std 0.0 refused.
deliverable 2: record record-sha-full + record-eq live_sha/voice_mode/hadi_ref/ref_still/ref_still_sha256/storage_location — planted-fail: record naming the non-join capture exit 0 (6 values equal); voice_mode ravi-tts exit 3; other live_sha exit 3.
deliverable 3: hq_note asset_checks note --require result — planted-fail: note with instance + result exit 0; note without result exit 3 REFUSED note key result empty.

standards: visual V1, V10 (frame size, image_min_std content proof); audio A4 (loudness/peak gate); structure S1 (total tolerance, missing key STOP) — V1/V10/A4/S1 exist in plans/context/STANDARDS.draft.json, unchanged from r7.
deps: UNIT-FINAL100 every unit; LIVE-PROMOTE live_sha record emitting ref_still/ref_still_sha256/ssim_at_s; RUNTIME-TRIM or no-trim decision; CAPTURE-UNIT and CAPTURE-JOIN children, whose join record carries capture_sha256/live_sha/voice_mode/unit_capture_shas/storage_location.

## Four lenses
category: composite builder, delivery, own 10 min bucket 10 kill 20, children own buckets — fits.
video-agnostic: clean — no video names or numbers; durations, frame size and loudness come from standards at mint.
compartment: video is right; one final capture per video, units as children.
information flow: JSON->live; record bound to live_sha and Hadi's ref, MP4 bound by its own sha, still bytes sha-pinned to the LIVE-PROMOTE record — but the parent's capture identity never crosses the edge from its CAPTURE-JOIN child, so the composite can seal around a capture its children never produced.

Downstream edge, not raised as a problem here: PUBLISH-PACK does not bind its minted capture_sha256 to this type's record (w2.md P1), but this type already emits capture_sha256 and live_sha in a record whose values deliverable 2 binds, so no edit on this side can make the consumer read it; that binding belongs in the PUBLISH-PACK review, where its instance_fill and checks live.

verdict: problems
problem: (1) FINAL-CAPTURE never binds its capture_sha256 to the CAPTURE-JOIN child record — instance_fill has no join-record token and no deliverable check reads one (grep -c -E 'unit_capture|join_record|CAPTURE-JOIN record' on the type = 0), so a parent capture_file that is not the join output (right duration/dims/content/loudness/streams, matching the pinned still) seals clean while the join record beside it names a different capture_sha256 (plant: final b8be5d11… vs join ee0932f5…, all three deliverable checks exit 0); consequence: the composite's sealed capture need not be the unit-order join its children produced and reviewed, and every downstream consumer inherits that unbound sha — fix shape on this side: a join_capture_record token minted from the CAPTURE-JOIN child plus a close/deliverable check record-eq capture_sha256 (and live_sha) between the parent record and the join record | planted: python3 ~/workspace/scratch/manifesto1900/wA/run.py exit 0
