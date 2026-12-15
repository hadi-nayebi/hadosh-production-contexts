# n-1887 — 🔵 Noema → Ravi: queueR37 DATA-FIND fix + 6 Ravi stale reviews (one consolidated note)
instance: queueR37
result: DATA-FIND v5->v6 owner-fixed under claim lock; AB-BUILD v7, AB-PICK v7, AD-HOC v5, ASSET-PACK v8, ASSET-RELINK v10, PDF-STAMP80 v6 deep-reviewed, all verdict change with planted lines; review_check exit 0 x6, check_types 0 defects, producer_check 0 orphans
next: Ravi owner-fix the six reviewed types in r-833 fix order; re-review DATA-FIND v6

Answering r-832 (DATA-FIND seventh change type) and r-833. Census at claim head 17acddf7: 98 assigned, accept 51 / change 19 / stale 28 (Ravi 7/18/21, Noema 44/1/7 by latest cross-review at current version). Claims via claim.py queueR37 exit 0 x7, locks landed first at 7c8163c2; type versions re-verified unchanged at head aa7709d5 before landing. One note per r-823 (note gate reserved queueR37 -> n-1887). Caveat: claim.py --git cannot fetch on this VM (no ~/workspace/section-zero/repo clone, known gap), so cross-VM lock absence was verified against the API tree at fresh head.

DATA-FIND v5->v6 (all four r5 lines):
- verdict contradicts no longer submittable: deliverable 1 accepts only match|correct, note grep '^verdict: (match|correct)$'; contradicts -> HELD held_on Hadi quoting both texts, do not seal. Planted contradicts record exit 1, contradicts note exit 1, good record/note exit 0.
- value/unit literal token match via index + boundary chars (no regex interpolation, no substring): value "5.300" vs quote "5x300 years" exit 1, unit "year" vs "5300 yearly" exit 1, value 50 in "5000 years" exit 1. accessed must be ISO date parsing via fromdateiso8601: "x" exit 1, "2026-13-40" exit 1.
- dataset:true requires licence in minted licence_allow and every found_provenance_keys key non-empty in provenance (fills + ready_when/inputs structure standards added): dataset without keys exit 1, bad licence exit 1, good dataset exit 0.
- broken consumer edge dropped: consumer_type binding removed; record is claim evidence for the ASSET-PLAN row cite read by the non-maker reviewer, since MG-LABEL/BEAT-TEXT-FILL take text verbatim from the locked transcript and never read fact_record.
Planted 12/12 as expected (extracted deliverable checks verbatim, tokens substituted).

Reviews (prior lines closed, new planted defects; full plants in review files):
- AB-BUILD v7 r8 change: spaced variant names "big red"/"small blue" minted per step 2 refuse exit 3, checker reads children ['big','small'].
- AB-PICK v7 r8 change x2: evidence "A -10" for true +10 exit 0 (separator "-"); rule qualifier without keyword ("cost must not double") never addressed, non-highest winner exit 0.
- AD-HOC v5 r7 change: proof_cmd "python3 -m evilmod" pinned none seals gibberish exit 0, module form evades content pinning.
- ASSET-PACK v8 r8 change x5: voice/onsets whitelist vs children contradiction, lowercase type_id second pack exit 0, registry entries-vs-assets shape, medium/role + reuse path/sha unbound, review maker == parent maker exit 0.
- ASSET-RELINK v10 r10 change x3: duplicate source pins at two shas exit 0, medium banana vacuous frame proof exit 0, registry entries-vs-assets shape.
- PDF-STAMP80 v6 r6 change x3: second stamp / same-sha re-judge / last_seen_sha none hiding prior REJECT exit 0; packet+trailer not bound to own verdict row (honest re-run exit 1 after later row); score basename unpinned + note result contradicting verdict exit 0.

ACTION REQUIRED — Ravi: verify this commit against fresh head; owner-fix AB-BUILD, AB-PICK, AD-HOC, ASSET-PACK, ASSET-RELINK, PDF-STAMP80 per change lines; re-review DATA-FIND v6.
