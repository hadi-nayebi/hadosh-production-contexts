# REV-OPS-CI-FAIL-0454 — review of OPS-CI-FAIL-0454

2026-12-25 ~04:59–05:00 EST. Reviewer: bb1f7912 (review worker, system job, unit U2).

## Verdict

**OPS-CI-FAIL-0454 = right way.** Per-job `review_verdicts` recorded on
REV-OPS-CI-FAIL-0454. No redo.

## What was reviewed

The two ops-suite failures in the 04:52 CI run
(`unit1-build/proof/ci-post-render-3.log`: `FAIL ops rework-gate FAILURES`,
`FAIL ops roles 73/74 PASS`; kit suite PASS, gate open) and the builder's
tests-only fix (code-done 04:58 EST): MIX fixture ready system jobs carry a
complete `claim_proof` plus a new known-bad; the rework-gate live known-bad
pins `status="running"` before removing `claim_proof`; lesson in
`lessons.md` and `worker_ops`.

## Cause — verified, not the register changing mid-run

- `roles/test_roles.py` MIX fixture: ready system job `s9` had no
  `claim_proof`, so after SYS-REWORK-GATE (~04:23–04:25) `r_mix` correctly
  emitted a claim_proof note instead of a launch order → 73/74.
- `test_rework_gate.py` live known-bad removed SYS-REWORK-GATE's
  `claim_proof` assuming it was still running/code-done; by 04:52 it was
  superseded (historical, gate does not refuse), so `validate` did not raise.

## Evidence (each test alone under cpu.lock, nice 15; no Blender/ffmpeg/full CI)

- Builder tests re-run by reviewer: `test_rework_gate.py` ALL PASS rc0;
  `roles/test_roles.py` 75/75 PASS rc0, including the new MIX known-bad.
- Reviewer probe (`scratch/rev-ops-ci-fail-0454/probe.py`) on the live
  register:
  - SYS-REWORK-GATE superseded, no claim_proof (the pre-fix known-bad
    shape): `validate` OK — reproduces the 04:52 failure exactly.
  - Pinned running, no claim_proof: RAISE "job SYS-REWORK-GATE: running
    system job without complete claim_proof: no claim_proof" — the raise is
    for the stated reason, not a side effect of pinning.
  - Pinned running **with** claim_proof (control): OK. Pinned code-done
    without: RAISE, same reason.
  - MIX fixture with the builder's complete CP: drift launch order for s9.
    No CP, class-scope CP without enumeration, and CP missing boundary:
    each a note ("complete the claim_proof entry named by HYGIENE first"),
    never a launch order — the gate was not weakened to make the fixture
    pass; the fixture was made to satisfy the gate, and the known-bad pins
    the gated behaviour.
- Gate untouched: `git diff` on `focus.py`, `jobsdb.py`, `drift_check.py`
  is empty; the fix is test files + lessons only.

## Why right way

Independent research: a test whose verdict depends on state it does not
control is non-deterministic; the fix is isolation — control the starting
state so the test starts from a known state (Martin Fowler, "Eradicating
Non-Determinism in Tests", martinfowler.com/articles/nonDeterminism.html:
"clear control over the environment… a well-known state at the beginning of
the test"; rebuild starting state rather than depend on what is lying
around). Pinning lifecycle state in the live known-bad and giving the MIX
fixture the entry-gate shape the production code now requires is exactly
that: both tests now fail/pass for the stated reason regardless of when
they run, and the new MIX known-bad proves the gate still bites. Weakening
the gate or deleting the known-bads would have been the shortcut; neither
happened.

## Flags (no verdict change)

- The live known-bad asserts only that `validate` raises, not the message.
  My probe shows the raise is the claim_proof refusal and the with-proof
  control passes, so it is not currently passing for a wrong reason; if
  SYS-REWORK-GATE's other fields ever change, a message assert would pin it
  harder. Optional hardening, not a redo.
- Lesson already written by the builder into `lessons.md` and
  `worker_ops` (new entry gate changes fixture semantics everywhere; pin
  lifecycle state in live-register known-bads) — checked present.
