# REV-U6-PROPS-LIB-2 — right way (Dec 26, 2026)

Verdict: **right way**. No must-fix. U6-PROPS-LIB-2 and this review
closed done in one register update.

Critical list covered on the real product:
- Census exact both ways: spec/assets.json 243 members / 30 groups =
  layout objects; rerun from PROJ under cpulock --job REV-U6-PROPS-LIB-2
  `python3 unit6-build/assets/check_u6_assets.py` PASS kept 243 groups
  30 materials 1 fonts 3 unjudged 0 (`check-rerun.log`); 8 builder
  known-bads FAIL by name (member dropped, undeclared object,
  collection member dropped, dangling font, material duplicated,
  undeclared material, undeclared collection, rest loc drift) — the
  prior review's presence-only blind spots are fixed.
- Independent census (`unseen-plants.log`): 243 objects, 31 collections
  (30 groups + root `U6 | props`), 1 material Glass • object emission,
  fonts Bfont Regular builtin + Caveat Bold / Workshop Serif Bold
  packed, libraries 0. Unseen plants all refused by name: extra font,
  renamed packed font, rest scale drift, parent set, duplicate object.
- No actions: extraction asserts actions_left empty (extract_u6_props.py
  line 240-241), proof actions_left [], stripped_animdata 501,
  constraints/modifiers 0. Source sha256 ba0ea40b…d0652 and output
  8ff514ab…0f03e30 re-hashed = proof, source unchanged.
- Link smoke (builder log): PASS objects 243 editable 243.
- Dryrun rerun 1-702 under cpulock (`dryrun-1-702.log`): PASS all
  layers incl. L2_assets/L4_anim/L4b_hide/L6e_facing, census
  objects=243 materials=1 collections=31. Builder dryrun 1836-2323
  PASS same census (log read, not rerun — task scope).

Archive (1): check/smoke docstring run paths still say unit5-build/;
register/code_done commands are correct unit6-build paths and nothing
consumes the docstring. Dropped in review-archive.jsonl.
Archive check rc=1 on pre-existing rows only (5 invalid, 4 dead targets); row above valid, not listed.
