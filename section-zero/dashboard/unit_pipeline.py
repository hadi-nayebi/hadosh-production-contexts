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
import os, re, glob, time, datetime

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

def _skel_cell(per_n, n=None, live_frags=None):
    cell = _stage(per_n["SKEL-U"])
    tx = per_n["TX"]
    cell["tx_rows"] = [{"id": i, "status": s} for i, s in tx]
    _txlab = (" · " + ("caption-keys " if tx[0][0].endswith("-CAPTION-KEYS") else "TX ") + tx[0][1]) if tx else ""
    cell["stage_label"] = cell["stage"] if per_n["SKEL-U"] else ("no skeleton row" + _txlab)
    # v129: audio layer live whole film 2026-12-13 15:12 (v97 20:14.9):
    # unit-04..14.json compartments are in the live root includes, so
    # SKEL-U "no row" 13/14 was false for U04-U14. Live frag list decides.
    # v130: U01-U03 live in bNNN frags, not unit-NN.json (SKEL read
    # no-row/pending beside live 20:14.9 whole film).
    _bfrags = {1: ["b001-005.json", "b006-010.json"],
               2: ["b006-010.json", "b011-015.json", "b016-020.json"],
               3: ["b021-025.json", "b026-030.json", "b031-035.json"]}
    _need = _bfrags.get(n) or (["unit-%02d.json" % n] if n else [])
    if n and live_frags and _need and all(f in live_frags for f in _need):
        cell["stage"] = "audio live"
        _open=[i for i,s in tx if s not in ("done","done-unreviewed")]
        cell["stage_label"] = "audio live" + (f" · caption/TX open: {','.join(_open)}" if _open else "")
        cell["pct"] = 100; cell["pct_label"] = "100 = audio compartment in live frags, not SKEL/caption rows done (done/total are row counts)"
        cell["live_frag"] = "+".join(_need)
    return cell

def build(plans_dir, beats_panel=None, live_frags=None):
    ctx = os.path.join(plans_dir, "jobs", "ctx")
    per = {n: {"REF": [], "SKEL-U": [], "TX": [], "UPDF": [], "ASSET": [], "APPLY": []}
           for n in range(1, 15)}
    parked = 0
    for path in glob.glob(os.path.join(ctx, "*.md")):
        fm = _fm(path)
        if fm.get("parked_reason") == "PIPELINE_V2" and fm.get("status") == "parked":
            parked += 1
        jid, status = fm.get("id", ""), fm.get("status", "")
        m = re.match(r"REF-U(\d\d)(?:-|$)", jid)  # v121: redo rows REF-U02-0843/REF-U03-R were invisible
        if m and 1 <= int(m.group(1)) <= 14:
            per[int(m.group(1))]["REF"].append((jid, status)); continue
        m = re.match(r"TX-U(\d\d)-LOCK$", jid)
        if m and 1 <= int(m.group(1)) <= 14:
            # v125: TX lock is not a skeleton (audio+caption JSON unit);
            # counting it read U4-U9 SKEL-U done with no skeleton row.
            per[int(m.group(1))]["TX"].append((jid, status)); continue
        m = re.match(r"SKEL-U(\d\d)(?:-|$)", jid)
        if m and 1 <= int(m.group(1)) <= 14:
            # v128: SKEL-U01/U02-CAPTION-KEYS are caption-key writes, not the
            # audio skeleton (Hadi 14:04 audio layer first); counting them
            # read SKEL-U done 2/14 with no audio compartment built.
            if jid.endswith("-CAPTION-KEYS"):
                per[int(m.group(1))]["TX"].append((jid, status))
            else:
                per[int(m.group(1))]["SKEL-U"].append((jid, status))
            continue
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
                    # v159: REF-AUDIT header (row50094 12:45) displaced the
                    # counts line to line 2; line1-only parse lost ok/rows
                    # and read job-row pct beside SUPERSEDED counts.
                    if ref_line1.startswith("# REF-AUDIT"):
                        ref["ref_audit"] = ref_line1[:200]
                        ref["ref_superseded"] = "SUPERSEDED" in ref_line1
                        _am = re.search(r"recount row (\d+)", ref_line1)
                        ref["ref_recount_row"] = int(_am.group(1)) if _am else None
                        ref_line1 = f.readline().strip() or ref_line1
            except OSError:
                pass
            ref["ref_md_line1"] = (ref_line1 or "")[:200] or None
            # v132: REF ok0 from a pre-audio-live REF.md read as current
            _mt = os.path.getmtime(ref_path)
            ref["ref_age_min"] = max(0, round((time.time() - _mt) / 60))
            ref["ref_at"] = datetime.datetime.fromtimestamp(_mt).strftime("%H:%M")
            ref["ref_stale"] = ref["ref_age_min"] > 120
            mm = re.search(r"lines\s+(\d+).*?ok[=\s](\d+)", ref_line1 or "")  # v128: U02 'lines 13 · ok=9 mismatch=4' missed ok\\s, REF read job-done 100% beside mismatch4
            kv = dict(re.findall(r"(?<![\w-])(rows|ok|mismatches|mismatch_rows|missing_rows|gaps_closed|status)=([\w.-]+)", ref_line1 or ""))  # v117 mismatch_rows= must not overwrite rows=; v121 ok= is the REF numerator (U02/U03 ok=0 read done-unreviewed, pct null)
            # v121: REF done/total are REF.md ok/rows, never the job-row
            # count (U04-U12 read pct0 beside done1/1); job rows apart.
            ref["job_done"], ref["job_total"] = ref.get("done"), ref.get("total")
            if mm and int(mm.group(1)):
                ref["done"], ref["total"] = int(mm.group(2)), int(mm.group(1))
                ref["pct"] = round(100.0 * ref["done"] / ref["total"])
                ref["stage"] = "REF ok %s/%s rows" % (mm.group(2), mm.group(1))  # v125 denominator is REF rows (beats+hinge), not beats
                ref["ref_rows"], ref["ref_ok"] = ref["total"], ref["done"]
            elif kv.get("rows", "").isdigit() and int(kv["rows"]):
                _rows = int(kv["rows"])
                _mis = int(kv["mismatches"]) if kv.get("mismatches", "").isdigit() else (int(kv["mismatch_rows"]) if kv.get("mismatch_rows", "").isdigit() else None)
                if kv.get("ok", "").isdigit():
                    _ok = int(kv["ok"])
                    ref["done"], ref["total"] = _ok, _rows
                    ref["pct"] = round(100.0 * _ok / _rows)
                    ref["stage"] = "REF ok %d/%d rows" % (_ok, _rows)
                    ref["ref_ok"] = _ok
                else:
                    # mismatches=unknown is unknown, never 0/guessed
                    ref["pct"] = round(100.0 * max(0, _rows - _mis) / _rows) if _mis is not None else None
                    if _mis is not None: ref["done"], ref["total"] = max(0, _rows - _mis), _rows
                    ref["stage"] = ("%d mismatches" % _mis) if _mis else ("REF " + kv["status"].replace("_", " ") if kv.get("status") else "REF built")
                ref["ref_rows"], ref["ref_mismatches"] = _rows, _mis
                if kv.get("missing_rows", "").isdigit():
                    ref["ref_missing_rows"] = int(kv["missing_rows"])
        else:
            ref["ref_md_line1"] = None
        # v146: REF.md stale >120m (14/14, 217-692m) bar read as current 0-89%;
        # stale pct apart, pct=null = no bar (UPDF no-score precedent)
        if ref.get("ref_stale") and ref.get("pct") is not None:
            ref["ref_pct_stale"] = ref["pct"]; ref["pct"] = None
            ref["pct_label"] = f"REF stale {ref.get('ref_age_min')}m — last pct {ref['ref_pct_stale']} at {ref.get('ref_at')}, not current; no bar"
        # v157: REF ok0/13 rows read as zero work beside cells ok63/78
        # (U07 arrow column missing13); stale REF stage read current.
        _cm = re.search(r"cells ok(\d+)(?:/mismatch\d+)?(?:/missing\d+)? of (\d+)", ref_line1 or "")
        if _cm:
            ref["ref_cells_ok"], ref["ref_cells_total"] = int(_cm.group(1)), int(_cm.group(2))
        if ref.get("ref_superseded"):
            ref["stage_label"] = f"REF audited {ref.get('ref_at')} · counts SUPERSEDED · recount row {ref.get('ref_recount_row')} · last {ref.get('stage')}"
            if ref.get("pct") is not None:
                ref["ref_pct_stale"] = ref["pct"]; ref["pct"] = None
        elif ref.get("ref_stale"):
            ref["stage_label"] = f"REF stale {ref.get('ref_age_min')}m · last {ref.get('stage')}"
        elif _cm and ref.get("ref_ok") == 0:
            ref["stage_label"] = f"{ref.get('stage')} · cells ok{_cm.group(1)}/{_cm.group(2)}"
        else:
            ref["stage_label"] = ref.get("stage")
        updf = _stage(per[n]["UPDF"])
        chips = [c for c in meta.get("chips", []) if "PDF" in c]
        if chips:
            updf["pdf_chip"] = chips[0]
            if updf["stage"] == "no row":
                updf["stage"] = chips[0]
        # v123: generic pending/done/running hid the PDF version+score
        # (U02 pending beside PDF v3 94.25). stage_label is what the page
        # shows; stage stays the row-state for colour/counts.
        # v125: cell label = short chip (PDF v5 95.25); full chip deep.
        _chip = updf.get("pdf_chip") or ""
        _sm = re.match(r"(PDF v\S+ (?:score\d+|[\d.]+%?)|PDF v\S+)", _chip)
        updf["stage_label"] = (_sm.group(1) if _sm else _chip.split(" · ")[0][:28]) or updf["stage"]
        # v145: UPDF bar = PDF consolidation score from chip, not row-done
        # (U04 pct0 beside PDF85, U12 pct100 beside score66 read as film truth)
        _score = None
        _ms = re.search(r"score\s*(\d+(?:\.\d+)?)", _chip) or re.search(r"PDF v\S+ (\d+(?:\.\d+)?)%?", _chip)
        if _ms:
            try: _score = float(_ms.group(1))
            except Exception: _score = None
        _cap = re.search(r"cap(?:ped)?\s*(\d+)", _chip)
        if _score is not None and _cap: _score = min(_score, float(_cap.group(1)))
        if _score is not None:
            updf["row_pct"] = updf.get("pct"); updf["score"] = _score; updf["pct"] = round(_score)
            updf["pct_label"] = f"PDF score {_score:g} (row state {updf.get('stage')}, row_pct {updf.get('row_pct')})"
        elif _chip:
            updf["row_pct"] = updf.get("pct"); updf["score"] = None; updf["pct"] = None
            updf["pct_label"] = f"no PDF score in chip — no bar (row state {updf.get('stage')}, row_pct {updf.get('row_pct')})"
            if "no score" not in updf.get("stage_label",""): updf["stage_label"] = updf.get("stage_label","") + " · no score"  # v156 U07/U09/U10/U14 blank score beside PDF vN
        _desc = [c for c in meta.get("chips", []) if c.startswith("desc v")]
        if _desc:  # v157 U07 desc v6 work invisible in UNIT PIPELINE cell (PDF v4 only)
            updf["desc_ahead_chip"] = _desc[0]
            updf["stage_label"] = updf.get("stage_label", "") + " · " + _desc[0].split(" — ")[0]
        if ref.get("ref_rows") is not None and meta.get("beats") and ref["ref_rows"] != len(meta["beats"]):
            ref["ref_rows_note"] = ("REF rows %d vs unit beats %d — hinge part counted in REF (see REF.md line 1), not an extra beat" % (ref["ref_rows"], len(meta["beats"])))
        rows.append({
            "unit": n, "label": meta.get("label", "Unit %d" % n),
            "title": meta.get("title"), "state": meta.get("state"),
            "beats": len(meta.get("beats", [])) or None,
            "REF": ref, "SKEL-U": _skel_cell(per[n], n, live_frags), "TX": _stage(per[n]["TX"]),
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
        "note": "stage % = done rows / live stage rows (duplicate/superseded/skipped excluded from denominator, counted in excluded_dead; rows capped at 6, rows_total/rows_shown name the cap); REF done/total/% = ok/rows from REF.md line 1 (lines/ok or rows=/ok= key=value; job-row count apart as job_done/job_total; redo rows REF-U02-0843/REF-U03-R counted); 'no row' = no job row exists yet, not 0% progress; parked PIPELINE_V2 counted apart",
    }
