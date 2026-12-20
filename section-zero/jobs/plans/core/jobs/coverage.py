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
  PDF-ASSEMBLE     1 per unit whose every segment's SEG-IMAGE is DONE
  ASSET-PLAN       1 per unit whose STAMPS.md carries a STAMP or FINAL verdict row
                   (n-2249: owed was '?' with no rule; stamped U1-U5 plans DONE on sha
                   means owed 5, gaps 0 — unknown is not a gap, and a newly stamped
                   unit with no plan must flag)
                   (merged with Noema n-2262 rule: context/units/<unit>/STAMPS.md, the type's
                   ready_when; a DONE plan on that sha covers it, test or production)
Graduated types come from the star ledger (job_types/_plan_jobs/star_ledger.json, the same
source pipeline.py/lane_wake.py read), never a hardcoded list: a type that graduates appears
here on the next run. Ledger unreadable/empty -> fallback to the known chain types, noted.
A graduated type with no owed rule below is listed with owed '?' + a NO OWED RULE note
(coverage unknown), never a silent zero.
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
# Types this module knows how to derive owed work for, in chain order. NOT the graduated
# list (that is the star ledger's, see graduated_types); also the fallback when the ledger
# cannot be read, so a broken ledger degrades to the known chain instead of to nothing.
CHAIN = ["PDF-SEGMENT", "PDF-SEG-CONTEXT", "PDF-SEG-DRAFT", "PDF-PANEL-IMAGE", "PDF-SEG-IMAGE",
         "PDF-ASSEMBLE", "ASSET-PLAN"]
# MAIN-1945p: types with an owed rule that are NOT in the fallback chain (testing types whose
# production is pre-minted HELD; the rule is dormant until the ledger graduates them, because
# owe() counts graduated types only). Never part of the unreadable-ledger fallback.
RULED = CHAIN + ["ASSET-ADOPT", "PDF-FRESH-CHECK"]
LEDGER_REL = os.path.join("job_types", "_plan_jobs", "star_ledger.json")

def graduated_types(plans=PLANS):
    """([graduated types], source note) from the star ledger, chain order first, then
    ledger order for types outside the known chain. Unreadable/empty ledger -> CHAIN
    fallback with the reason in the note (fail visible, never silently empty)."""
    try:
        doc = json.load(open(os.path.join(plans, LEDGER_REL)))
        found = [j["type"] for j in doc.get("jobs") or []
                 if j.get("graduated") is True and isinstance(j.get("type"), str) and j["type"]]
    except Exception as e:
        return list(CHAIN), f"fallback: star ledger unreadable ({e}); known chain types"
    if not found:
        return list(CHAIN), "fallback: star ledger lists no graduated types; known chain types"
    ordered = [t for t in CHAIN if t in found] + [t for t in dict.fromkeys(found) if t not in CHAIN]
    return ordered, f"star ledger {LEDGER_REL}, {len(ordered)} graduated"
UNITS = [f"unit-{n:02d}" for n in range(6, 15)]   # Units 1-5 approved 100% (STAMPS), never rebuilt
DEAD = {"INVALIDATED", "REJECTED", "CANCELLED"}
DONE = {"DONE", "LANDED", "CONDENSED"}

_FM_KEYS = ("type_id", "instance_id", "lifecycle", "run_kind", "side")
def fm_of(path):
    """Only the fields load/compute/key_of/srcs read (type_id, instance_id,
    lifecycle, run_kind, side, scope{unit,segment,panel}, source[].path).

    TLDR-1932b: yaml.safe_load (pure Python) on every instance front matter
    cost ~50 ms/file x 1291 files, so hourly_rates' live-coverage path
    (coverage.json >30m stale, production done 0) blew past 60s with no
    output. Line-scan the front matter for the needed fields instead;
    odd shapes (inline scope/source dicts, escapes) fall back to YAML
    (CSafeLoader when present, same result as safe_load)."""
    t = open(path, encoding="utf-8", errors="replace").read()
    _e = t.find("\n---\n", 4) if t.startswith("---\n") else -1
    if _e < 0: return {}
    fm = t[4:_e]
    if re.search(r"^(?:scope|source):[^\S\n]*[\[{]", fm, re.M):
        import yaml
        try: return yaml.load(fm, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
        except Exception: return {}
    out, scope, srcs_list, block = {}, {}, [], None
    for line in fm.splitlines():
        if line.startswith("- ") or line.startswith("  "):
            if block == "scope" and line.startswith("  "):
                k, sep, v = line[2:].partition(":")
                if sep and k.strip() in ("unit", "segment", "panel"):
                    scope[k.strip()] = v.strip().strip("'\"")
            elif block == "source":
                s = line[2:] if line.startswith("- ") else line[2:]
                if s.startswith("{"):
                    import yaml
                    try: return yaml.load(fm, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
                    except Exception: return {}
                k, sep, v = s.partition(":")
                if sep and k.strip() == "path" and v.strip():
                    srcs_list.append({"path": v.strip().strip("'\"")})
            continue
        k, sep, v = line.partition(":")
        if not sep or not re.fullmatch(r"[A-Za-z0-9_-]+", k):
            block = None; continue
        block = k if k in ("scope", "source") else None
        if k in _FM_KEYS: out[k] = v.strip().strip("'\"")   # yaml duplicate keys: last wins
    out["scope"] = scope; out["source"] = srcs_list
    if any("\\" in str(v) for v in list(out.values()) + list(scope.values())
           + [s["path"] for s in srcs_list]):
        import yaml
        try: return yaml.load(fm, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
        except Exception: return {}
    return out

def norm_unit(u):
    if not u: return ""
    m = re.search(r"(\d+)", str(u)); return f"unit-{int(m.group(1)):02d}" if m else str(u)

def key_of(fm):
    t = fm.get("type_id"); s = fm.get("scope") or {}
    u = norm_unit(s.get("unit")); seg = s.get("segment") or ""
    iid = fm.get("instance_id", "")
    if not seg:
        m = re.search(r"-U\d+(S\d+)", iid); seg = m.group(1) if m else ""
    if t in ("PDF-SEGMENT", "PDF-ASSEMBLE", "ASSET-PLAN", "ASSET-ADOPT", "PDF-FRESH-CHECK"): return (t, u, "", "")
    if t == "PDF-PANEL-IMAGE":
        p = s.get("panel") or ""
        if not p:
            m = re.search(r"-U\d+S\d+(P\d+)", iid); p = m.group(1) if m else ""
        return (t, u, seg, p)
    return (t, u, seg, "")

def srcs(fm):
    return [x.get("path") for x in fm.get("source") or [] if isinstance(x, dict) and x.get("path")]

def load(plans=PLANS):
    # graduated types (ledger) plus the known chain: chain instances are the inputs owed
    # derivation reads (e.g. SEG-IMAGE DONE gates ASSEMBLE), graduated or not.
    wanted = set(graduated_types(plans)[0]) | set(RULED)
    out = []
    for p in glob.glob(os.path.join(plans, "job_instances", "*.md")):
        fm = fm_of(p)
        if fm.get("type_id") in wanted and fm.get("instance_id"): out.append(fm)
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
    grad, grad_src = graduated_types(plans)
    gradset = set(grad)
    holds = load_holds(plans)
    live = [f for f in insts if f.get("lifecycle") not in DEAD]
    by_key = defaultdict(list)
    for f in live: by_key[key_of(f)].append(f)
    owed = []                               # (key, reason)
    notes = [f"graduated types ({grad_src}): {', '.join(grad)}"]
    def owe(key, why):
        if key[0] in gradset: owed.append((key, why))
    for n in range(1, 15):
        u = f"unit-{n:02d}"
        stamps = os.path.join(plans, "context", "units", u, "STAMPS.md")
        try: txt = open(stamps, encoding="utf-8", errors="replace").read()
        except OSError: continue
        # verdict cell (Ravi n-2249) or a bare STAMP/FINAL line (Noema n-2262). Noema's
        # any-word-in-row form was not kept: feedback file names like PDF-FINAL would
        # owe a plan for an unstamped (HOLD) row.
        if re.search(r"\|\s*(STAMP|FINAL)\s*\|", txt) or re.search(r"(?m)^(STAMP|FINAL)\b", txt):
            owe(("ASSET-PLAN", u, "", ""), f"{u} STAMPS.md STAMP/FINAL verdict row")
            # MAIN-1945p: approved unit -> its approved assets adopted once (ASSET-ADOPT ready_when)
            owe(("ASSET-ADOPT", u, "", ""), f"{u} STAMPS.md STAMP/FINAL verdict row (adopt approved assets)")
    for u in UNITS:
        owe(("PDF-SEGMENT", u, "", ""), "unit")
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
            owe(("PDF-SEG-CONTEXT", u, S, ""), canon)
            if any(f.get("lifecycle") in DONE for f in by_key.get(("PDF-SEG-CONTEXT", u, S, ""), [])):
                owe(("PDF-SEG-DRAFT", u, S, ""), "context DONE")
            drafts = [f for f in by_key.get(("PDF-SEG-DRAFT", u, S, ""), []) if f.get("lifecycle") in DONE]
            if drafts:
                owe(("PDF-SEG-IMAGE", u, S, ""), "draft DONE")
                d = sorted(drafts, key=lambda f: (f.get("run_kind") != "production", f.get("side") != "ravi"))[0]
                dj = read_json(plans, f"plans/job_instances/{d['instance_id']}/draft.json") or {}
                for p in dj.get("panels") or []:
                    pid = p.get("panel_id") or p.get("id")
                    if pid: owe(("PDF-PANEL-IMAGE", u, S, pid), f"draft {d['instance_id']}")
        seg_ids = [x["id"] for x in sj.get("segments") or []]
        # MAIN-1945p: an assembled unit PDF (live DONE PDF-ASSEMBLE) owes one fresh score per unit
        if any(f.get("lifecycle") in DONE for f in by_key.get(("PDF-ASSEMBLE", u, "", ""), [])):
            owe(("PDF-FRESH-CHECK", u, "", ""), "DONE PDF-ASSEMBLE PDF")
        if seg_ids and all(any(f.get("lifecycle") in DONE for f in by_key.get(("PDF-SEG-IMAGE", u, S, ""), []))
                           for S in seg_ids):
            owe(("PDF-ASSEMBLE", u, "", ""), "every segment SEG-IMAGE DONE")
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
    for t in grad:
        if t not in RULED:
            notes.append(f"NO OWED RULE {t}: graduated (star ledger) but coverage.py cannot derive "
                         f"its owed work yet; owed unknown, not zero — add a rule to CHAIN/compute")
    summ = {}
    for t in grad:
        r = [x for x in rows if x["type"] == t]
        sides = Counter(i["side"] for x in r for i in x["instances"] if i["run_kind"] == "production")
        summ[t] = {"owed": len(r), "owed_rule": t in RULED,
                   "minted": sum(x["minted"] for x in r), "done": sum(x["done"] for x in r),
                   "gaps": sum(not x["minted"] and not x["held"] for x in r),
                   "held_gaps": sum(x["held"] for x in r), "dups": sum(x["dup"] for x in r),
                   "prod_by_side": dict(sides)}
    return {"summary": summ, "rows": rows, "notes": notes, "graduated": grad,
            "graduated_source": grad_src,
            "holds": sorted(t for t in holds if t != "__broken__")}

def render(res, now):
    out = [f"# GRADUATED COVERAGE — generated {now} by core/jobs/coverage.py (do not hand-edit)", "",
           "Hadi 2026-12-16 12:29 (D28): every graduated type's production minted once across both sides, never duplicated; either side claims.",
           "Owed grows from DONE inputs only. dup = >1 live production instance on one unit of work.",
           f"Production holds (job_types/_plan_jobs/production_holds.json): {', '.join(res.get('holds') or []) or 'none'} — "
           f"unminted work of a held type is {HELD_LABEL}, not a plain gap; do not mint it until the hold releases.", "",
           "| type | owed | minted | done | gaps | held gaps | dups | production by side |", "|---|---|---|---|---|---|---|---|"]
    for t, s in res["summary"].items():
        out.append(f"| {t} | {s['owed'] if s.get('owed_rule', True) else '?'} | {s['minted']} | {s['done']} | {s['gaps']} | {s.get('held_gaps', 0)} | {s['dups']} | "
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

def _atomic(dest, text):
    # A-86: two overlapping open("w") writers left GRADUATED_COVERAGE.md with two headers
    # (22:35:18Z + 22:36:17Z); sibling temp + os.replace means a reader sees one whole file
    import tempfile
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dest), prefix=".coverage-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh: fh.write(text)
        os.replace(tmp, dest)
    except BaseException:
        try: os.unlink(tmp)
        except OSError: pass
        raise

def write_outputs(res, now, plans=None):
    """A-86: regenerate plan/GRADUATED_COVERAGE.md + plan/coverage.json atomically.
    pipeline.py calls this on every PIPELINE.md generation so the file never lags the live compute."""
    plans = plans or PLANS
    _atomic(os.path.join(plans, "plan", "GRADUATED_COVERAGE.md"), render(res, now))
    _atomic(os.path.join(plans, "plan", "coverage.json"), json.dumps({"generated": now, **res}, indent=1))

def main():
    if "--selftest" in sys.argv: return selftest()
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    res = compute(load())
    if "--json" in sys.argv: print(json.dumps(res["summary"], indent=1))
    md = render(res, now)
    if "--write" in sys.argv:
        write_outputs(res, now)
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
        w("SI-U6S1-ravi", "PDF-SEG-IMAGE", "DONE", "ravi", "production", "S1")
        w("SI-U6S1-noema", "PDF-SEG-IMAGE", "CLAIMABLE", "noema", "production", "S1")
        w("SI-U6S1-old", "PDF-SEG-IMAGE", "INVALIDATED", "ravi", "production", "S1")   # dead: never a dup
        w("ASM-U6-ravi", "PDF-ASSEMBLE", "DONE", "ravi", "test")   # unit-level; S1 SEG-IMAGE DONE -> owed
        res = compute(load(pl), pl)
        rows = {(r["type"], r["unit"], r["segment"], r["panel"]): r for r in res["rows"]}
        assert rows[("PDF-SEG-IMAGE", "unit-06", "S1", "")]["dup"] is True; ok += 1
        assert rows[("PDF-PANEL-IMAGE", "unit-06", "S1", "P2")]["minted"] is False; ok += 1
        assert rows[("PDF-PANEL-IMAGE", "unit-06", "S1", "P1")]["minted"] is True and not rows[("PDF-PANEL-IMAGE", "unit-06", "S1", "P1")]["dup"]; ok += 1
        assert res["summary"]["PDF-SEG-IMAGE"]["dups"] == 1 and res["summary"]["PDF-PANEL-IMAGE"]["gaps"] == 1; ok += 1
        assert rows[("PDF-SEGMENT", "unit-07", "", "")]["minted"] is False; ok += 1   # unit with nothing = gap
        # no star ledger in the temp tree: fallback chain must still include PDF-ASSEMBLE
        fb, fb_src = graduated_types(pl)
        assert "PDF-ASSEMBLE" in fb and fb_src.startswith("fallback"); ok += 1
        asm = rows[("PDF-ASSEMBLE", "unit-06", "", "")]
        assert asm["minted"] and asm["done"] and res["summary"]["PDF-ASSEMBLE"]["owed"] == 1; ok += 1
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
        # planted ledger: derivation, not hardcoding — a fake graduated type is picked up
        # (owed unknown, never silent zero) and a non-graduated chain type drops out
        w("FAKE-U6-ravi", "FAKE-GRAD", "DONE", "ravi", "production", "S1")
        json.dump({"jobs": [{"type": "PDF-ASSEMBLE", "graduated": True},
                            {"type": "FAKE-GRAD", "graduated": True},
                            {"type": "PDF-SEGMENT", "graduated": False}]},
                  open(os.path.join(hd, "star_ledger.json"), "w"))
        loaded = load(pl)
        assert any(f["type_id"] == "FAKE-GRAD" for f in loaded); ok += 1
        res3 = compute(loaded, pl)
        assert res3["graduated"] == ["PDF-ASSEMBLE", "FAKE-GRAD"] and "PDF-SEGMENT" not in res3["summary"]; ok += 1
        assert res3["summary"]["FAKE-GRAD"]["owed_rule"] is False and any("NO OWED RULE FAKE-GRAD" in n for n in res3["notes"]); ok += 1
        assert res3["summary"]["PDF-ASSEMBLE"]["owed"] == 1 and res3["summary"]["PDF-ASSEMBLE"]["done"] == 1; ok += 1
        assert "| FAKE-GRAD | ? |" in render(res3, "T"); ok += 1
        # planted ASSET-PLAN owed rule (n-2249): stamped unit with no plan is a
        # gap; stamped unit with a DONE plan is covered, owed known not '?'
        for uu in ("unit-06", "unit-07"):
            ud = os.path.join(pl, "context", "units", uu); os.makedirs(ud)
            open(os.path.join(ud, "STAMPS.md"), "w").write(
                "| sha256 | stage | score | verdict |\n| abc | 100 | 100 | FINAL |\n")
        w("AP-U7-ravi", "ASSET-PLAN", "DONE", "ravi", "test")
        # w() scopes unit-06; rewrite scope to unit-07 for the covered plant
        p7 = os.path.join(ji, "AP-U7-ravi.md")
        txt7 = open(p7).read().replace("unit-06", "unit-07")
        open(p7, "w").write(txt7)
        json.dump({"jobs": [{"type": "ASSET-PLAN", "graduated": True}]},
                  open(os.path.join(hd, "star_ledger.json"), "w"))
        res4 = compute(load(pl), pl)
        rows4 = {(r["type"], r["unit"]): r for r in res4["rows"]}
        assert rows4[("ASSET-PLAN", "unit-06")]["minted"] is False; ok += 1
        assert rows4[("ASSET-PLAN", "unit-07")]["done"] is True; ok += 1
        assert res4["summary"]["ASSET-PLAN"] == {"owed": 2, "owed_rule": True, "minted": 1,
               "done": 1, "gaps": 1, "held_gaps": 0, "dups": 0, "prod_by_side": {}}; ok += 1
        # Noema n-2262 plants (merged): third stamped unit (pipe row form) with no plan
        # adds a gap; its DONE plan covers it
        ud = os.path.join(pl, "context", "units", "unit-01"); os.makedirs(ud)
        open(os.path.join(ud, "STAMPS.md"), "w").write("| unit-01 | FINAL | abc123 |\n")
        res5 = compute(load(pl), pl)
        assert res5["summary"]["ASSET-PLAN"]["owed"] == 3 and res5["summary"]["ASSET-PLAN"]["gaps"] == 2; ok += 1
        open(os.path.join(ji, "AP-U1-ravi.md"), "w").write(
            "---\ninstance_id: AP-U1-ravi\ntype_id: ASSET-PLAN\nlifecycle: DONE\nside: ravi\n"
            "run_kind: test\nscope:\n  unit: unit-01\n  segment: ''\nsource: []\n---\nbody\n")
        res6 = compute(load(pl), pl)
        assert res6["summary"]["ASSET-PLAN"]["done"] == 2 and res6["summary"]["ASSET-PLAN"]["gaps"] == 1; ok += 1
        # planted HOLD row naming a PDF-FINAL feedback file owes nothing
        ud9 = os.path.join(pl, "context", "units", "unit-09"); os.makedirs(ud9)
        open(os.path.join(ud9, "STAMPS.md"), "w").write("| abc | 79 | 79 | HOLD | x | HADI_FEEDBACK_PDF-FINAL.md | t |\n")
        res7 = compute(load(pl), pl)
        assert res7["summary"]["ASSET-PLAN"]["owed"] == 3; ok += 1
        # MAIN-1945p plants: ADOPT/FRESH rules dormant while ungraduated; once graduated,
        # pre-minted HELD production counts as minted (never an owed-unminted gap)
        assert "ASSET-ADOPT" not in res7["summary"] and "PDF-FRESH-CHECK" not in res7["summary"]; ok += 1
        open(os.path.join(ji, "AD-U7-pool.md"), "w").write(
            "---\ninstance_id: AD-U7-pool\ntype_id: ASSET-ADOPT\nlifecycle: HELD\nside: pool\n"
            "run_kind: production\nrelease_when: graduated:ASSET-ADOPT\nscope:\n  unit: unit-07\n  segment: ''\nsource: []\n---\nbody\n")
        w("FR-U6-pool", "PDF-FRESH-CHECK", "HELD", "pool", "production")
        json.dump({"jobs": [{"type": t, "graduated": True} for t in ("ASSET-PLAN", "ASSET-ADOPT", "PDF-FRESH-CHECK")]},
                  open(os.path.join(hd, "star_ledger.json"), "w"))
        res8 = compute(load(pl), pl)
        ad, fr = res8["summary"]["ASSET-ADOPT"], res8["summary"]["PDF-FRESH-CHECK"]
        assert ad["owed_rule"] and ad["owed"] == 3 and ad["minted"] == 1 and ad["gaps"] == 2, ad; ok += 1   # held pre-mint = minted
        assert fr["owed_rule"] and fr["owed"] == 1 and fr["minted"] == 1 and fr["gaps"] == 0, fr; ok += 1   # ASM DONE owes one fresh score
        assert not any("NO OWED RULE" in n for n in res8["notes"]); ok += 1
        # A-86 plant: regenerating writes one header, the newer stamp wins, no temp files left beside it
        os.makedirs(os.path.join(pl, "plan"), exist_ok=True)
        write_outputs(res8, "2026-01-01T00:00:00Z", pl); write_outputs(res8, "2026-01-01T00:05:00Z", pl)
        _md = open(os.path.join(pl, "plan", "GRADUATED_COVERAGE.md")).read()
        assert _md.count("# GRADUATED COVERAGE") == 1 and "2026-01-01T00:05:00Z" in _md.splitlines()[0], _md[:200]
        assert json.load(open(os.path.join(pl, "plan", "coverage.json")))["generated"] == "2026-01-01T00:05:00Z"
        assert sorted(os.listdir(os.path.join(pl, "plan"))) == ["GRADUATED_COVERAGE.md", "coverage.json"]; ok += 1
        # TLDR-1932b plants: fast fm_of line scan == YAML on needed fields,
        # incl. quoted values, source path as second key, and inline scope
        # (YAML fallback). A nested decoy unit must not win over scope.unit.
        _fp = os.path.join(ji, "FAST.md")
        open(_fp, "w").write("---\ntype_id: PDF-SEGMENT\ninstance_id: FAST\nlifecycle: DONE\n"
            "run_kind: production\nside: 'ravi'\ninputs:\n  unit: unit-99\nscope:\n  unit: unit-06\n"
            "  segment: 'S1'\nsource:\n- sha: abc\n  path: plans/job_instances/SEGX/segments.json\n---\nbody\n")
        _fm = fm_of(_fp)
        assert _fm["side"] == "ravi" and key_of(_fm) == ("PDF-SEGMENT", "unit-06", "", ""), _fm
        assert srcs(_fm) == ["plans/job_instances/SEGX/segments.json"], _fm
        open(_fp, "w").write('---\ntype_id: PDF-SEGMENT\ninstance_id: FAST\nlifecycle: DONE\n'
            'run_kind: production\nside: ravi\nscope: {unit: "unit-07", segment: ""}\nsource: []\n---\nbody\n')
        assert key_of(fm_of(_fp)) == ("PDF-SEGMENT", "unit-07", "", ""), fm_of(_fp); ok += 1
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f"selftest PASS {ok}/27")

if __name__ == "__main__":
    main()
