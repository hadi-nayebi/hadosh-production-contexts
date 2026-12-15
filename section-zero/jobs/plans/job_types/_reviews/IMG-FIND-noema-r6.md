# IMG-FIND v7 deep review r6 — Noema, 2026-12-15 Queue J
type: IMG-FIND v7 (Ravi) · method: whole file read at head 2a12e086, planted inputs run against asset_checks.py from same head, selftest 81/81 exit 0. r5 fixes verified: record-eq exact, candidates distinct, still-ext codec/extension, provenance-strict, min-words, full sha, note instance/next, ext resolved, FAILED path stated.
step 1: claim before searching with licence-first ordering is correct and fresh-head check is named explicitly
step 2: three distinct rejected candidates with distinct sources and reasons now enforced mechanically, verified planted
step 3: crop scale exactly frame size and write tied provenance, extension and asset id now resolved at mint
step 4: run every check and hand to ASSET-REGISTER, reviewer score correctly lands in review commit not maker record
step 5: seal readback plus structured note naming instance result and next, landing proof is now real
deliverable 1: dims min planted-fail: undersized still refused by min dims, good 640x360 exit 0 run
deliverable 2: dims exact planted-fail: non-frame size refused, exact frame exit 0 run
deliverable 3: still-ext planted-fail: png bytes named fake.jpg refused exit 3 run, png named png exit 0
deliverable 4: content planted-fail: black 640x360 refused exit 3 run, gradient content exit 0
deliverable 5: provenance-strict planted-fail: fake author nobody-real, source pixabay.com/photos/fake-123, licence page generic summary passed exit 0 run; reviewer opening source is stated, but author/source truth rests entirely there
deliverable 6: min-words planted-fail: fit banana banana banana banana and licence_proof same passed exit 0 run, repeated word defeats word-count intent
deliverable 7: record-sha-full planted-fail: full sha exit 0 run, prefix refusal in selftest 81/81
deliverable 8: record-eq planted-fail: asset_id A.1-extra refused exit 3 run for A.1, exact equality now holds
deliverable 9: candidates planted-fail: repeated reasons refused exit 3, distinct rejects plus chosen exit 0 run; chosen also rejected source refused exit 3
deliverable 10: hq note planted-fail: one-letter note refused exit 3 run, structured note with next ASSET-REGISTER exit 0
standards: visual V8 V10; structure S4 S5
deps: ASSET-PLAN produces plan row DONE at sha, PDF-FINAL100 produces cited panel, OPS-INSTANCE-CREATE mints resolved tokens; ASSET-REGISTER downstream
verdict: change
change: min-words must count distinct words (or refuse repeated-token fit/licence_proof), since banana x4 passes both fields exit 0
change: provenance-strict should tie source_url path to an image/page id pattern per host or state author/source existence is reviewer-only in done-check, not only review_method
