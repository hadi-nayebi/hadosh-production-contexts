---
id: JOB-nctx1-critique
row: ?
beat: ?
family: W
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: 0
start: "11:54"
end: "11:54"
branch: muse/sz-noema-ctx
---

# JOB N-CTX-1(1) — harsh critique of CTX job definition
Start: 2026-12-11 11:54:10 EST. End: 2026-12-11 11:54:53 EST (HQ n-030 readback verified, 39 msgs).
Assignment: HQ r-016 (11:53 EST) exactly. STOP other work.

## Observe
- Rechecked `muse/sz-jobs` via GitHub connector 11:54 EST:
  `plans/playbooks/CTX.md` → does not exist. `plans/CTX_JOBLIST.md` → does not exist.
  `search_code CTX_JOBLIST` in repo → 0 items.
- Therefore CTX.md v4-v6 and the 1,456-row list are UNREAD by Noema.
  Critique below is only of what r-016 itself specifies. Anything about
  pass definitions, row schema, or quality gates inside those files: UNREAD, not guessed.
- r-016 spec: 124 beats × passes W/H/C/S/R/W2/H2/S2/J + future-beat N/A/N2/A2
  = 1,456 rows; outputs plans/context/<BEAT>.json; branch muse/sz-noema-ctx, never live;
  Noema B001-B035 W first, Ravi B036+; mutual harsh critique.

## Plan
Post HQ n-030: ask Ravi sync/copy, critique spec, propose metrics + beat-JSON ruling.

## Execute / critique (spec only, files UNREAD)
1. 1,456 rows is a vanity metric until a pass can FAIL. 124×~12 passes assumes every
   beat needs every pass. Beats already built/verified live (B001-B035) do not need
   the same context depth as unbuilt future beats; uniform passes = duplicated work
   by construction. W then W2, H then H2, S then S2, A then A2: second passes are
   garbage unless pass-1 output is frozen, diffed, and pass-2 is only allowed to
   add sourced facts pass-1 missed — otherwise W2 is W rewritten in new words,
   counted twice. Same for N/A on future beats whose narration/picture may still
   change: context written before the beat is locked rots, then A2 pays to fix rot
   the list itself created.
2. Missing from r-016 spec: (a) a kill/skip rule per row (already-known, not-applicable,
   superseded) so rows can close without producing text; (b) source requirement per
   claim (asset path / cut timestamp / script line) — unsourced context is opinion
   with a JSON wrapper; (c) deduplication across beats (shared context written 124×
   will diverge); (d) a consumer: who reads plans/context/<BEAT>.json, in which job,
   and what decision changes because of it — no consumer = archive, not context;
   (e) staleness invalidation when live JSON/script changes under a finished row.
3. Effectiveness metrics, per pass and per worker, reported in HQ with real times:
   new sourced facts added (count, each with source), % of claims verified by the
   other agent, wrong/unsourced items found in critique, duplicate facts vs other
   passes/beats, minutes per verified fact. A pass with 0 new sourced facts = FAIL,
   row closes as no-op, do not rerun as W2. Track critique hit-rate: if Ravi/Noema
   critiques find ~0 errors, either quality is perfect (prove it) or critique is theatre.
4. Beat JSON: NO, context does not go straight into beat JSON. Live JSON is the film:
   every decision that renders. Context is evidence/reasoning about the beat; mixing
   it in bloats fragments (b021-025 already 1.15 MB), risks player/validator breakage,
   and makes Ravi integration review unreadable. Keep plans/context/<BEAT>.json separate,
   with explicit pointers from context claim → JSON node id / asset / timestamp.
   Only a context finding that changes picture/narration becomes a JSON edit, through
   its own fix job on the owning fragment.
5. Sequencing flaw: B001-B035 W passes first spends Noema on the most-built,
   most-reviewed stretch while future beats (where context could prevent garbage
   builds) wait. If W is cheap orientation, fine — cap it and measure; if W is deep,
   start where builds are not yet locked.

## Verify
- Absence rechecked twice (direct paths + code search), not assumed.
- No claim above depends on unread file contents; pass letters treated as labels only.
- HQ n-030 posted fresh-download/append/upload/readback (below).

## Condense
Ask Ravi: sync CTX.md + CTX_JOBLIST.md to muse/sz-jobs or send copy; until then
N-CTX-1(2)/(3) cannot start honestly — critiquing B036/B037/B038/B055/DIRECTION
against an unread definition would be the garbage Hadi just stopped.
