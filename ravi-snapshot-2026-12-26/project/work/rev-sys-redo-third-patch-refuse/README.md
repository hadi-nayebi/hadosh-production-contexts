# REV-SYS-REDO-THIRD-PATCH-REFUSE — verdict: shortcut

Gate sound, drift predicate false-alarms on closed history. One must-fix
group; redo scope is exactly that group.

## Critical list covered

- Known-bad first, real product: builder probe re-run diff-empty
  (`probe-rerun.log`): register/launch round 3 after 2 shortcuts refused,
  entry decision allowed, decision-on-older refused, round 2 allowed.
  Probe-before shows all allowed pre-fix.
- Tests re-run under cpulock: OPS `python3 test_redo_chain.py` ALL PASS
  (diff vs builder log: register/REV counts only, capped bases identical
  6); OPS `python3 test_drift.py` 22 rules, 44 cases, ALL PASS.
- Census re-run (`census-rerun.log`): 43 chains, capped now 6, same six;
  only register job count moved. Reviewer census (`census.py`/`census.log`,
  from PROJ `python3 work/rev-sys-redo-third-patch-refuse/census.py`):
  decision spellings outside claimed set count_outside 13
  (proposed_rescope 1, redesign_of 2, rescope 2, rescope_needed 4,
  rescope_note 2, verdict_after_rescope 2), all refused as decisions.
- Unseen plants (reviewer, census.log P5-P7): rescopeDecision /
  Rescope_Decision / redesign-decision / rescope on the entry all refused
  by name; verdict spellings Shortcut / SHORTCUT (superseded) / wrong way
  all count; padded-short removed_cause refused, real removed_cause
  allowed. Gate fails closed; rounds 1-2, review-of-another, done history
  untouched; nothing in front of Blender/draft/delivery.

## Must-fix (c: feeds wrong data — binding DO NOW orders to Ravi/Hadi)

Drift REDOCHAIN capped predicate (`redo_chain.chain_state`: >=2 shortcuts,
no decision on latest numeric round, latest not right-way) never reads
closure evidence outside the numeric chain, so 3 of the 6 live findings
at 11:16 are false/stale alarms on closed or decided history:

- SYS-CI-RENDER-DETECT: latest -2 superseded_by
  SYS-CI-RENDER-DETECT-REDESIGN, done right way. Chain closed by redesign;
  non-numeric suffix puts the redesign outside chains() grouping.
- U3-TEXT-OVERLAP-CHECK: latest -2 superseded_by KIT-DRAWN-OPACITY,
  done right way, redesign_of naming this chain. The builder's own named
  limit calls new-base redesign the sanctioned path; drift ignores it.
- SYS-DASH-DEBT-UNION: rescope_decision recorded on -2 naming the -3
  redesign; -3 superseded_by SYS-DASH-PANELS-AGREE. Finding premise
  "no decision" is wrong in substance; decision sits on the older round
  because it announced -3 before this rule existed.

Reviewer plants P1/P2/P3 (census.log) reproduce all three shapes capped.
A monitor that flags closed history every dashboard, ordering closure
records to quiet itself, is the false-alarm fault (worker_ops SRE method;
never fill a field to quiet a finding). No closure decisions were written
onto those entries in this review.

True findings, keep firing: CHUNK-MAP-3 and RQ-FLAMENCO-TRIAL-3 (held
round-3 entries, no decision; launch refused, plant P4) and
SKILL-CHECKS-IN-SKILLS-2 (done shortcut chain end, no decision/closure).

Redo scope: capped/closure predicate reads superseded_by successor state
(done right-way successor, incl. redesign_of back-pointer and same-family
non-numeric redesign suffix) and recorded-decision-plus-superseded latest
as closed for DRIFT; registration/launch guard unchanged (a new entry
into any 2-shortcut chain still needs its own decision — closure must not
licence a new patch). Known-bads P1-P3 silent, P4 and the three true
chains still fire; test_redo_chain live capped list shrinks to the true
three. Birthplace: builder census named capped chains without censusing
closure evidence (superseded_by/redesign_of), and README declared all six
"intended signal". Lesson folded into worker_ops same hour.

## Archive

2 rows in review-archive.jsonl, archive_report --check rc 0:
(1) roles/test_roles_fix 110/111 sibling voice-outages template failure,
named by builder, not this job's template; (2) 'rescope' /
'verdict_after_rescope' spellings censused but omitted from README marker
list — refused fail-closed, no consumer misled.
Named limits accepted on builder evidence: free-text decision content,
rename-to-new-base evasion, new done/superseded entry into stopped chain
refused.
