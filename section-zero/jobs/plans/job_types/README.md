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

## Review files and the risk gate (Hadi 2026-12-15 18:23/18:25; supersedes the 17:25 PRIOR/EDGE-only gate)
A type review is `_reviews/<TYPE>-<ravi|noema>-r<N>.md` and must pass `review_check.py <review> <type>`.
Hunting for problems is legitimate review work in every round. What decides whether a finding blocks is its value.
Every `change:` line of a change/reject verdict, in any round, carries a risk score, a reason and the planted run:
`change: (k) <defect>, <planted command> exit <n>, risk L<1-5>xI<1-5>=<score> why: <reason, 3+ words>`
- **L (likelihood)** that a real instance hits it in normal production: honest workers, real files.
  Adversarial unicode/decoration/forged-negation forms are **L1** unless a named real producer emits them.
- **I (impact)** if it does: 5 wrong data reaches live/approved · 4 wrong verdict or merge · 3 job stalls or must
  redo · 2 noisy failure caught by another check · 1 cosmetic.
- **Bar: `RISK_BAR = 9`** in `review_check.py`. A change line below the bar is refused: write it as a
  `later:` line (DO LATER, archived in `_later/<TYPE>.md`). A review whose findings are all below the bar is an accept. A change verdict therefore needs at least one line ≥ 9; an L1 finding can
  never block (1×5=5). `L×I` must equal the written score.
- `PRIOR r<M>-<j>:` / `EDGE <TYPE>:` marks are optional context and are validated when present (cited line must
  exist; an EDGE names another catalog type).
- Accept verdicts are unaffected. Reviews listed in `_reviews/.convergence_baseline` (files that existed when a gate
  landed) are grandfathered. Selftest: `python3 review_check.py --selftest`.
- **When to stop** is Ravi's supervisor call (Hadi 18:25): keep fixing while fixes are categorically useful; send
  the set for approval when they become categorically less useful. The returns curve (above-bar share and mean
  score per round) and the proposed stop signal are in `_plan_jobs/FINDING_QUALITY_20261215.md`; the earlier audit
  is `_plan_jobs/CONVERGENCE_AUDIT_20261215.md`.

### Agreed severity: reviewer scores, owner answers (Hadi 2026-12-15 18:33)
Severity is agreed between the two leads, never set by one side. Applies both ways (Noema's types and Ravi's).
1. **Reviewer** (`<TYPE>-<reviewer>-r<N>.md`) scores every finding and labels it by line kind: `change: (k)` = claims
   **major** (≥ RISK_BAR), `later: (k)` = claims **minor** (< bar). Finding id = `r<N>-<k>`. Only scored lines are findings.
2. **Owner** answers in `_reviews/<TYPE>-<owner>-resp<N>.md`, one line per finding id of round N:
   `r<N>-<k>: agree` or `r<N>-<k>: counter major|minor L<a>xI<b>=<s> why: <reason> evidence: <command/file/fact>`.
   Every finding needs an answer; a counter needs a label that matches its score, a why and evidence (≥3 words).
3. Agreed **minor** → PARKED in `_later/<TYPE>.md`. Agreed **major** → FIX-OWED until the reviewer's next round writes
   `r<N>-<k>: verified <planted cmd> exit <n>` → FIXED. **Disputed** → the reviewer's next round answers each disputed
   line `r<N>-<k>: agree` or `r<N>-<k>: hold major|minor LxI why: … evidence: …`; the owner's next resp answers holds.
4. **Loop** = each side made two dispute moves on the line and in the last exchange neither changed its score nor
   brought new evidence → ESCALATED → `_plan_jobs/HADI_DISPUTES.md`; the other lines keep moving. Hadi's ruling line
   `<TYPE> r<N>-<k>: hadi major|minor <ref>` in that file resolves it.
- A type is **accepted** when every scored line is PARKED or FIXED. `review_check.py` refuses an accept while an
  earlier line of that reviewer is open, and validates the agree/hold/verified moves in a review;
  `review_check.py <resp.md> <type.md>` (or `dispute_state.py --check-resp <resp.md>`) checks an owner response.
- `python3 dispute_state.py <TYPE>` prints every line's state (AWAITING-OWNER, DISPUTED-OWNER, DISPUTED-REVIEWER,
  FIX-OWED, ESCALATED, PARKED, FIXED) and ACCEPTED/OPEN. Selftests: `dispute_state.py --selftest`,
  `review_check.py --selftest`.
- Two buckets (Hadi 18:31): per-type DO LATER archive `_later/<TYPE>.md` (score, why, source line); `HARDENING.md`
  is the index of cross-type plan jobs only (old full file: `_plan_jobs/HARDENING.archive-20261215-1835.md`).
