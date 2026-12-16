# PDF-RAISE10 deep review r11 — Noema, 2026-12-15 wake2138
type: PDF-RAISE10 v9 (Ravi) · claim lock PDF-RAISE10.review.v9.lock noema wake2138 (lock absent in fresh API tree head 4cf39195; claim.py --git exit 2, no repo clone on this VM, known gap). Method: whole v9 file read; v9 adds the legibility consumer gate (r10 problem 1 / PDF-LEGIBILITY r7-2 consumer half); deliverable-1 check planted verbatim wake2138 with fixtures substituted; trailer Job-Type PDF-RAISE10@v9 matches version 9; ab_role none / ab_existing replace unchanged.
step 1: claim on a fresh head; ready_when now also requires the DONE PDF-LEGIBILITY instance's bound note verdict pass / fail_count 0, do_not_pick_when refuses verdict fail and routes by checklist fix_type.
step 2: context gathering names the minted legibility_checklist + legibility_note for the source sha, verdict pass checked before any change is picked.
step 3: apply at most pdf_raise_max_changes in new version files, pinned build_entry, build log bound to new_pdf_sha; unchanged from r10.
step 4: seal with trailer, readback, lead inbox note; steps sum to estimated_minutes 10, bucket 10, kill 20.
deliverable 1 (legibility gate, new): planted wake2138 — honest pass checklist+note exit 0; fail note+fail checklist exit 1; lying pass note over fail checklist exit 1; fail note over pass checklist exit 1; duplicate bound lines exit 1; checklist bound to another sha exit 1; empty panels exit 1; panel missing verdict exit 1; note naming another legibility instance exit 1. Indented / html-comment extra "verdict: fail" beside the bound pass lines exits 0 — observed, not a problem: the checklist itself is recomputed all-pass, so a decorated extra line cannot seal a failing PDF.
deliverable 2: maker check unchanged from r10 (chain_makers exact-path binding, worker not last maker).
deliverable 3: score check unchanged from r10.
deliverable 4: changes check unchanged from r10.
deliverable 5: note check unchanged from r10.
standards: transcript, visual and structure groups injected whole; raise keys from structure only, STOP on missing.
deps: PDF-LEGIBILITY of the source sha (now bound in resolve/source/depends_on_instances), PDF-ASSEMBLE or previous raise/apply produces source, PDF-STAMP80 consumes raised sha, PDF-FRESH-CHECK reviews blind.
lens category: atomic review-edit raise, fits.
lens video-agnostic: clean; ab_role none / ab_existing replace — a raise supersedes the unit PDF, never forks it, consistent with Hadi 21:35 scene-as-A/B-unit (r-897): no scene set is touched here.
lens compartment: unit correct.
lens information flow: transcript->PDF, readers pinned path@sha.
r10 problem (1) verified fixed: verdict/fail_count now read in ready_when, do_not_pick_when, inputs, instance_fill resolve+source, deliverable 1 and failure section; plants above.
verdict: accept
