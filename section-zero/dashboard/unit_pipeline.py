#!/usr/bin/env python3
"""PIPELINE v2 per-unit tile data (HQ pipeline-v2-dashboard, Hadi 2026-12-13 07:09).

One row per unit (14), columns REF / SKEL-U / UPDF / ASSET / APPLY.
Every cell is read from job-row front matter (plans/jobs/ctx/*.md) and, for
REF, from units/unit-NN/REF.md line 1 when it exists. Nothing is typed by
hand: a stage with no row reads 'no row', never a guessed state.
Parked PIPELINE_V2 rows are counted apart, never as stage progress.
Beats come from the caller's unitmap beats panel (195 beats + 2 hinge
parts = 197 transcript lines); this module never recounts the universe.
"""
import os, re, glob

DONE = ("done", "done-unreviewed", "reviewed-effective", "landed-staging")
DEAD = ("duplicate", "superseded", "skipped")  # v120: dead rows are not stage work

def _fm(path):
    try:
        with open(path, errors="ignore") as f:
            head = f.read(3000)
    except OSError:
        return {}
    m = re.match(r"---\n(.*?)\n---", head, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if mm:
            out[mm.group(1)] = mm.group(2).strip().strip('"')
    return out

def _stage(rows):
    """rows: list of (id, status). -> cell dict with stage + % done."""
    if not rows:
        return {"stage": "no row", "pct": None, "done": 0, "total": 0, "rows": []}
    live = [(i, s) for i, s in rows if s not in DEAD]
    excluded = len(rows) - len(live)
    if not live:
        return {"stage": rows[0][1], "pct": None, "done": 0, "total": 0,
                "excluded_dead": excluded, "rows_total": len(rows),
                "rows_shown": min(6, len(rows)),
                "rows": [{"id": i, "status": s} for i, s in rows[:6]]}
    done = sum(1 for _, s in live if s in DONE)
    total = len(live)
    if done == total:
        stage = "done"
    elif any(s in ("running", "claimed") for _, s in live):
        stage = "running"
    elif done:
        stage = "part done"
    else:
        stage = live[0][1] if total == 1 else "pending"
    return {"stage": stage, "pct": round(100.0 * done / total),
            "done": done, "total": total, "excluded_dead": excluded,
            "rows_total": len(rows), "rows_shown": min(6, len(rows)),
            "rows": [{"id": i, "status": s} for i, s in rows[:6]]}

def build(plans_dir, beats_panel=None):
    ctx = os.path.join(plans_dir, "jobs", "ctx")
    per = {n: {"REF": [], "SKEL-U": [], "UPDF": [], "ASSET": [], "APPLY": []}
           for n in range(1, 15)}
    parked = 0
    for path in glob.glob(os.path.join(ctx, "*.md")):
        fm = _fm(path)
        if fm.get("parked_reason") == "PIPELINE_V2" and fm.get("status") == "parked":
            parked += 1
        jid, status = fm.get("id", ""), fm.get("status", "")
        m = re.match(r"REF-U(\d\d)$", jid)
        if m and 1 <= int(m.group(1)) <= 14:
            per[int(m.group(1))]["REF"].append((jid, status)); continue
        m = re.match(r"TX-U(\d\d)-LOCK$", jid)
        if m and 1 <= int(m.group(1)) <= 14:
            per[int(m.group(1))]["SKEL-U"].append((jid, status)); continue
        m = re.match(r"UPDF-MATCH-U(\d\d)", jid)
        if m and 1 <= int(m.group(1)) <= 14:
            per[int(m.group(1))]["UPDF"].append((jid, status)); continue
        m = re.match(r"ASSET-U(\d\d)-", jid)
        if m and 1 <= int(m.group(1)) <= 14:
            per[int(m.group(1))]["ASSET"].append((jid, status)); continue
        m = re.match(r"UPDF-APPLY-U(\d\d)(?:-|$)", jid)
        if m and 1 <= int(m.group(1)) <= 14:
            per[int(m.group(1))]["APPLY"].append((jid, status)); continue
    units_meta = {}
    if isinstance(beats_panel, dict):
        for u in beats_panel.get("units", []):
            units_meta[u.get("n")] = u
    rows = []
    for n in range(1, 15):
        meta = units_meta.get(n, {})
        ref = _stage(per[n]["REF"])
        ref_path = os.path.join(plans_dir, "context", "units",
                                "unit-%02d" % n, "REF.md")
        ref_line1 = None
        if os.path.exists(ref_path):
            try:
                with open(ref_path, errors="ignore") as f:
                    ref_line1 = f.readline().strip()
            except OSError:
                pass
            ref["ref_md_line1"] = (ref_line1 or "")[:200] or None
            mm = re.search(r"lines\s+(\d+).*?ok\s+(\d+)", ref_line1 or "")
            kv = dict(re.findall(r"(?<![\w-])(rows|mismatches|gaps_closed|status)=([\w.-]+)", ref_line1 or ""))  # v117 mismatch_rows= must not overwrite rows=
            if mm and int(mm.group(1)):
                ref["pct"] = round(100.0 * int(mm.group(2)) / int(mm.group(1)))
                ref["stage"] = "REF.md %s/%s ok" % (mm.group(2), mm.group(1))
            elif kv.get("rows", "").isdigit() and int(kv["rows"]):
                # v117: REF-U02 line1 is key=value (rows=13 mismatches=8
                # status=not_done); the lines/ok regex read it pending 0%.
                _rows = int(kv["rows"])
                _mis = int(kv["mismatches"]) if kv.get("mismatches", "").isdigit() else None
                # mismatches=unknown (REF-U03) is unknown, never 0/guessed
                ref["pct"] = round(100.0 * max(0, _rows - _mis) / _rows) if _mis is not None else None
                ref["stage"] = ("%d mismatches" % _mis) if _mis else ("REF " + kv["status"].replace("_", " ") if kv.get("status") else "REF.md ok")
                ref["ref_rows"], ref["ref_mismatches"] = _rows, _mis
        else:
            ref["ref_md_line1"] = None
        updf = _stage(per[n]["UPDF"])
        chips = [c for c in meta.get("chips", []) if "PDF" in c]
        if chips:
            updf["pdf_chip"] = chips[0]
            if updf["stage"] == "no row":
                updf["stage"] = chips[0]
        rows.append({
            "unit": n, "label": meta.get("label", "Unit %d" % n),
            "title": meta.get("title"), "state": meta.get("state"),
            "beats": len(meta.get("beats", [])) or None,
            "REF": ref, "SKEL-U": _stage(per[n]["SKEL-U"]),
            "UPDF": updf, "ASSET": _stage(per[n]["ASSET"]),
            "APPLY": _stage(per[n]["APPLY"]),
        })
    total_beats = (beats_panel or {}).get("total")
    hinge = (beats_panel or {}).get("hinge_parts") or []
    return {
        "units": rows, "units_total": 14,
        "beats_total": total_beats,
        "transcript_lines_total": (total_beats + len(hinge)) if total_beats else None,
        "hinge_parts": hinge,
        "parked_pipeline_v2": parked,
        "source": "plans/jobs/ctx/*.md front matter (REF-U/TX-U-LOCK/UPDF-MATCH-U/ASSET-U/UPDF-APPLY-U) + units/unit-NN/REF.md line 1; beats from unitmap panel",
        "note": "stage % = done rows / live stage rows (duplicate/superseded/skipped excluded from denominator, counted in excluded_dead; rows capped at 6, rows_total/rows_shown name the cap); REF % = ok rows / rows from REF.md line 1 (lines/ok or rows=/mismatches= key=value) once built); 'no row' = no job row exists yet, not 0% progress; parked PIPELINE_V2 counted apart",
    }
