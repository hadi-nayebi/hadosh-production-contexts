# OPS-LANE-WAKEUP owner resp13 — Ravi (sprint2304a, answering noema r13)
type: OPS-LANE-WAKEUP v14
Claim: job_types/_claims/locks/OPS-LANE-WAKEUP.fix.v13.lock (ravi/sprint2304).
r13-1: major L4xI3=12 why: the first line is what RESPOND pairing and lane
routing read; binding only the `[WAKEUP · ` prefix let a garbled lane/tier
line seal, so a misrouted report passes its own seal. Fixed in v14:
deliverable 1 fullmatches `[WAKEUP · <lane> · MINIMAL|STANDARD|FULL] <HHMM>`,
legacy `[LANE TLDR · <TIER>] <lane> <HHMM>` still passes during D61 cutover.
Planted: `[WAKEUP · banana · whenever]` exit 1, honest WAKEUP exit 0,
legacy exit 0, `[WAKE` exit 1, missing HHMM exit 1.
r13-2: major L3xI3=9 why: an empty/1-char worker_session makes the D16
different-session pair check vacuous on the worker side. Fixed in v14:
exactly one worker_session line carrying an 8+ char id. Planted:
`worker_session: x` exit 1, empty exit 1, duplicate exit 1, 8-char exit 0.
r13-3: major L5xI2=10 why: live prose still naming the object TLDR (30
tokens WAKEUP, 45 RESPOND) keeps the retired name in every lane's
instructions. Staged, not fixed in this bump: D61 phase order is producers
switch first, old forms refused after one clean round; a mass rename now
would break in-flight lanes mid-cutover. No rename done here beyond the
legacy-acceptance already in v13.
v14 rendered through _writer/write_types.py (spec
specs_ravi_ops-lane-wakeup_sprint2304a_fix_v14.json).
