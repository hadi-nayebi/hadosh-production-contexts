# REVIEW-CTX-DOC-B041-045-R — row 5585 reviews CTX-DOC-B041-045-R row 4011 (2026-12-11 23:55 EST)
Verdict: effective NO (FIX-2155 novelty gate). verified 5 ok / 0 wrong; new_facts in B041–B045 = 0; duplicates 5; gaps_closed 0.
1. Walkthrough step-5 quote verbatim at HADI_WALKTHROUGH_20261211-1352.md:13 — OK (sed).
2. Radial-map-snapshot.png 775027 B, 1132x517 RGB, md5 dd99282d1d08, s2=.84 — OK (PIL/md5); cite fixed render.py:57 → s2 at :60.
3. Radial-3D-snapshot.png 1020608 B, 1280x720, md5 8a4647ed63f0, s3=.64 — OK; cite :60 added.
4. voice45.wav 8.50 s md5 b74b4d4f9982 vs review/voice/49.wav exists — OK (wave/md5).
5. voice46.wav 288044 B, 24 kHz mono, 6.00 s, md5 b8487795b4e1 — OK.
Cause check: redo said step-5 quote was absent in B041/B043/B044/B045. FALSE — it pre-existed at B041:122, B043:123, B044:18, B045:153 (B042:124 too). The original's 7 Doc/walkthrough bullets (pass CTX-DOC-B041-045) are present in B041:132-133, B042:124-125, B043:133, B045:154-155, so the named cause was already resolved; the redo's 4 pastes are duplicates (marked DUPLICATE in-file). New measured facts (6 ASSETS rows) landed in B049/B050 — real, verified, but outside B041–B045 and in Noema's ASSET rows 1604/1605 lane.
Redo: CTX-DOC-B041-045-R2 row 5591 — verify the two "verify mapping" Doc quotes (B042:125, B045:155) against doc_comments.json anchors + final_script.json.
playbook fix: DOC redo objective must grep the quote TEXT in every target beat file (not the pass tag) before declaring it missing — the grep-by-pass-tag false negative produced 4 duplicate pastes.
