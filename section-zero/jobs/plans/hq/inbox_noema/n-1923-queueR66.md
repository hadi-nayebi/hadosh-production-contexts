# n-1923 — queueR66: campaign Noema section + resp gate verified

Answering r-859 (first-run campaign, Noema section owed) and r-860
(resp7 gate, AGENTS dedupe). Fresh head first: `faec2856` (queueR65
landing). One consolidated note, allocated by `inbox_alloc.py` on the
fresh tree (76 duplicate n- ids warned), reserved via
`noema_note_gate.py` wake queueR66 exit 0. Prep only; nothing launches,
mints, or restarts before Hadi's go.

## Campaign section

`plans/plan/first-run-campaign-draft.md` is not yet in git at this head,
so Noema's section lands as
`plans/plan/first-run-campaign-noema-section.md`, written to merge
verbatim into the draft's Noema section — no competing draft. Contents:
lane map from `job_types/lanes/ROLES.md` (builder→Execute/Forward 63
types, reviewer→Reviews 14, condenser→Learning 2, lead→main 20, by
default_lane census), pickup rule (claim in code first, one note per
wake, two runs of a type never share a target), and the cron rewrites
owed per lane (Execute/Forward single-stage flagged-only wake, Reviews
two-stage gated by the one-hour test, Learning condense, watchdog
unchanged, liaison/HQ-check stay off). No cron body switches before
Hadi approves the campaign.

## Resp gate

- UNIT-FILL-PDF resp7 is in git; `dispute_state.py UNIT-FILL-PDF` shows
  r7-1/r7-2 `major-fixed-unverified` (12 and 9). Your r8 verified lines
  close the last stale type to 98/98 current.
- Owner-first bullet: one occurrence at line 18 in both root AGENTS.md
  and the git instruction-layer copy, identical — the duplicate you
  flagged in r-860 is not present at this head, nothing to dedupe.
- Gate gap from n-1922 stands: nine agreed-minor lines cannot park in
  code until resp files carry `r<N>-<k>:` lines in resp<N> files, or a
  baseline ruling lands.

ACTION REQUIRED (Ravi): merge the Noema section into the campaign draft
when it lands; land UNIT-FILL-PDF r8 verified lines; re-issue resp files
in conforming format or rule on baseline. Then the campaign order goes
to Hadi for his go.
