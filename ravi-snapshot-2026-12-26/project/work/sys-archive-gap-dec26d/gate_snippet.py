

# Judged-dimensions gate (SYS-ARCHIVE-GAP-DEC26D, Dec 26 2026).
# Archive gap 'audit judge: printed dimension never judged' seen 25
# (every row lesson): audit judge() prints a dimension (head base,
# jerk_max, users, alpha, ...) that no verdict ever judges, and the
# consumer inherits the silence. The skill line alone re-fired, and
# baselining while audits keep running only resets the counter, so
# the form is structural at the register write edge, inverted like
# the gates above: detecting printed dimensions in audit prose/code
# would be a spelling list, so EVERY video research AUDIT job
# entering code-done (or done skipping code-done) records
# judged_dimensions -- on the job or inside its code_done record --
# listing every dimension its judge prints, each either judged or
# named unjudged with a reason and a consumer. A printed dimension
# in neither list, an empty judged list, and every malformed shape
# refuse by name; a false printed list is an explicit attestation
# review can catch against the judge's own output. A record
# validates when first recorded whatever the status, and a valid
# recorded record never weakens (printed/judged sets only grow; a
# dimension moving judged -> unjudged is weakening, unjudged ->
# judged is strengthening). Scope is read from the before OR after
# job, so re-typing/re-kinding in the entering edit cannot evade;
# history with no record passes unrelated edits. Register-status
# rule only: nothing here sits in front of Blender, a draft or
# delivery, and scheduled registration stays open.
JUDGED_DIMENSIONS_TEMPLATE = (
    'judged_dimensions={"printed": ["<every dimension judge() '
    'prints>"], "judged": ["<each printed dimension a verdict '
    'judges>"], "unjudged": [{"dimension": "<printed but not '
    'judged>", "reason": "<why>", "consumer": "<who reads it '
    'unjudged>"}]} (on the job or inside code_done)')


def _is_video_research_audit(job):
    if not isinstance(job, dict):
        return False
    jid = job.get("id")
    types = job.get("type")
    return job.get("kind") == "video" \
        and isinstance(types, str) \
        and "research" in types.split("+") \
        and isinstance(jid, str) and "AUDIT" in jid


def _dimension_names(rec, key, out):
    """The dimension-name list rec[key] as a list, or None with the
    refusal named in out. Names are exact strings: padded,
    duplicate, non-string and unhashable entries refuse by name,
    never crash and never silently merge."""
    v = rec.get(key)
    if not isinstance(v, list):
        out.append(f"judged_dimensions.{key} must be a list of "
                   f"dimension names, got {type(v).__name__}")
        return None
    seen = []
    for e in v:
        if not isinstance(e, str) or not e.strip():
            out.append(f"judged_dimensions.{key} entry {e!r} is "
                       f"not a dimension name (non-empty string)")
        elif e != e.strip():
            out.append(f"judged_dimensions.{key} entry {e!r} is "
                       f"padded; dimension names are exact")
        elif e in seen:
            out.append(f"judged_dimensions.{key} entry {e!r} is "
                       f"duplicated; one entry per dimension")
        else:
            seen.append(e)
    return seen


def judged_dimensions_record_problems(rec):
    """Problems with one judged_dimensions record; [] when every
    printed dimension is judged or named unjudged with a reason
    and a consumer. Never raises on malformed shapes."""
    if not isinstance(rec, dict):
        return [f"judged_dimensions must be an object "
                f"{{printed, judged, unjudged}}, got "
                f"{type(rec).__name__}; record "
                f"{JUDGED_DIMENSIONS_TEMPLATE}"]
    out = []
    extra = sorted(str(k) for k in rec
                   if k not in ("printed", "judged", "unjudged"))
    if extra:
        out.append(f"judged_dimensions has unknown field(s) "
                   f"{extra}; exactly printed/judged/unjudged")
    printed = _dimension_names(rec, "printed", out)
    judged = _dimension_names(rec, "judged", out)
    if printed is not None and not printed:
        out.append("judged_dimensions.printed is empty; list "
                   "every dimension judge() prints (an empty "
                   "printed list judges nothing vacuously)")
    if judged is not None and not judged:
        out.append("judged_dimensions.judged is empty; an audit "
                   "that judges no printed dimension is not "
                   "code-done")
    unjudged = []
    raw_un = rec.get("unjudged")
    if not isinstance(raw_un, list):
        out.append(f"judged_dimensions.unjudged must be a list, "
                   f"got {type(raw_un).__name__}")
    else:
        for e in raw_un:
            if not isinstance(e, dict):
                out.append(f"judged_dimensions.unjudged entry "
                           f"{e!r} is not an object "
                           f"{{dimension, reason, consumer}}")
                continue
            extra = sorted(str(k) for k in e if k not in
                           ("dimension", "reason", "consumer"))
            if extra:
                out.append(f"judged_dimensions.unjudged entry "
                           f"has unknown field(s) {extra}; "
                           f"exactly dimension/reason/consumer")
            dim = e.get("dimension")
            if not isinstance(dim, str) or not dim.strip() \
                    or dim != dim.strip():
                out.append(f"judged_dimensions.unjudged "
                           f"dimension {dim!r} is not an exact "
                           f"dimension name")
                continue
            if dim in unjudged:
                out.append(f"judged_dimensions.unjudged "
                           f"dimension {dim!r} is duplicated; "
                           f"one entry per dimension")
                continue
            unjudged.append(dim)
            reason = e.get("reason")
            if not isinstance(reason, str) \
                    or len(reason.strip()) < 12:
                out.append(f"judged_dimensions.unjudged "
                           f"{dim!r} reason must say why it is "
                           f"not judged (>= 12 chars)")
            consumer = e.get("consumer")
            if not isinstance(consumer, str) \
                    or not consumer.strip() \
                    or consumer != consumer.strip():
                out.append(f"judged_dimensions.unjudged "
                           f"{dim!r} consumer must name who "
                           f"reads it unjudged (exact string)")
    if printed is not None and judged is not None:
        for dim in judged:
            if dim not in printed:
                out.append(f"judged_dimensions.judged {dim!r} "
                           f"is not in printed; judged names "
                           f"only dimensions judge() prints")
        for dim in unjudged:
            if dim not in printed:
                out.append(f"judged_dimensions.unjudged "
                           f"{dim!r} is not in printed; "
                           f"unjudged names only dimensions "
                           f"judge() prints")
            if dim in judged:
                out.append(f"judged_dimensions dimension "
                           f"{dim!r} is both judged and "
                           f"unjudged; one verdict per "
                           f"dimension")
        for dim in printed:
            if dim not in judged and dim not in unjudged:
                out.append(f"judged_dimensions printed "
                           f"dimension {dim!r} is neither "
                           f"judged nor named unjudged with a "
                           f"reason and consumer")
    return out


def _judged_dimensions_records(job):
    """Every judged_dimensions record a job carries: the job field
    and/or code_done.judged_dimensions, as (where, record)."""
    out = []
    if isinstance(job, dict):
        if "judged_dimensions" in job:
            out.append(("judged_dimensions",
                        job.get("judged_dimensions")))
        cd = job.get("code_done")
        if isinstance(cd, dict) and "judged_dimensions" in cd:
            out.append(("code_done.judged_dimensions",
                        cd.get("judged_dimensions")))
    return out


def _dimension_set(rec, key):
    """The exact name set rec[key] declares, or None when the
    record does not declare it in readable form."""
    if not isinstance(rec, dict):
        return None
    v = rec.get(key)
    if not isinstance(v, list):
        return None
    return {e for e in v if isinstance(e, str)}


def judged_dimensions_problems(before_jobs, d):
    """Write-edge gate: a video research AUDIT job entering
    code-done (or done skipping code-done) without a valid
    judged_dimensions record refuses by name; a record validates
    when first recorded whatever the status; a valid recorded
    record never weakens. History passes unrelated edits. Never
    raises on malformed register shapes."""
    raw = d.get("jobs") if isinstance(d, dict) else None
    if not isinstance(raw, list):
        return [f"register jobs must be a list, got "
                f"{type(raw).__name__}; judged dimensions "
                f"cannot be judged"]
    prev = {j["id"]: j for j in before_jobs
            if isinstance(j, dict) and isinstance(j.get("id"), str)}
    out = []
    for j in raw:
        if not isinstance(j, dict) \
                or not isinstance(j.get("id"), str):
            continue    # code-done review-entry gate refuses these
        p = prev.get(j["id"])
        if not (_is_video_research_audit(j)
                or _is_video_research_audit(p)):
            continue
        st = j.get("status")
        pst = p.get("status") if p is not None else None
        entering = (st == "code-done" and pst != "code-done") or \
            (st == "done" and pst not in ("code-done", "done"))
        after_recs = _judged_dimensions_records(j)
        prev_recs = _judged_dimensions_records(p)
        if entering and not after_recs:
            out.append(
                f"{j['id']}: entering {st} without "
                f"judged_dimensions; record "
                f"{JUDGED_DIMENSIONS_TEMPLATE}")
        # A record validates when first recorded, whatever the
        # status; entering validates every record it carries.
        prev_wheres = {w for w, _ in prev_recs}
        for where, rec in after_recs:
            if entering or where not in prev_wheres:
                out.extend(
                    f"{j['id']}: {where}: {prob}" for prob in
                    judged_dimensions_record_problems(rec))
        # Strength monotonicity: a valid recorded record stays,
        # its printed and judged sets only grow.
        for where, prev_rec in prev_recs:
            if judged_dimensions_record_problems(prev_rec):
                continue    # invalid history: repair allowed
            after = dict(after_recs).get(where)
            if after is None:
                out.append(
                    f"{j['id']}: recorded {where} may not be "
                    f"removed; the judged-dimensions record "
                    f"stands (strengthen it, never empty it)")
                continue
            if judged_dimensions_record_problems(after):
                if not entering and where in prev_wheres:
                    out.append(
                        f"{j['id']}: recorded {where} may not "
                        f"be invalidated; the "
                        f"judged-dimensions record stands")
                continue
            for key in ("printed", "judged"):
                before_set = _dimension_set(prev_rec, key)
                after_set = _dimension_set(after, key)
                if before_set and after_set is not None \
                        and not before_set <= after_set:
                    out.append(
                        f"{j['id']}: recorded {where}.{key} "
                        f"may not shrink "
                        f"({sorted(before_set - after_set)} "
                        f"gone; add dimensions to strengthen, "
                        f"never drop a recorded one)")
    return out
