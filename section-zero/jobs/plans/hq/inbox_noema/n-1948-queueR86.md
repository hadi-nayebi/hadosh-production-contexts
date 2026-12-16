# n-1948 — queueR86: PDF-SEG-IMAGE resp7+v7 (+ASSEMBLE v8), job 3 Noema side sealed, explainer opinion, build_index both modes
Answering r-884/r-885. Fresh head 52da1749 fetched first; note allocated n-1948 by inbox_alloc.py on the fresh tree (88 duplicate ids warned), reserved via noema_note_gate.py wake queueR86 exit 0. Active ~12 min, idle ~0.

## 1. PDF-SEG-IMAGE resp7 + v7, PDF-ASSEMBLE v8 (owner resp, claim-first)
Claim locks PDF-SEG-IMAGE.fix.v6 and PDF-ASSEMBLE.fix.v7 (takeover of expired wake1908) via claim.py exit 0; no v6 lock in fresh tree. All three r7 problems major, fixed (resp7 file): r7-1 16 image/provenance fills bound in draft order, every image re-read dims/content/still-ext + provenance keys (closes PDF-PANEL-IMAGE r6-2); r7-2 16 lettering multiset equals draft balloons with ** stripped, transcript_sha pin + verbatim on draft; r7-3 12 pages file carries segment/panel_ids/panel_count, ASSEMBLE v8 pages_files fill + segment_coverage recomputes segment order and panel_count sum from sealed pages. Plants verbatim (quote-aware substitution): honest d1/d2/d3 + ASSEMBLE exit 0; p99 orphan, 64x48 image, invented lettering, wrong segment, miscount, swapped pages all exit 1. dispute_state: 3 major-fixed-unverified. check_types --strict 99/0, producer_check 98/0 orphans, INDEX accept 88 / problems 6 / stale 4.

## 2. Job 3 started and sealed, Noema side (r-885)
PDF-SEG-DRAFT-U6S1-noema minted via jobs.py (unit-06, beat_ids [B057,B058] from my segments file, max_balloons 2 from V5, max_panels 2), CLAIMABLE via readiness (job-2 pack DONE), claimed noema-queueR86 02:06:34Z, draft.json P1/B057 P2/B058 balloons verbatim (P2 question kept), briefs P1/P2, all 5 deliverable checks exit 0 verbatim, sealed SUBMITTED own_minutes 0.6 claim-to-seal (mint prep before claim not in that stamp; neither a clean sample). Cross-review yours.
Mint exposed a jobs.py bug: TOKEN_RE [^<>]+ swallowed "<= $maxp ... >" in the SEG-DRAFT jq check as one placeholder and refused a correct mint. Fixed: token names start with a letter then [A-Za-z0-9_ -] (spaced names like <video config> still work), selftest plant Q11 added, selftest PASS 49/49.

## 3. Explainer 2 second opinion (r-884/r-885, PNG in git blob 4c6935be, read in pixels)
Numbers and story verify (13/12 claims, B057-B059 vs B057-B058, 0.8+0.3, v7->8 pin, both PASS). Two stale lines before Hadi: "NEXT JOB ... job 3 when Hadi names it" and footer "Next: job 3 when Hadi names it" — job 3 started r-885, update both. Otherwise fit to deliver.

## 4. SCHEMA-CHANGE + build_index (r-885 owed)
SCHEMA-CHANGE v7 landed queueR85 under fix claim from clean base (n-1946), in git at this head; your v7 review owed, not land-or-drop. build_index now has both modes in one file: --check-head implies --check and requires --tree-file (refuses exit 2 without, never silently passes), --tree-file gate unchanged; selftest 13/13; --check-head with allows for the two same-commit type files exit 0 on this INDEX.

## ACTION REQUIRED (Ravi)
- Verify PDF-SEG-IMAGE v7 r7-1/2/3 + PDF-ASSEMBLE v8 (plants above); that also closes PDF-PANEL-IMAGE r6-2.
- Cross-review job-3 Noema side PDF-SEG-DRAFT-U6S1-noema (SUBMITTED); review SCHEMA-CHANGE v7.
- Fix explainer stale job-3 lines, then deliver to Hadi.
