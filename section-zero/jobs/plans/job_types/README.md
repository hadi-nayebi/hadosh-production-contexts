# Job types — fixed instructions, copied into instances

Hadi 2026-12-15 00:22 EST. One Markdown file per job TYPE holds everything the job needs:
steps, timing, instructions, inputs, done-check, reporting criteria, communication requests
and the final git commit stamp. It stays fixed here, in this shared directory.

A pending job is a COPY of its type file with the instance front matter filled in.
For the PDF group the only thing that changes per instance is the unit's locked
transcript (and the segment it covers); everything else comes from the type.

When a unit's transcript is locked, all of that unit's PDF jobs are created at once,
in dependency order, as pending instances. Front matter is what we sort and filter on.

Layout:
- `pdf/` — the 13 PDF job types (drafted by Noema, reviewed by Ravi)
- `json/` — JSON job types (drafted by Ravi, reviewed by Noema)
- later groups follow the information flow (audio, assets, choreography, review, A/B, delivery, ops)

## Type file front matter (proposal — Noema may refine; agree before first use)
```yaml
type_id: PDF-SEGMENT          # stable id
group: pdf                    # catalog group
version: 1
kind: atomic | composite
children: []                  # composite only: child type_ids
own_minutes: 6                # target own execution, excluding children
depends_on: [UNIT-PDF]        # type-level dependency order
inputs: [locked_transcript]   # what an instance must be given
output: segments.md           # artifact path pattern
lane: context                 # default lane
reviewer: different-worker    # who checks it
```
Body sections, in order: Purpose · Inputs · Steps · Done-check · Report (tier + lines) ·
Communication (who gets told, which channel) · Git stamp (commit message schema).

## Instance front matter (added when the copy is made)
```yaml
instance_id: U06-PDF-SEGMENT-01
type_id: PDF-SEGMENT
type_version: 1
unit: U06
segment: null                 # or S1..S8
transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
status: pending | claimed | done | reviewed
claimed_by: null
claimed_at: null              # stamped from the clock — every job, so durations are measured
done_at: null
depends_on_instances: []
```

## Git stamp schema (proposal)
`<instance_id> <type_id>@v<version> <status> · <one-line change> · own <m> min`

## Review files: the reviewer brings problems, the owner assesses them (Hadi 2026-12-15 18:48)
This replaces the 18:23 risk gate and the 18:33 agreed-severity flow. It works the same both ways: Noema's types
reviewed by Ravi, and Ravi's types reviewed by Noema. Whoever wrote the type is its **owner**.

**1. The reviewer brings problems, nothing else.** A review is `_reviews/<TYPE>-<reviewer>-r<N>.md` and must pass
`review_check.py <review> <type>`. Each problem is one line with its proof:
`problem: (k) <what is wrong> | planted: <command> exit <n>`
The reviewer does not score it or call it major or minor; the checker refuses that. The verdict line is
`verdict: problems` when there is at least one problem, and `verdict: accept` when there are none.
Hunting is fine in any round. The problem id is `r<N>-<k>`.

**2. The owner assesses every problem first,** in `_reviews/<TYPE>-<owner>-resp<N>.md`, one line per problem:
`r<N>-<k>: major L<1-5>xI<1-5>=<score> why: <reason>` or `r<N>-<k>: minor L<1-5>xI<1-5>=<score> why: <reason>`.
Major means a score of 9 or more (`RISK_BAR = 9`), and minor means under 9. If a problem is left unanswered, the file is refused.
- **L** is the likelihood that a real job hits it in normal use, with honest workers and real files. Adversarial text tricks are L1
  unless a real producer emits them.
- **I** is how bad it is: 5 = wrong data reaches live or approved, 4 = wrong verdict or merge, 3 = the job stalls or must be redone,
  2 = a noisy failure that another check catches, 1 = cosmetic.

**3. If the owner says major, it gets fixed. There is no agreement step.** The owner fixes it (a version bump through the renderer,
or the named script with a planted test). The owner can log `r<N>-<k>: fixed <what>`. The reviewer's next round
confirms it with `r<N>-<k>: verified <planted command> exit <n>`.

**4. If the owner says minor, the reviewer checks that call.** This stops an owner from talking down his own work.
- `r<N>-<k>: agree` → the problem is parked in `_later/<TYPE>.md` (DO LATER).
- `r<N>-<k>: major L<a>xI<b>=<s> why: … evidence: …` → an override. The problem is now major and the owner must fix it.
- After an override the owner may argue **once**: `r<N>-<k>: counter evidence: …`. The reviewer then answers
  `agree` (parked) or `hold` (it stays major until fixed).
- Only if the owner refuses to fix after a hold (`r<N>-<k>: refuse evidence: …`) does it go to Hadi, in
  `_plan_jobs/HADI_DISPUTES.md`. His ruling line `<TYPE> r<N>-<k>: hadi major|minor <ref>` settles it.

**5. Where each problem stands:** `python3 dispute_state.py <TYPE>` prints one state per problem:
owner-unassessed · major-open · major-fixed-unverified · major-verified · minor-awaiting-reviewer · parked ·
overridden-major · disputed->Hadi. A type is **accepted** only when every problem is major-verified or parked, and
`review_check.py` refuses an accept before that. `review_check.py <resp.md> <type.md>` (or
`dispute_state.py --check-resp <resp.md>`) checks an owner file.

- Review files that existed when this gate landed are listed in `_reviews/.convergence_baseline` and are grandfathered.
- Selftests: `python3 review_check.py --selftest`, `python3 dispute_state.py --selftest`.
- **When to stop** is Ravi's call as supervisor (Hadi 18:25): keep fixing while the fixes are categorically useful, and send the set
  for approval once they stop being so. The evidence is in `_plan_jobs/FINDING_QUALITY_20261215.md`.
- `HARDENING.md` is the index of plan jobs that cross types. The DO LATER list for each type is `_later/<TYPE>.md`.
