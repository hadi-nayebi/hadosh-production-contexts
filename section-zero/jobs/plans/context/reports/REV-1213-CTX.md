# REV-1213-CTX report 2026-12-13 12:18 EST
STATS: reviewed=5 effective_yes=0 effective_no=5 redo_minted=0 gaps_closed=1 json_writes=57 plan_ready=no maturity: raw
CLAIMS:
- 9221 TX-B035-BRIDGE ok3/wrong2 eff-no: ledger plans/jobs/ledger/stage-20261213-043707.json landed-staging; plans/context/units/unit-03/TRANSCRIPT_LOCKED.md:25-26; report exists. WRONG ident4 logs only + ear absent. Redo 12701 claimed exists.
- 3277 LAYER-B067-1 ok4/wrong1 eff-no: plans/stage_inbox/_landed/LAYER-B067-1.json fd41cec26881 validator30->30 json_write true. WRONG still/panel absent. Redo 14443 exists.
- 11021 TX-U08-LOCK ok3/wrong2 eff-no: enqueue 1797177561089 56 files; WRONG no _landed receipt + identity owed.
- 11742 LAYER-B059-1-SLOT ok4/wrong1 eff-no: ledger stage-20261213-102918 landed-staging aeb746e84748; WRONG still/ear absent.
- 14443 LAYER-B067-1-R ok4/wrong1 eff-no: report exists, json_writes=0 truthful; WRONG stills/panel/validator absent.
Expired dl12:00 (9221/3277/11021) re-owned dl12:30 proof owner ravi explicit L-562. All stay done-unreviewed L-488.
playbook fix: proof-hold rows re-reviewed hourly with no new artifact; dispatcher should skip rows whose waiting_for dl is in future and surface only expired-dl rows.
