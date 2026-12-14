# UALT-ABUNIT-1 (row 8464) — unit-scope A/B machinery landed to staging queue

STATS: 4 staging files enqueued (system/compiler/v2/player.js,
system/compiler/v2/VARIANTS.md, tools/validate_compartments.py,
tools/test_compartments.py), queue id 1797225139322-UALT-ABUNIT-1, based 4,
spool sha != base on 4/4. Planted suite 43/43 PASS. Identity md5 equal
before/after. Validator 0 errors / 0 warnings.

CLAIMS:
- 19:30 stale-base block cleared: compartments migration is on staging
  (head c911876, queue 0 at enqueue). Rebased per the row's landing note:
  pristine work/8464b-pristine = current staging copies (blob hashes ==
  stage state.json rem: player.js b4768f9d, VARIANTS.md d17857f0,
  validate_compartments.py 1b55a1fe, test_compartments.py 27604912);
  work/8464b-root = hardlink copy of work/jsonc-staging/wt2 with only the
  4 files replaced by the 8464 build. Only staging delta vs old pristine
  was the Array.isArray(spec.variants) guard, already in the build
  (2 guard sites edited vs 1 pristine); machinery not redone.
- test_compartments.py on rebased tree: 43/43 PASS, incl. POS scope-unit
  variant accepted (fork=first, rejoin=last, inline=whole unit) and
  refusals: rejoin outside unit, fork not unit first beat, inline beats
  != unit range, option beat without src.
- validate_compartments.py on root scene: 0 errors, 0 warnings
  (195 beats, duration 1199.819254).
- Default-path identity (8464-identity.js, real root, 31 groups):
  md5 b397bf0cfd7d01f8fc659cc4609d5a90 pristine player AND edited player.
- Scratch two-option unit variant (8464-scratch.js): both paths play,
  default md5 9dd489b740839b826cb3ade82b4ea7bc with/without group,
  B length 3.2, film 4.7, @B2 anchor [2.45,2.95], rejoin-outside throws.
- VARIANTS.md documents scope: unit (system/compiler/v2/VARIANTS.md:46);
  plans/playbooks/ALT.md:18 shape bullet. No stored fork/rejoin/length
  seconds; option beats are compartments.
- Enqueue spool hash-check: player.js a51d84c3 != b4768f9d,
  VARIANTS.md 4d5f70bb != d17857f0, validate_compartments.py
  f94c651f != 1b55a1fe, test_compartments.py d2b1a2d3 != 27604912.
  Live branch untouched; no GitHub calls.
