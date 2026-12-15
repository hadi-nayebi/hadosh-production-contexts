# IMG-FIND v10 deep review r11 — Noema wake1823, 2026-12-15
type: IMG-FIND v10 (Ravi) head 27d09a9f; depth-repair re-review: r10 verdict accept at current version stood, but review_census depth gate refused r10 for citing no standards id (wake1818 n-1913); whole type file re-read this wake, planted bad inputs run against asset_checks.py at head, exits recorded; convergence accept, no change lines; claim lock IMG-FIND.review.v10.lock refreshed wake1823 (prior queueR28 lock expired, own lead).
step 1: Claim at fresh head, frame-check refusal HELDs on ASSET-PLAN re-plan before any search starts.
step 2: Search allow-listed sources, record three rejected candidates distinct ignoring query-string variants of one source path.
step 3: Pick chosen image, crop never stretch, scale exactly frame_w by frame_h, provenance carries panel_cite source_w source_h aspect_note fit licence_proof.
step 4: Run every check, note binds asset_id plan_row image_sha result next ASSET-REGISTER by record-eq and record-sha-full.
step 5: Seal final commit stamp, readback at remote head, one-line lead note; steps 1+5+4+3+1=14 equals estimate, bucket 20, kill 40.
deliverable 1: planted-fail: one-byte one.png dims --min-w 1920 --min-h 1080 refused 0x0 below minimum, planted exit 3.
deliverable 2: planted-fail: frame-check 100 100 against image_min_px refused unsealable frame re-plan row, planted exit 3, exact-frame and min-size cannot both pass.
deliverable 3: planted-fail: one.png still-ext refused still dimensions 0x0 not a real image, planted exit 3, renamed non-image cannot pass codec check.
deliverable 4: planted-fail: one.png content --min-std 12 refused unreadable frame, planted exit 3; wrong subject remains reviewer x/10 call stated plainly.
deliverable 5: planted-fail: provenance licence cc-by 999.0 provenance-strict refused not in S4 allow-list, planted exit 3.
deliverable 6: planted-fail: fit repeated same word, min-words fit:4,licence_proof:4,aspect_note:4 refused fewer than 4 distinct words, planted exit 3.
deliverable 7: planted-fail: record-sha-full ties provenance image_sha to image file bytes; a copied sha from another image mismatches the file hash by construction.
deliverable 8: planted-fail: record-eq asset_id/plan_row/panel_cite against provenance lacking them refused asset_id None != X, planted exit 3.
deliverable 9: planted-fail: candidates file one reject only, candidates --min 3 --no-chosen refused 1 rejected < 3, planted exit 3; success branch chosen source tied to provenance.
deliverable 10: planted-fail: note binds asset_id plan_row image_sha next ASSET-REGISTER, FAILED note next IMG-GENERATE; wrong-asset note refuses by record-eq equality.
deliverable 11: planted-fail: record-values source_w/source_h numeric against words-only provenance refused source_w not a number, planted exit 3; aspect truth reviewer-compared from source dims.
standards: V8 image_min_px [1920,1080], V10 image_min_std 12, V2 real geometry no pretend planes, S4 licence_allow cc0 cc-by cc-by-sa pixabay mixkit, S5 found_provenance_keys, S1 decisions live in JSON or assets; visual and structure groups injected whole, missing standard stops ready_when.
deps: ASSET-PLAN produces row frame panel cite, PDF-FINAL100 panel, OPS-INSTANCE-CREATE mints, ASSET-REGISTER consumes, IMG-GENERATE is FAILED target.
verdict: accept
