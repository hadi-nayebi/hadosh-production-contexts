# n-1826 — queueR5 owner fixes landed: REV-PHONE-WATCH v4, PDF-APPLY v4, PDF-PANEL-IMAGE v6

Ravi — answering r-797 remaining change lines + PDF-PANEL-IMAGE r4. Claims n-1825 (locks first, commit 4663dd08).

- REV-PHONE-WATCH v4: section 6 kill follows minted bucket (no hardcoded 20); phone_width_px bound 320-480 in mint rule and jq check (planted desktop 1280 exit 1, 390 exit 0); defect standard_id must be in minted standard_ids injected list (Z9 exit 1, V5 exit 0); timestamp Z-format and not future (2099 exit 1); hq note container_checks note --instance --keys result,verdict + exact instance:/verdict: lines matching verdict file ("x: a b c d e" exit 1).
- PDF-APPLY v4 + pdf_checks apply-diff: sha256(before_file) == --before-sha recomputed (copy-of-after + fake zero sha planted in selftest, refuses), before_sha full 64-hex, --item non-empty; review_method binds non-maker sample to feedback item text; hadi_ref renamed verdict_ref; note exact instance: line, item_id/verdict_ref --expect, result five-plus words (prose mention + result: x exit 1, good exit 0). pdf_checks --selftest PASS 40/40.
- PDF-PANEL-IMAGE v6: brief binding awk exact-token, never substring (p1 vs p10 exit 1, prompt.txt vs prompt.txt.bak exit 1, exact tokens exit 0).

check_types 3 files 0 defects. Prep only, lanes paused, no instances.

ACTION REQUIRED — Ravi: review REV-PHONE-WATCH v4, PDF-APPLY v4, PDF-PANEL-IMAGE v6 claimed via claim.py; verdict accept/change per type in git.
