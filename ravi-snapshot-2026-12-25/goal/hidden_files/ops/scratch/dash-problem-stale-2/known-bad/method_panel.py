"""Method quality (Hadi, Dec 24, 2026 23:24, request H116).

Every dashboard shows how many finished fix/build jobs were done the right
(professional, cited) way vs a shortcut / sloppy / objectively incorrect way.
Source: `method_verdict` (+ `method_source`) on each job in jobs.json, written
by method review workers (REV-METHOD and later reviews).

Buckets (unreviewed is NEVER counted as right):
  RIGHT      verdict pro/right AND a non-empty method_source
  SHORTCUT   verdict shortcut/wrong/sloppy/incorrect/redo  (redo job open or done)
  UNSURE     verdict unsure/research, or pro/right with no source cited
  UNREVIEWED no verdict yet
Scope: build jobs with status done / code-done / code-verified (finished work).
Redo jobs: `redo_of` field, or id containing REDO, or task starting "Redo".
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import focus as _focus   # orders respect the current focus (H121); counts stay film-wide

FINISHED = {"done", "code-done", "code-verified"}
RIGHT_V = {"pro", "right", "right-way", "professional"}
BAD_V = {"shortcut", "wrong", "sloppy", "incorrect", "redo", "garbage"}
UNSURE_V = {"unsure", "research", "researching"}


def _types(j):
    t = j.get("type")
    return t if isinstance(t, list) else [t]


def is_redo(j):
    return bool(j.get("redo_of")) or "REDO" in str(j.get("id", "")).upper() \
        or str(j.get("task", "")).strip().lower().startswith("redo")


def verdict_bucket(j):
    # Normalise wording variants reviewers actually write: "right way",
    # "right way (REV-X)", "right_way" all mean right-way. Without this,
    # 4 right-way jobs counted as unsure on Dec 25, 2026 (10 shown, 6 real).
    v = re.sub(r"[\s_]+", "-", str(j.get("method_verdict") or "").strip().lower())
    if not v:
        return "unreviewed"
    if v in BAD_V or v.startswith("shortcut"):
        return "shortcut"
    if v in RIGHT_V or v.startswith("right") or v.startswith("pro"):
        return "right" if str(j.get("method_source") or "").strip() else "unsure"
    if v in UNSURE_V or v.startswith("unsure"):
        return "unsure"
    return "unsure"   # unknown wording: never counted as right


def metrics(reg):
    jobs = (reg or {}).get("jobs", [])
    by_id = {j.get("id"): j for j in jobs}
    redo = [j for j in jobs if is_redo(j) and j.get("status") != "superseded"]
    scope = [j for j in jobs if "build" in _types(j) and j.get("status") in FINISHED and not is_redo(j)]
    m = dict(right=[], shortcut=[], unsure=[], unreviewed=[])
    for j in scope:
        m[verdict_bucket(j)].append(j["id"])
    redo_open = [j["id"] for j in redo if j.get("status") not in ("done",)]
    redo_done = [j["id"] for j in redo if j.get("status") == "done"]
    # a shortcut with no redo job (by redo_of / redo_job link) is debt
    linked = set()
    for j in redo:
        ro = j.get("redo_of")
        for x in (ro if isinstance(ro, list) else re.split(r"[,\s]+", str(ro or ""))):
            if x:
                linked.add(x.strip())
    for jid in m["shortcut"]:
        rj = by_id[jid].get("redo_job")
        if rj and rj in by_id:
            linked.add(jid)
    no_redo = [x for x in m["shortcut"] if x not in linked]
    review_live = [j["id"] for j in jobs if "review" in _types(j) and j.get("status") in ("running", "scheduled")
                   and re.search(r"method", str(j.get("task", "")) + " " + str(j.get("id", "")), re.I)]
    n = len(scope)
    line = (f"Method: {len(m['right'])} right way · {len(m['shortcut'])} shortcut/wrong · "
            f"{len(m['unsure'])} unsure · {len(m['unreviewed'])} not reviewed (of {n} finished builds) · "
            f"redo {len(redo_open)} open, {len(redo_done)} done")
    short = (f"Method: {len(m['right'])} right · {len(m['shortcut'])} shortcut · {len(m['unsure'])} unsure · "
             f"{len(m['unreviewed'])} unreviewed · redo {len(redo_open)} open, {len(redo_done)} done")
    # Orders only for in-focus work: a held unit's unreviewed/shortcut build
    # waits for that unit's turn (H121). Counts above stay film-wide.
    allowed = _focus.focus_units(reg)
    focus_ids = lambda ids: [i for i in ids if _focus.in_focus(by_id[i], allowed)]
    return dict(short=short, n=n, right=m["right"], shortcut=m["shortcut"], unsure=m["unsure"], unreviewed=m["unreviewed"],
                redo_open=redo_open, redo_done=redo_done, no_redo=no_redo, review_live=review_live, line=line,
                unreviewed_focus=focus_ids(m["unreviewed"]), no_redo_focus=focus_ids(no_redo))


def colour(mm):
    if mm["shortcut"] or mm["no_redo"]:
        return "#C62828"
    if mm["unreviewed"] or mm["unsure"]:
        return "#B26A00"
    return "#00664A"


def diag(mm):
    out = []
    no_redo = mm.get("no_redo_focus", mm["no_redo"])
    if no_redo:
        out.append(dict(sev=3, problem=f"{len(no_redo)} in-focus job(s) judged shortcut/wrong with no redo job: "
                        + ", ".join(no_redo[:6]) + ("…" if len(no_redo) > 6 else ""),
                        change="DO NOW: Ravi register a redo job (redo_of, method_source) for each. "
                               "Done when every in-focus shortcut job has a redo job in jobs.json."))
    unreviewed = mm.get("unreviewed_focus", mm["unreviewed"])
    if unreviewed and not mm["review_live"]:
        out.append(dict(sev=2, problem=f"{len(unreviewed)} in-focus finished build job(s) have no method review "
                        f"({', '.join(unreviewed[:6])}) and no method review is running or scheduled.",
                        change="DO NOW: Ravi launch a method review worker for them. "
                               "Done when a method review job is running in jobs.json."))
    return out
