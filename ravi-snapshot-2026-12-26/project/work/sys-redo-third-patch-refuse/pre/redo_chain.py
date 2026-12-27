"""Redo-chain cap (SYS-REDO-CHAIN-CAP, process review Dec 25 2026 05:39).

Evidence: WIP-STAGES-LIVE reached round 6 (5 shortcut verdicts) and
U2-DUMP-ACCEPT round 5 in one window; rework 31, video jobs/hour fell
10.5 -> 7.64. The entry gate (SYS-REWORK-GATE) did not stop chains once
running. Rule: the third shortcut verdict on one job-id base stops the
chain; the claim enumeration is re-scoped and Ravi decides before any
further redo launches. One predicate, two enforcement points (the
REV-SYS-REWORK-GATE lesson): drift_check.r_redo_chain flags a capped
chain, jobsdb.update refuses registering any new job into one (any
round spelling the grouping recognises, -1 and the bare base included)
and refuses launching a pre-registered redo from any status other
than running/code-done into running/code-done, until a re-scope
decision note exists (SYS-REDO-CHAIN-CAP-2/-3,
REV-SYS-REDO-CHAIN-CAP/-2). Existing chains are
history, never violations: validate() alone never refuses a register
for a chain that already exists, an already-running job is untouched,
and a chain closed by a right-way verdict on its highest round does
not flag.

Definitions (the finite boundary; test_redo_chain.py enumerates it):
- Chain: jobs grouped by id base, exempting only a review OF another
  job (below). Round = numeric suffix (-2, -3, ...; no suffix =
  round 1). A suffix with a leading zero or over 99 is part of the
  name, not a round (OPS-RULES-0155, U1-ARC-123 are single jobs, not
  rounds 155/123).
- Exempt review-of-another (is_review_of_other, the one predicate at
  registration, launch and drift; SYS-REDO-CHAIN-REVIEW-TYPE, process
  review Dec 25 2026 11:39; tightened -2, REV-SYS-REDO-CHAIN-REVIEW-
  TYPE): a job whose method_verdict is a copy/summary of ANOTHER
  job's verdict, never its own work, tied to the verdict-copy
  mechanism it claims (jobsdb._copy_review_verdicts). That is
  (a) a REV-<base> id (the review of <base> by naming convention,
  whatever its type field says), or (b) type exactly "review" --
  the exact string jobsdb copies verdicts for; ["review"], "Review",
  "review+review" and composites like "build+review" copy nothing
  and exempt nothing. Path (b), and a REV- job that carries a
  `reviews` field at all, must name its targets well-formed and
  real: a comma string read as jobsdb._reviewed_ids reads it
  (split, stripped), or a list/tuple whose EVERY entry is a string
  exactly as written (no whitespace padding, no malformed entry
  dropped -- ["OTHER", 42] and [" OTHER "] copy nothing onto OTHER
  and exempt nothing), at least one target, every named target
  EXISTS in the register (the job list is threaded into the
  predicate at registration, launch and drift; reviews=["NOPE"]
  added in a launch edit exempted a capped chain's round 4 before
  -2) and every target is a different base from its own. Type alone
  never exempts: a review-typed check job redoing itself with no
  `reviews` field (INV-U2-RECHECK, 4 shortcut rounds into round 5,
  Dec 25 2026) is capped by its own shortcut history like any
  build. A `reviews` field naming its OWN base (itself or a sibling
  round) never exempts, REV- prefix included: that verdict is about
  its own chain. Counting an exempt review would double-count the
  reviewed chain (REV-X carries X's copied verdict). The REV-
  prefix alone (no `reviews` field) remains a naming convention:
  live REV- bases often name no job, so existence is not required
  there (stated boundary, REV-SYS-REDO-CHAIN-REVIEW-TYPE flag).
- Shortcut verdict: method_verdict bucketing exactly as jobsdb._bucket
  (mixed first, then right, then shortcut/wrong). A "mixed: ..." summary
  is not a shortcut verdict on that job; per-job verdicts are the record.
- Capped: >= CAP (3) shortcut verdicts in the chain, no re-scope note,
  and the highest round is not right-way (a right-way highest round
  closes the chain; registering a new round after that reopens it and
  the cap applies again).
- Re-scope note: `rescope_decision` on any job in the chain (including
  the new redo itself, recorded in the same register edit): a string of
  >= 12 characters, or a dict whose `decision` or `text` is one (either
  field valid is enough). It records the re-scoped claim enumeration
  and Ravi's decision.
Out of scope: judging whether a redo is substantively needed (Ravi
decides on the order), chains with no verdicts recorded, held
future-unit redo jobs registered in bulk, and renaming a chain to a new
base to evade the cap (a new base is a new chain by definition here).
"""
import re

CAP = 3
_SUFFIX = re.compile(r"^(.+)-([0-9]+)$")


def split_id(job_id):
    """(base, round): 'X-3' -> ('X', 3); 'X' -> ('X', 1); a leading-zero
    or >99 suffix is part of the name: 'OPS-RULES-0155' -> itself, 1."""
    m = _SUFFIX.match(str(job_id or ""))
    if m and not m.group(2).startswith("0") and int(m.group(2)) <= 99:
        return m.group(1), int(m.group(2))
    return str(job_id or ""), 1


def verdict_bucket(v):
    """Same bucketing as jobsdb._bucket: mixed before shortcut/right."""
    v = str(v or "").strip().lower()
    if not v:
        return ""
    if v.startswith("mixed"):
        return "mixed"
    if v.startswith("right"):
        return "right"
    if "shortcut" in v or "wrong" in v:
        return "shortcut"
    return v


def _note_ok(v):
    if isinstance(v, dict):
        return any(isinstance(v.get(k), str) and len(v[k].strip()) >= 12
                   for k in ("decision", "text"))
    return isinstance(v, str) and len(v.strip()) >= 12


def _review_targets(j):
    """Reviewed job ids exactly as jobsdb._copy_review_verdicts would
    read them, or None when the field is malformed for exemption.
    A comma string is split and stripped (jobsdb._reviewed_ids), so
    " OTHER " copies onto OTHER. A list/tuple is read unstripped by
    jobsdb and non-string entries are dropped there, so exemption
    requires EVERY entry a string exactly as written, non-empty and
    unpadded: [" OTHER "] copies onto no job and ["OTHER", 42]
    silently drops an entry; neither exempts. Any other shape
    (int, dict, bool) is malformed: no exemption, never a crash.
    Absent/None returns [] (names nothing)."""
    r = j.get("reviews") if isinstance(j, dict) else None
    if r is None:
        return []
    if isinstance(r, str):
        return [x.strip() for x in r.split(",") if x.strip()]
    if isinstance(r, (list, tuple)):
        if all(isinstance(x, str) and x and x == x.strip() for x in r):
            return list(r)
        return None
    return None


def is_review_of_other(j, jobs=None):
    """Exempt from the cap: a review OF another job, whose verdict is
    that job's copy/summary. REV-<base> id (naming convention), or
    type exactly "review" -- the only spelling jobsdb copies
    verdicts for -- with `reviews` naming only well-formed targets
    that EXIST in `jobs` (threaded in at registration, launch and
    drift) on a different base. A REV- job carrying a `reviews`
    field is held to the same well-formed/existent/different-base
    rule; only a REV- job with no `reviews` field exempts on the
    prefix alone. A `reviews` field naming its own base, a
    nonexistent target, or a malformed entry never exempts; type
    "review" alone (a check job redoing itself, INV-U2-RECHECK
    shape) never exempts; ["review"] / "Review" / "review+review" /
    "build+review" copy nothing and exempt nothing. Without the
    register (`jobs=None`) existence is unprovable, so the
    `reviews` path never exempts. One predicate at registration,
    launch and drift, so no enforcement point disagrees with
    another, and exemption implies jobsdb would copy the verdict
    onto every named target."""
    if not isinstance(j, dict) or not j.get("id"):
        return False
    base, _ = split_id(j["id"])
    targets = _review_targets(j)
    if targets is None:
        return False
    if targets:
        ids = {x.get("id") for x in jobs or [] if isinstance(x, dict)}
        if not all(t in ids and split_id(t)[0] != base for t in targets):
            return False
        return str(j["id"]).startswith("REV-") or j.get("type") == "review"
    # No targets named: only the REV- naming convention exempts, and
    # only when no `reviews` field was carried at all (an empty or
    # blank field names nothing a verdict could copy onto).
    return str(j["id"]).startswith("REV-") and j.get("reviews") is None


# Back-compat name: is_review now means the exempt review-of-another,
# NOT merely type "review" (that was the INV-U2-RECHECK hole).
is_review = is_review_of_other


def chains(jobs):
    """{base: [job, ...] sorted by round} over non-exempt jobs: every
    job except a review of another job, review-typed self-redos
    included."""
    out = {}
    for j in jobs or []:
        if not isinstance(j, dict) or not j.get("id") or is_review_of_other(j, jobs):
            continue
        base, _ = split_id(j["id"])
        out.setdefault(base, []).append(j)
    for items in out.values():
        items.sort(key=lambda j: split_id(j["id"])[1])
    return out


def chain_state(items):
    """One chain's cap state: shortcut count/ids, note, closure, capped."""
    shortcuts = [j["id"] for j in items
                 if verdict_bucket(j.get("method_verdict")) == "shortcut"]
    note = any(_note_ok(j.get("rescope_decision")) for j in items)
    latest = items[-1] if items else None
    closed = bool(latest) and verdict_bucket(latest.get("method_verdict")) == "right"
    return {"shortcuts": shortcuts, "n_shortcut": len(shortcuts), "note": note,
            "latest": latest, "closed": closed,
            "capped": len(shortcuts) >= CAP and not note and not closed}


def capped_chains(jobs):
    """{base: chain_state} for every capped chain in a job list."""
    return {base: st for base, items in chains(jobs).items()
            if (st := chain_state(items))["capped"]}


def new_redo_problems(before_jobs, after_jobs):
    """Registration guard for jobsdb.update: a NEW non-exempt job (id
    absent before) joining a chain already carrying >= CAP shortcut
    verdicts is refused until a rescope_decision note exists on the
    chain in the after state. Refusal follows the chains() grouping at
    ANY round (REV-SYS-REDO-CHAIN-CAP defect 1): X-1 and the bare base
    X join chain X exactly as X-4 does, so neither spelling enters a
    capped chain. Shortcut verdicts are counted in the after state
    excluding the new job itself, so a verdict and its redo registered
    in one edit cannot slip past; a chain closed right-way still
    refuses a new round without a note (registering reopens it).
    A review of another job (is_review_of_other) is never refused:
    reviewing a redo that already exists is not launching one, and a
    redo+review registered in one edit is refused on the redo alone.
    A review-typed self-redo (no other-base `reviews`) IS refused
    like any build. Updates to existing jobs
    are never refused here (history; launch_problems guards the
    transition into running/code-done from any other status)."""
    before_ids = {j.get("id") for j in before_jobs or [] if isinstance(j, dict)}
    after = [j for j in after_jobs or [] if isinstance(j, dict) and j.get("id")]
    grouped = chains(after)
    problems = []
    for j in after:
        if j["id"] in before_ids or is_review_of_other(j, after):
            continue
        base, _rnd = split_id(j["id"])
        items = [x for x in grouped.get(base, []) if x["id"] != j["id"]]
        if not items:
            continue
        # note may sit on any chain job, the new redo itself included
        note = _note_ok(j.get("rescope_decision")) or \
            any(_note_ok(x.get("rescope_decision")) for x in items)
        shortcut_ids = [x["id"] for x in items
                        if verdict_bucket(x.get("method_verdict")) == "shortcut"]
        if len(shortcut_ids) >= CAP and not note:
            problems.append(
                f"{j['id']}: redo chain {base} already has {len(shortcut_ids)} shortcut "
                f"verdicts ({', '.join(shortcut_ids)}); the third shortcut stops the chain. "
                f"Write rescope_decision (re-scoped claim enumeration + Ravi's decision, "
                f">= 12 chars) on a {base} chain job in the same register edit before "
                f"registering a further redo (SYS-REDO-CHAIN-CAP)")
    return problems


def launch_problems(before_jobs, after_jobs):
    """Launch guard for jobsdb.update (REV-SYS-REDO-CHAIN-CAP defect 3,
    completed by REV-SYS-REDO-CHAIN-CAP-2): a pre-registered redo must
    not launch past the cap either. A non-exempt job moving into
    running/code-done from ANY previous status other than
    running/code-done — scheduled, held, waiting_blender_admission
    (the admission launch itself; scheduled -> waiting -> running must
    not evade in two steps), done and superseded (a relaunch) — while
    its chain is capped in the after state (>= CAP shortcuts, no note,
    not closed right-way — the same capped predicate drift flags, so a
    third verdict landing in the same edit as the launch cannot slip
    past) is refused until a rescope_decision note exists on the chain.
    Only that transition is guarded: an already-running/code-done job
    is history and never refused, so validate() stays history-safe and
    no register write is bricked by a chain that capped mid-flight."""
    before = {j["id"]: j for j in before_jobs or []
              if isinstance(j, dict) and j.get("id")}
    after = [j for j in after_jobs or [] if isinstance(j, dict) and j.get("id")]
    grouped = chains(after)
    problems = []
    for j in after:
        prev = before.get(j["id"])
        if prev is None or is_review_of_other(j, after):
            continue
        if prev.get("status") in ("running", "code-done"):
            continue
        if j.get("status") not in ("running", "code-done"):
            continue
        base, _rnd = split_id(j["id"])
        items = grouped.get(base, [])
        st = chain_state(items)
        if st["capped"]:
            problems.append(
                f"{j['id']}: launching ({prev.get('status')} -> {j.get('status')}) "
                f"into redo chain {base} with {st['n_shortcut']} shortcut verdicts "
                f"({', '.join(st['shortcuts'])}); the third shortcut stops the chain. "
                f"Write rescope_decision (re-scoped claim enumeration + Ravi's decision, "
                f">= 12 chars) on a {base} chain job in the same register edit before "
                f"launching a further redo (SYS-REDO-CHAIN-CAP)")
    return problems
