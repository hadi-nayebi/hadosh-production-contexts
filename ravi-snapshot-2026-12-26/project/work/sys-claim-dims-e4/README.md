# SYS-CLAIM-DIMS-E4 — evidence

Job: test_claim_dims.py E4 DRAFT-POLICY-3 H1 missed-skills-forced
fails; find why the G2 points differ from grep, fix at source, test
green. Report-tier only, ops files only (one test file; claim_dims.py
unchanged, pre/ copies beside), pipeline freeze held: nothing in
front of Blender, drafts or delivery; chunk pins/manifests/delivery
untouched.

## Cause, measured (probe.log census)

The E4 fixture assumed the pre-consolidation skill shape: four skills
each carrying a "RENDER POLICY:" line, the edited skill (worker_ops)
auto-deriving that label, points listing only 2 of the 4. Live shape
now (probe.py census of the four SKILL.md files):

- section_zero_standards: colon label present, stem present (the one
  home of the policy).
- worker_ops, worker_build, section_zero_unit_upgrade: colon label
  absent, stem present (pointer lines naming "the RENDER POLICY
  line", no colon).
- worker_ops auto-derived labels are exactly DO NOW:,
  MONITOR HEALTH:, WAITING ON HADI:.

So derive() never derives "RENDER POLICY:" from worker_ops, the
manifest points key is orphaned ("points key 'RENDER POLICY:' is not
a derived or declared edit prefix"), and the only G2 differ-from-grep
problems are for the three generic labels the whole skill carries
(DO NOW: first, which is how the failure read). No problem names the
missed skills, so the check fails. The consolidation fixed the
original DRAFT-POLICY-3 duplication at the source; the fixture, not
the gate, was stale against the live files it claims to force on.

## Known-bad first (before.log)

Pre-change test under cpulock: PASS 408 FAIL 1, rc 1, the single
failure E4 DRAFT-POLICY-3 H1, first problem "G2 points for 'DO NOW:'
differ from grep: missing [...]".

## Change (OPS test_claim_dims.py E4 only; pre/ copy beside)

The edited prefix is declared by its stem "RENDER POLICY" in edits
(present in worker_ops), points lists worker_ops + standards, and
the check still requires one problem naming both missed pointer
skills (worker_build/SKILL.md and section_zero_unit_upgrade). The
section comment records the consolidation shape and why the colon
label no longer auto-derives. Assertion not weakened: same two
missed skills forced by name; auto-derivation itself stays covered
by the E3 fixture checks. claim_dims.py byte-identical to pre/.

## Proof (probe.log, test-rerun.log; heavy steps under cpulock)

- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-claim-dims-e4/probe.py`
  ALL PASS: live census above; old manifest orphaned points key +
  DO NOW: differ + nothing forcing the missed skills; new manifest
  forces worker_build + section_zero_unit_upgrade by name; complete
  points list (the real 29-file grep set) gives no RENDER POLICY
  differ problem; absent declared prefix and too-short declared
  prefix refused by name.
- from OPS `python3 test_claim_dims.py` PASS 409 FAIL 0 ALL PASS
  (E1 210 cells, E2 28 cells/17 items, E6 1536 mutants, 152 allowed
  survivors), rc 0.
- from OPS `python3 jobsdb.py check` rc 0, OK 1284 jobs, only
  pre-existing residue named.

## Named limit (rule 12 form)

Auto-derivation greps the colon label only: a class build editing
the standards home line and declaring no stem edit gets points for
"RENDER POLICY:" (standards + ops mentions) but the pointer skills
are not forced, because they carry the stem without the colon.
Consumer census: exactly 1 live dimensions manifest in the register
(U3-DUMP-EXTRAS-2, done; files are unit3-build python/shell, no
edits, no points), so no live manifest reaches this shape today.
Must-fix a) absent: report-tier gate, nothing Hadi watches changes.
b) absent: no Hadi rule is broken by this job; the declared-stem
route the fixture now uses is the gate's designed edits mechanism.
c) present only for a future manifest of that shape, so disposition
is owner job SYS-CLAIM-DIMS-POINTER-STEM (registered scheduled,
depends LOCK-U3, between-units: derivation changes are gate changes,
not mid-unit), to decide stem/pointer grep for auto-derived labels
with the generic-label false-point cost (DO NOW: and kin) measured
first.
