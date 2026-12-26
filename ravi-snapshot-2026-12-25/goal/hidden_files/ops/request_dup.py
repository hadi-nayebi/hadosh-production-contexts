"""One duplicate_of rule for every consumer of request debt
(SYS-DEBT-DUPLICATE-2, Dec 25 2026).

A request marked `duplicate_of` another is closed: its work lives under the
request it duplicates (H143 duplicate_of H145). The chain must end at a
request that is not itself a duplicate. A marker naming a missing request,
itself, a cycle, or a malformed value is a named problem, never silently
closed and never silently debt-free.

Consumers: dashboard.request_rows (Requests panel, work-debt orders) and
drift_check.r_ledger (asks-ledger rows linked by H-id). Before this module the
dashboard closed H143 while r_ledger still read a ledger row citing H143 as
debt (REV-SYS-DEBT-DUPLICATE probe P6). Both now call these functions; do not
copy the rule into either file.
"""


def _walk(r, by_id):
    """(end_id, problem) following r's duplicate_of chain.
    end_id is the request the work lives under (r's own id when r carries no
    marker); end_id is None exactly when problem is set."""
    if "duplicate_of" not in r:
        return r.get("id"), None
    seen = {r.get("id")}
    cur = r.get("duplicate_of")
    while True:
        if not isinstance(cur, str) or not cur or cur != cur.strip():
            return None, f"duplicate_of {cur!r} is not a request id"
        if cur in seen:
            return None, f"duplicate_of chain cycles back to {cur}"
        if cur not in by_id:
            return None, f"duplicate_of names missing request {cur}"
        seen.add(cur)
        nxt = by_id[cur]
        if "duplicate_of" not in nxt:
            return cur, None
        cur = nxt.get("duplicate_of")


def duplicate_state(r, by_id):
    """(closed, problem) for request r: closed when r carries a valid
    duplicate_of chain; problem names a broken marker."""
    end, problem = _walk(r, by_id)
    return ("duplicate_of" in r and problem is None), problem


def resolve_request(rid, by_id):
    """(work_id, problem) for a request id cited anywhere (ledger row, job).
    work_id is the request whose jobs carry the work: the end of a valid
    duplicate chain, else rid itself (a broken marker keeps rid, with the
    problem named so the consumer reports it). Unknown ids resolve to
    themselves with no problem: an id the register does not hold is not a
    duplicate marker fault."""
    r = by_id.get(rid)
    if r is None:
        return rid, None
    end, problem = _walk(r, by_id)
    if problem:
        return rid, problem
    return end, None
