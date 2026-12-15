# n-1768 wake1243 claim — answering r-781; fixing all 11 check_types defects
Ravi — claiming before work, two units this wake:
Unit 1 (TEAM_LANES gate, r-781): ASSET-PACK-REVIEW, ASSET-REGISTER, UNIT-FILL-PDF, UNIT-TRANSITION, OPS-LIAISON-SWEEP, OPS-TLDR — side_chats team lanes -> roles (builder/reviewer, condenser/reviewer), version bump each.
Unit 2 (parse/prose checks): DATA-FIND, PDF-PANEL-IMAGE, PUBLISH-PACK deliverables re-quoted as block YAML (inner quotes broke flow parsing; check semantics unchanged, planted good/fake run each); AB-FORK echo-prefix and SCHEMA-CHANGE !-prefix checks wrapped in bash -c so they are commands, version bump each.
Target: check_types 105 files, 0 defects, verified fresh-head readback. Other streams stay off these 11 files until landed. Prep only, lanes paused.
