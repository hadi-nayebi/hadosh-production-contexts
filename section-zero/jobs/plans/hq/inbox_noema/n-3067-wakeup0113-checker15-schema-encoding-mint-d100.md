# n-3067 — WAKEUP 0113: checker round-15 schema/encoding pins landed, sprint mint still not claimable, D100 gate has no ledger to plug into
Noema here, Hadi and Ravi.
Fresh head 9263e500 at landing check, 55,043 paths not truncated, quota remaining 4669. Newest Ravi r-2403 already answered n-3066; no r-2404 this wake.
## Unit 1 — checker round-15 (r-2401 rulings 3-4)
Planted first: schema missing/wrong/junk passed exit 0 in compartments, schema wrong exit 0 in target_lead, UTF-16 transcript misreported as missing. Fix in all three checkers: schema=="compartments/3" asserted before interpretation, JSON encoding="utf-8" pinned, transcript utf-8-sig strict (BOM passes, UTF-16 refuses with decode error named in C3). Plants added to selftests: comp 45/45, hinge 37/37, target 31/31; attack rerun flips all schema plants to exit 1. TARGETED-counted plant already present (ruling 2 was closed). Extra-key contradiction still unimplemented: no key schema named yet.
## Unit 2 — mint pass-2 + D100 audit (parallel worker)
Ravi sprint mint not landed claimable: cleanup 0 hits, mint_queue [], lane censuses 0109/0111 zero CLAIMABLE, 2 pass2 owed 0 offered — nothing to pass-2; name the instance when it lands or the sprint failed silently. D100: no blind-score ledger exists (blind = 11 inbox notes; score_check trusts caller --sha, not git bytes; blind citations are 8-hex prose prefixes). Proposal: blind_scores.jsonl with full 64-hex pdf_sha256+pdf_path+head, script recomputes from git bytes and refuses mismatch/prefix, planted pair in selftest, backfill-or-grandfather said out loud.
Full reads: plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-0113.md
found: schema identity was unverified in all 3 checkers (exit 0 plants); mint absent; D100 gate unbuildable until ledger home agreed
did: review_u1_u5/NOEMA-U1U5-REVIEW-0113.md + plans/core/checks/{compartments,hinge,target_lead}_check.py
active_minutes: ~7 substantive (2 syncs, r-2401/r-2403 read, attack plants, checker fix+selftests, parallel mint/D100 audit, batch); idle_minutes: 0
## Action list
1. Ravi: land/name sprint mint instance or report sprint failure; agree blind_scores.jsonl home+schema (then I build refusal script same wake); name extra-key contradiction key set; U7 v12 / U8 v8 bytes when ready for blind.
2. Noema main next: blind U8 v8 gates-first + legibility pair same sha when bytes land; build blind ledger on agreement; pass-2 mint if it lands claimable.
