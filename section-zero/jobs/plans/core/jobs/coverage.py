#!/usr/bin/env python3
"""coverage.py — graduated-type production coverage for one video (Hadi 2026-12-16 12:29, DESIGN_LOG D28).

Question it answers: for every graduated type, is every unit of work this video owes minted exactly
once across BOTH sides (never duplicated), and how much is done?

Owed is derived from real DONE inputs only (the chain grows as producers land):
  PDF-SEGMENT      1 per unit in UNITS (units without approved PDFs; Units 1-5 approved, never rebuilt)
  PDF-SEG-CONTEXT  1 per segment of the unit's canonical segments.json
  PDF-SEG-DRAFT    1 per segment whose CONTEXT is DONE
  PDF-PANEL-IMAGE  1 per panel listed in a DONE DRAFT's draft.json
  PDF-SEG-IMAGE    1 per segment whose DRAFT is DONE
Canonical segmentation of a unit = the segments.json most cited by that unit's live CONTEXT instances
(the chain actually built on), else the DONE production PDF-SEGMENT (ravi first), else none (GAP).

minted  = a live (not INVALIDATED/REJECTED/CANCELLED) instance covers the key, any side, any run_kind
dup     = >1 live PRODUCTION instance on the same key (test/CONF rounds run both sides by design)
gap     = key owed and no live instance covers it
held gap = a gap of a type under an active production hold (job_types/_plan_jobs/production_holds.json,
           C173 calibration): owed-after-calibration, NOT a plain gap and NOT to be minted until release

Usage: python3 plans/core/jobs/coverage.py [--write] [--json] | --selftest
--write regenerates plans/plan/GRADUATED_COVERAGE.md and plans/plan/coverage.json.
"""
import os, re, sys, json, glob
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
ROOT = os.path.dirname(PLANS)
GRAD = ["PDF-SEGMENT", "PDF-SEG-CONTEXT", "PDF-SEG-DRAFT", "PDF-PANEL-IMAGE", "PDF-SEG-IMAGE"]
UNITS = [f"unit-{n:02d}" for n in range(6, 15)]   # Units 1-5 approved 100% (STAMPS), never rebuilt
DEAD = {"INVALIDATED", "REJECTED", "CANCELLED"}
DONE = {"DONE", "LANDED", "CONDENSED"}

def fm_of(path):
    import yaml
    t = open(path, encoding="utf-8", errors="replace").read()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    try: return yaml.safe_load(m.group(1)) or {} if m else {}
    except Exception: return {}

def norm_unit(u):
    if not u: return ""
    m = re.search(r"(\d+)", str(u)); return f"unit-{int(m.group(1)):02d}" if m else str(u)

def key_of(fm):
    t = fm.get("type_id"); s = fm.get("scope") or {}
    u = norm_unit(s.get("unit")); seg = s.get("segment") or ""
    iid = fm.get("instance_id", "")
    if not seg:
        m = re.search(r"-U\d+(S\d+)", iid); seg = m.group(1) if m else ""
    if t == "PDF-SEGMENT": return (t, u, "", "")
    if t == "PDF-PANEL-IMAGE":
        p = s.get("panel") or ""
        if not p:
            m = re.search(r"-U\d+S\d+(P\d+)", iid); p = m.group(1) if m else ""
        return (t, u, seg, p)
    return (t, u, seg, "")

def srcs(fm):
    return [x.get("path") for x in fm.get("source") or [] if isinstance(x, dict) and x.get("path")]

def load(plans=PLANS):
    out = []
    for p in glob.glob(os.path.join(plans, "job_instances", "*.md")):
        fm = fm_of(p)
        if fm.get("type_id") in GRAD and fm.get("instance_id"): out.append(fm)
    return out

def read_json(plans, rel):
    p = os.path.join(os.path.dirname(plans), rel)
    try: return json.load(open(p))
    except Exception: return None

HELD_LABEL = "owed-after-calibration (C173 hold)"

def load_holds(plans=PLANS):
    """Active production holds {type: entry} via production_holds.py (one reader; broken file fails closed)."""
    if HERE not in sys.path: sys.path.insert(0, HERE)
    import production_holds
    return production_holds.load(os.path.join(plans, "job_types", "_plan_jobs", "production_holds.json"))

def compute(insts, plans=PLANS):
    holds = load_holds(plans)
    live = [f for f in insts if f.get("lifecycle") not in DEAD]
    by_key = defaultdict(list)
    for f in live: by_key[key_of(f)].append(f)
    owed = []                               # (key, reason)
    notes = []
    for u in UNITS:
        owed.append((("PDF-SEGMENT", u, "", ""), "unit"))
        ctx_src = Counter(s for f in live if f.get("type_id") == "PDF-SEG-CONTEXT" and key_of(f)[1] == u
                          for s in srcs(f) if s.endswith("segments.json"))
        canon = ctx_src.most_common(1)[0][0] if ctx_src else None
        if not canon:
            prod = sorted([f for f in live if key_of(f)[:2] == ("PDF-SEGMENT", u) and f.get("lifecycle") in DONE
                           and f.get("run_kind") == "production"], key=lambda f: (f.get("side") != "ravi", f["instance_id"]))
            if prod: canon = f"plans/job_instances/{prod[0]['instance_id']}/segments.json"
        sj = read_json(plans, canon) if canon else None
        if not sj:
            notes.append(f"GAP {u}: no canonical segmentation (no live CONTEXT chain, no DONE production PDF-SEGMENT)")
            continue
        notes.append(f"{u}: canonical segmentation {canon}")
        for s in sj.get("segments") or []:
            S = s["id"]
            owed.append((("PDF-SEG-CONTEXT", u, S, ""), canon))
            if any(f.get("lifecycle") in DONE for f in by_key.get(("PDF-SEG-CONTEXT", u, S, ""), [])):
                owed.append((("PDF-SEG-DRAFT", u, S, ""), "context DONE"))
            drafts = [f for f in by_key.get(("PDF-SEG-DRAFT", u, S, ""), []) if f.get("lifecycle") in DONE]
            if drafts:
                owed.append((("PDF-SEG-IMAGE", u, S, ""), "draft DONE"))
                d = sorted(drafts, key=lambda f: (f.get("run_kind") != "production", f.get("side") != "ravi"))[0]
                dj = read_json(plans, f"plans/job_instances/{d['instance_id']}/draft.json") or {}
                for p in dj.get("panels") or []:
                    pid = p.get("panel_id") or p.get("id")
                    if pid: owed.append((("PDF-PANEL-IMAGE", u, S, pid), f"draft {d['instance_id']}"))
    rows = []
    for k, why in owed:
        cov = by_key.get(k, [])
        prod = [f for f in cov if f.get("run_kind") == "production"]
        held = not cov and (k[0] in holds or "__broken__" in holds)
        rows.append({"type": k[0], "unit": k[1], "segment": k[2], "panel": k[3], "why": why,
                     "instances": [{"id": f["instance_id"], "side": f.get("side") or "?", "run_kind": f.get("run_kind") or "test",
                                    "lifecycle": f.get("lifecycle")} for f in cov],
                     "minted": bool(cov), "done": any(f.get("lifecycle") in DONE for f in cov),
                     "dup": len(prod) > 1, "held": held,
                     "gap_kind": HELD_LABEL if held else ("gap" if not cov else None)})
    if "__broken__" in holds: notes.append(f"production_holds.json unreadable, fail closed: {holds['__broken__']}")
    summ = {}
    for t in GRAD:
        r = [x for x in rows if x["type"] == t]
        sides = Counter(i["side"] for x in r for i in x["instances"] if i["run_kind"] == "production")
        summ[t] = {"owed": len(r), "minted": sum(x["minted"] for x in r), "done": sum(x["done"] for x in r),
                   "gaps": sum(not x["minted"] and not x["held"] for x in r),
                   "held_gaps": sum(x["held"] for x in r), "dups": sum(x["dup"] for x in r),
                   "prod_by_side": dict(sides)}
    return {"summary": summ, "rows": rows, "notes": notes,
            "holds": sorted(t for t in holds if t != "__broken__")}

def render(res, now):
    out = [f"# GRADUATED COVERAGE — generated {now} by core/jobs/coverage.py (do not hand-edit)", "",
           "Hadi 2026-12-16 12:29 (D28): every graduated type's production minted once across both sides, never duplicated; either side claims.",
           "Owed grows from DONE inputs only. dup = >1 live production instance on one unit of work.",
           f"Production holds (job_types/_plan_jobs/production_holds.json): {', '.join(res.get('holds') or []) or 'none'} — "
           f"unminted work of a held type is {HELD_LABEL}, not a plain gap; do not mint it until the hold releases.", "",
           "| type | owed | minted | done | gaps | held gaps | dups | production by side |", "|---|---|---|---|---|---|---|---|"]
    for t, s in res["summary"].items():
        out.append(f"| {t} | {s['owed']} | {s['minted']} | {s['done']} | {s['gaps']} | {s.get('held_gaps', 0)} | {s['dups']} | "
                   + ", ".join(f"{k} {v}" for k, v in sorted(s["prod_by_side"].items())) + " |")
    out += ["", "## Notes"] + [f"- {n}" for n in res["notes"]]
    gaps = [r for r in res["rows"] if not r["minted"] and not r.get("held")]
    out += ["", f"## Gaps ({len(gaps)})"] + [f"- {r['type']} {r['unit']} {r['segment']}{r['panel']} ({r['why']})" for r in gaps]
    held = [r for r in res["rows"] if r.get("held")]
    out += ["", f"## {HELD_LABEL} ({len(held)})"] + [
        f"- {r['type']} {r['unit']} {r['segment']}{r['panel']} ({r['why']}) — {HELD_LABEL}" for r in held]
    dups = [r for r in res["rows"] if r["dup"]]
    out += ["", f"## Duplicates ({len(dups)})"] + [
        f"- {r['type']} {r['unit']} {r['segment']}{r['panel']}: " + ", ".join(f"{i['id']} ({i['side']}, {i['lifecycle']})" for i in r["instances"] if i["run_kind"] == "production")
        for r in dups]
    return "\n".join(out) + "\n"

def main():
    if "--selftest" in sys.argv: return selftest()
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    res = compute(load())
    if "--json" in sys.argv: print(json.dumps(res["summary"], indent=1))
    md = render(res, now)
    if "--write" in sys.argv:
        open(os.path.join(PLANS, "plan", "GRADUATED_COVERAGE.md"), "w").write(md)
        json.dump({"generated": now, **res}, open(os.path.join(PLANS, "plan", "coverage.json"), "w"), indent=1)
        print("wrote plan/GRADUATED_COVERAGE.md + plan/coverage.json")
    else: print(md)

def selftest():
    """planted: one duplicate (two live production SEG-IMAGE on one segment) and one unminted gap (panel P2) both flagged;
    with PDF-PANEL-IMAGE under a production hold, that same P2 is owed-after-calibration, not a plain gap."""
    import tempfile, shutil
    d = tempfile.mkdtemp(); pl = os.path.join(d, "plans"); ji = os.path.join(pl, "job_instances")
    ok = 0
    try:
        os.makedirs(os.path.join(ji, "SEGX")); os.makedirs(os.path.join(ji, "DRX"))
        json.dump({"unit": "unit-06", "segments": [{"id": "S1", "panels": [{"id": "P1"}, {"id": "P2"}]}]}, open(os.path.join(ji, "SEGX", "segments.json"), "w"))
        json.dump({"panels": [{"panel_id": "P1"}, {"panel_id": "P2"}]}, open(os.path.join(ji, "DRX", "draft.json"), "w"))
        def w(iid, t, lc, side, rk, seg="", src=None):
            src = src or []
            y = (f"---\ninstance_id: {iid}\ntype_id: {t}\nlifecycle: {lc}\nside: {side}\nrun_kind: {rk}\n"
                 f"scope:\n  unit: unit-06\n  segment: '{seg}'\nsource:\n" + "".join(f"- path: {s}\n" for s in src) + "---\nbody\n")
            if not src: y = y.replace("source:\n", "source: []\n")
            open(os.path.join(ji, iid + ".md"), "w").write(y)
        w("SEGX", "PDF-SEGMENT", "DONE", "ravi", "production")
        w("CTX-U6S1", "PDF-SEG-CONTEXT", "DONE", "ravi", "production", "S1", ["plans/job_instances/SEGX/segments.json"])
        w("DRX", "PDF-SEG-DRAFT", "DONE", "ravi", "production", "S1")
        w("PI-U6S1P1-ravi", "PDF-PANEL-IMAGE", "DONE", "ravi", "production", "S1")
        w("SI-U6S1-ravi", "PDF-SEG-IMAGE", "CLAIMABLE", "ravi", "production", "S1")
        w("SI-U6S1-noema", "PDF-SEG-IMAGE", "CLAIMABLE", "noema", "production", "S1")
        w("SI-U6S1-old", "PDF-SEG-IMAGE", "INVALIDATED", "ravi", "production", "S1")   # dead: never a dup
        res = compute(load(pl), pl)
        rows = {(r["type"], r["unit"], r["segment"], r["panel"]): r for r in res["rows"]}
        assert rows[("PDF-SEG-IMAGE", "unit-06", "S1", "")]["dup"] is True; ok += 1
        assert rows[("PDF-PANEL-IMAGE", "unit-06", "S1", "P2")]["minted"] is False; ok += 1
        assert rows[("PDF-PANEL-IMAGE", "unit-06", "S1", "P1")]["minted"] is True and not rows[("PDF-PANEL-IMAGE", "unit-06", "S1", "P1")]["dup"]; ok += 1
        assert res["summary"]["PDF-SEG-IMAGE"]["dups"] == 1 and res["summary"]["PDF-PANEL-IMAGE"]["gaps"] == 1; ok += 1
        assert rows[("PDF-SEGMENT", "unit-07", "", "")]["minted"] is False; ok += 1   # unit with nothing = gap
        # planted hold: PANEL-IMAGE P2 stops being a plain gap, SEGMENT unit-07 stays one
        hd = os.path.join(pl, "job_types", "_plan_jobs"); os.makedirs(hd)
        json.dump({"holds": [{"type": "PDF-PANEL-IMAGE", "status": "active", "reason": "calibration"}]},
                  open(os.path.join(hd, "production_holds.json"), "w"))
        res2 = compute(load(pl), pl)
        rows2 = {(r["type"], r["unit"], r["segment"], r["panel"]): r for r in res2["rows"]}
        p2 = rows2[("PDF-PANEL-IMAGE", "unit-06", "S1", "P2")]
        assert p2["held"] is True and p2["gap_kind"] == HELD_LABEL; ok += 1
        assert res2["summary"]["PDF-PANEL-IMAGE"]["gaps"] == 0 and res2["summary"]["PDF-PANEL-IMAGE"]["held_gaps"] == 1; ok += 1
        md = render(res2, "T")
        assert f"## {HELD_LABEL} (1)" in md and "PDF-PANEL-IMAGE unit-06 S1P2" in md.split(f"## {HELD_LABEL} (1)")[-1].split("## Duplicates")[0]; ok += 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f"selftest PASS {ok}/8")

if __name__ == "__main__":
    main()
