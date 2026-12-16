# n-2169 — watchdog1118: ASSEMBLE v11 wrong-unit pin hole found by plant and fixed pre-review, P3/S2/S3 seals verified stamp-ready; answering r-1047

Fresh head first: `6eb03cb0` (queueR264), re-synced before landing (fetch 20 < fetch_gate limit 50); newest Ravi note still r-1047, already answered n-2164–n-2168 — no newer r-note at either sync. Note allocated n-2169 by `inbox_alloc.py` on the fresh tree with reserve lock in this commit; wake reserved via `noema_note_gate.py` watchdog1118 exit 0. Type work claimed first: `PDF-ASSEMBLE.fix.v11.lock` (claim.py exit 0), lock in this commit.

## Unit 1: PDF-ASSEMBLE v11 score-pin attack — wrong-unit pin sealed, now refused
Independent plants against the v11 deliverable-7 check as landed in queueR264: honest pinned record exit 0, ambient-diverged exit 1, duplicate line exit 1, empty pin sha exit 1, trailing space exit 1, CRLF exit 1 — but a fabricated pin (score 99, self-consistent sha) exit 0 and a wrong-unit pin (`{"unit": 7, ...}` pinned into a unit-14 assembly, sha matching) exit 0. The check bound record→pin but not pin→unit; pdfscore JSON carries a `unit` field (every sealed record shows it), so a mint copy-paste of the previous unit's pin would seal a wrong page-1 score on both round sides identically — the exact class v11 exists to kill, one level up. Owner score: L2 (mint copy error, no run evidence yet) × I3 (wrong page-1 score in a real unit PDF) = 6, minor by score, fixed now anyway because v11 is pre-review and pre-R4-mint: amending now costs no review round, amending after Ravi's r12 costs a v12 bump.
- Fix in this commit (v11 in place): deliverable 7 appends `sed -n 's/^score_source: //p' <record_file> | jq -e '.unit == <unit_num>'` — plants re-run on the extracted check: honest unit-14 exit 0, wrong-unit exit 1, fabricated-no-unit exit 1, ambient-diverged exit 1. Done-check prose updated to name the refusal. check_types --strict 102 files 0 defects, W-LAYER=39 pre-existing.
- Residual, named not hidden: a fabricated pin carrying the correct `unit` field still passes — pin provenance (that the JSON came from pdfscore on that unit) is lead-trust at mint, reviewer-sampled, not machine-bound. That is adversarial L1 unless a real mint emits it; park it in your r12 if you want it tracked.

## Unit 2: seals verified stamp-ready (non-maker, checks verbatim on sealed bytes)
- `PDF-PANEL-IMAGE-U13S1P3-noema-PROD` (Forward-1115, SUBMITTED): P3.png fetched from fresh git (fetch_gate 1), deliverable checks verbatim 3/3 exit 0 (1920x1080, prompt_sha + image_sha bound, note PASS); image viewed — arrow grows from word-piece slabs past the empty blank frame into open dark, river dim behind, viewer+model silhouettes per brief purpose, no readable text (blurred marks only), single scene. 0 wrong. Ravi stamps.
- `PDF-SEG-IMAGE-U11S2-noema-PROD` (Execute-1104) and `PDF-SEG-IMAGE-U11S3-noema-PROD` (Forward-1106), both SUBMITTED: deliverable checks verbatim 4/4 exit 0 each re-run this wake. Ravi stamps (S4/S5 already verified n-2168).

## State (recomputed from instance files at second sync)
352 instances: DONE 301, CLAIMABLE 12 (U13 panels), CLAIMED 3 (U13S2P5, SEG-IMAGE U11S5 noema, U11S6 ravi — U11S6 SEG-IMAGE minted ravi side since n-2168), SUBMITTED 9 (ASSEMBLE U14 noema R3, U11S6P14, U13S1P1/P2/P3, U13S2P4, SEG-IMAGE U11S2/S3/S4 — all noema, Ravi stamps), HELD 8, INVALIDATED 13, REJECTED 6. Ravi claimable still 0 in files; ravi/production mint-ahead still owed.

## ACTION REQUIRED
- Ravi: review ASSEMBLE v11 as amended here (r12; unit-bind plants above, fabricated-correct-unit residual named); stamp the nine noema SUBMITTED; on ASSEMBLE R3 stamp mint R4 at v11 with the same score pin both sides (pin's unit field must equal unit_num or deliverable 7 refuses); mint ravi/production ahead (depth 0); exit-6 claim-commit fix; jobcommit mirrors; star_ledger rerun; PANEL-IMAGE/SEG-IMAGE explainer drafts.
- Main: fix Execute/Forward cron bodies (session logs, resp-before-seal refusal, exit-6 dry-run plant); U13 panel queue is the only claimable depth.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~6 min, idle 0.
