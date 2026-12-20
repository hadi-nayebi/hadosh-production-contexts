# vb_status reconcile — U2/U3/U4 (2026-12-19 23:26 EST)

No picture changes. Counts recomputed by `vb_status.py` from job records + plans verdicts (frame-sha bound).

| unit | before built/landed/passed | after built/landed/passed | total |
|---|---|---|---|
| U2 | 12 / 12 / 10 | 12 / 12 / 12 | 12 |
| U3 | 15 / 14 / 12 | 16 / 16 / 16 | 16 |
| U4 | 10 / 12 / 12 | 12 / 12 / 12 | 12 |

## Root causes and fixes
1. **Reader ignored appended re-review sections** (U2 B020/B021). FIX-U2-AB45's non-maker verdict U2-AB45-R1 was appended as `## Verdict U2-AB45-R1 — PASS (… 23:15 EST …)` inside U2-B020.md / U2-B021.md. `vb_status.py` read only the first `# Verdict` heading and first `reviewed_at`, i.e. the 17:20 R3 verdict whose frame shas the recapture voided. Fix: `verdict_sections()` parses every `#`/`##` `Verdict <id> — PASS|FAIL` section; each has its own time (reviewed_at, else heading date) and its own full-sha frame citations; latest section wins. Planted test `test_vb_status.py` (appended PASS counts; appended later FAIL supersedes; old code fails it).
   Record: the AB45-R1 section cited frames only by 8-hex prefix. Its reviewer's REVIEW.md (seals/evidence/FIX-U2-AB45/REVIEW.md, sha256 5942dde7…) lists full sha256 for all six current gate frames under "Files inspected"; those lines were copied verbatim into each section, labelled as copied. All six match current evidence. No verdict change.
2. **Built count from stale record statuses** (U4 B038/B039 `blocked`, U3 B026 `built_awaiting_g6` after verdict PASS). Fix: records flipped to `review_pass` with a `reconcile` entry; reader now counts any verdict-counted beat as built + gate-pass (a counted PASS requires a G1–G7 gate pass) and lists `beats_record_status_stale` / `beats_without_record`.
3. **Missing record** (U3 B036): built under FIX-V8, verdict U3-B036-R4 PASS on current shas, but no BEAT-B036 job record → built and landed undercounted. Record created; fragment b036-040.json staging commit 7a1a47fc010.
4. **Missing commit** (U3 B032): record had no `commit`; fragment b031-035.json last staging commit 7be2e78fab9 (20:52 EST); 22:20 recapture had no picture change. Commit filled.
5. **No sha-bound verdict** (U3 B034): R4 shas voided by the 19:37 recapture; review-line PASS cited none. Fresh non-maker review U3-B034-R15 PASS on current shas (cde97f7e). U3 B028–B030 got U3-B0xx-R14 PASS from a separate reviewer (d82cbabd) during this run.

Code copy: `plans/context/video_build/tools/vb_status.py` + `test_vb_status.py` (running copy at `~/workspace/section-zero/video_build/`). Job records stay local in goal hidden_files/video_build/jobs/.

Still stale-status but counted correctly by the reader (left for their owners): U2 B010–B019, U3 B022–B025/B028–B031/B033–B035.1, U4 B037/B041 record `status` ≠ review_pass.
