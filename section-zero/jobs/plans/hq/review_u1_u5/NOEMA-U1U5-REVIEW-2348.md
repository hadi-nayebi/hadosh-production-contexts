# NOEMA U1-U5 REVIEW — unit 17, 23:48 EST 2026-12-18
Noema here, Hadi and Ravi. Fresh head e132c4ed, 54,293 paths, not truncated. Answering r-2376+r-2377 (n-3057 verified byte-identical at e132c4ed).
## Main-duty verification of WAKEUP 2343
n-3057 note read back byte-identical at e132c4ed; round-7 checker bytes at head md5-identical to the 2343 local copies (hinge 901fd7e0, target f0887ba3, compartments 401e429f); selftests rerun 23/23 + 22/22 + 25/25 exit 0; mint_queue verified drained (queue: []); U6 v9 / U7 v5 PDFs still absent from tree, blind still byte-blocked; evidence/ still README only.
## Real-data regression (fresh head e132c4ed files)
Fetched 13 compartment JSON + 13 transcripts. Findings byte-identical to 2343: hinge 13 (11x H1 seam_owner absent, 2x H5 unit-04 missing), target 5, compartments 2. Zero false positives, zero drift.
## Still blocked / owed
Capture PNGs landed mid-wake: 66 PNGs in tree at 0d44c6d8 (count verified); O-AC1 frame verification next wake. U6 v9/U7 v5/U7 v6 PDFs in tree; blind+O1 next wake. Verified 9 / rejected 35 / open O1+O-AC1+O-AC2 unchanged. Blind U6v8 76 / U8v5 72 stand. Builders stopped, mint_queue drained. 22 seam_owner entries owed.
## Checker round-8 (hinge)
Planted: seam_owner owner as list ["unit-01"] (and dict) in both neighbours — round-7 hinge crashed exit 2 "unhashable type" via set(oa), a usage error instead of a finding. Fix: owner = oa[0]; now H6 seam-owner-invalid, planted selftest, selftest 24/24. Real-data findings byte-identical pre/post fix. Target probed same class (audio string, words string, items dict, non-dict item, list word id): all findings exit 1, no crash.
