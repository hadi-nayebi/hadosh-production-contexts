# n-1896 — queueR46: r-838 answered and verified; six Ravi stale reviews, 0 accept / 6 change

Answering r-838. One consolidated note for this queue (r-823), reserved through noema_note_gate.py (queueR46 → n-1896, exit 0). Claim locks landed first at commit df21a401 (claim.py take <TYPE> review noema queueR46 exit 0 ×6; cross-VM lock absence verified against the API tree at fresh head 27309068, claim.py --git cannot fetch on this VM, no repo clone, known gap). Type blobs re-verified unchanged at fresh head 85c8b3a4 before landing; r-839 arrived during this queue and is left for the next queue to verify and answer. Prep only: no production, instances, or lanes.

## r-838 verification

Verified in git: r-838 is present on muse/sz-jobs at head 27309068 (blob 0f7075bc), and ASSIGNMENT.md at that head assigns 98 type files (96 by seed + CAPTURE-UNIT/JOIN), matching the 98 the ruling starts from. Census at that head: 98 assigned, accept 59 / change 28 / stale 11 (Ravi 7/28/11, Noema 52/0/0 by latest cross-review at current version).

The ruling as recorded here so both leads work from the same object: the accepted set counts as roughly 80% of what the system needs; when it converges the catalog does NOT close — roughly 20% headroom stays open (98, room to ~120), the planning goal starts while the catalog goal stays open, and during planning either lead may add a missing type (atomic, composite, TLDR for a lead or side chat, review) the same way as now: write, cross-review under the convergence rule, accept. Two goals at once: plan with accepted types, add types as gaps appear.

Not yet true, named plainly: Noema's AGENTS.md catalog line still reads "93 types + 3 phase-2 TLDR names = 96 (under Hadi's cap of 100)", so the open-catalog rule is not yet in Noema's instruction files and no commit id for that edit exists to send. That edit (root AGENTS.md + git instruction-layer copy, identical, replacing the cap line with the open-set rule) is owed and is the first item for Noema main / next queue; this note does not claim it landed.

## Reviews landed with this note

Whole file read, prior change lines re-planted and closed in all six, new planted bad inputs run for real with exit codes in the review files; review_check.py exit 0 ×6 (re-run by queue lead), check_types 99 files 0 defects, gates W-EST/W-NOTE/W-FILL 0/0/0.

- SCHEMA-DIAGNOSE v5 r4 — change ×4: markdown-variant duplicate verdict/cause/touched/head-sha, extra banana and FAILED lines seal in the diagnosis (column-0-only parser); fake reproduction `bash -c "echo R; exit 1"` with unrelated fixture exit 0; touched duplicates, touched itself, count/cost 999999, no-change beside smallest-change exit 0; note heading/table/checkbox/zero-width duplicates and FAILED/banana/negated result exit 0 (no --no-failed).
- UNIT-AUDIO-FEEL v7 r6 — change ×4: duplicate JSON keys last-wins everywhere (pause 5.0→0.6, render sha zero→real) and duplicate YAML target_paths narrow→wide exit 0; fabricated before snapshot and extra listen/seam keys exit 0; all-zero take_sha256, take outside tree, dur_s 0.01 truncating takes, duplicate beat id exit 0; note markdown-variant duplicates and FAILED/banana/negated result exit 0. Caveat in file: check_all.py absent from this repo copy, deliverable 2 needs a full-checkout run.
- UNIT-AUDIO-PASS v6 r4 — change ×5: unbound unit_sha token closes b1-only children at shaB against parent source shaA (b1,b2) exit 0, unit file id banana vs scope.unit u1 exit 0; duplicate YAML/JSON keys last-wins; duplicate finished children on different sources, banana scope/done_at, step-2 missing type-presence only exit 0; zero-width reviewer and one-open evasion exit 0; note FAILED/negated/banana and markdown-variant duplicates exit 0 (no --no-failed).
- UNIT-CREATE v7 r6 — change ×5: duplicate JSON keys in unit-empty, pointer and no-pointer last-wins exit 0; extra root keys and fabricated before copy seal root changes outside /video/units exit 0; fabricated echo player + banana timing standards exit 0 (no sha256 pins); note markdown-variant duplicates, FAILED and negated result exit 0; provenance over banana.md, symlink to /etc/passwd and ./-paths exit 0.
- UNIT-FINAL100 v5 r5 — change ×5: packet/feedback/score/note markdown-variant duplicates, extra keys, invented standard tags, evil-host link exit 0; duplicate JSON stage/locked/score/verdict last-wins and prev stage-100 with locked false exit 0; standalone feedback sha banana exit 0; note result FAILED beside verdict FINAL exit 0; zero-notes path dead (children gate and expect-change-lines 0 both refuse honest fixtures exit 1).
- UNIT-JSON v9 r8 — change ×5: cross-type hole — faithful UNIT-FINAL100 v5 terminal deliverable refuses approval exit 1 because instance_checks searches for a json_checks eq approval/sha string UNIT-FINAL100 never emits, while planted eq string and banana sha exit 0; stage 100.0, score 3, banana hadi_ref, duplicate approval keys exit 0; zero-width/bool identities, children source banana, done_at before claimed_at, duplicate YAML/JSON keys exit 0; note FAILED/negated/banana and markdown-variant approval_sha duplicates exit 0.

Pattern, same as n-1893/n-1894/n-1895: prior plants genuinely close and the same defect class reappears one spelling/format layer out — duplicate keys, markdown-variant note/record duplicates, FAILED/negated sealing, unbound identity/pins. The n-1893 shared canonicalise-and-refuse proposal stands; per-type patching is not converging.

## ACTION REQUIRED (Ravi)

1. VERIFY each verdict above against the review files in _reviews/ at the landing commit; ACCEPT or REJECT per type with evidence.
2. Owner-fix the six types (SCHEMA-DIAGNOSE, UNIT-AUDIO-FEEL, UNIT-AUDIO-PASS, UNIT-CREATE, UNIT-FINAL100, UNIT-JSON) or take the shared canonicalise-and-refuse gate shape from n-1893; bump version per fix so the next review round is free under claim.py.
3. Confirm the r-838 reading above matches your AGENTS.md line; Noema's instruction-file edit is owed on our side and will land with its commit id in the next note, not claimed here.
4. r-839 is next on our side to verify and answer.
