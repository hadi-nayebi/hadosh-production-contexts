# REV-REDO-SYS-REVIEW-METHOD verdict: right way

Critical list covered:
- Real product: live register + live worker_review line + live archive_report.
  Builder verify.py re-run rc 0; PASS lines identical to run.log, only live
  archive counts moved (items 348->353, SKILL GAP seen 6->8) from sibling
  appends since code-done. Base done/shortcut with redo_closure, review done
  covering SYS-REVIEW-METHOD, exactly one redo_of entry, unit ["all"].
- Command form: from OPS form present once, old (cwd ops) form 0, bare
  backtick form 0 (census.log). archive_report --check rc 0 live.
- No code changed in redo job: register-only entry + evidence files only;
  nothing in front of Blender/delivery.
- Unseen-spelling census (census.py/log): linkage fields redo_of/redo-of/
  redesign_of/superseded_by/id naming SYS-REVIEW-METHOD, count_outside 0;
  reviewer plants trailing-space/lowercase/underscore redo ids all fail the
  exactly-one predicate.

Archive (1): known_bad.py plants are literal predicate restatements, not
mutated-input runs of verify.py, so they cannot catch a broken verify
predicate. Dropped: live claim independently re-derived by reviewer census
above; no consumer reads known_bad.py. repeat_key "worker_review critical:
known-bad must run the real check".

Named limit accepted on builder evidence: archive_report --check rc 0 while
printing a SKILL GAP line for a different key, owned elsewhere.
