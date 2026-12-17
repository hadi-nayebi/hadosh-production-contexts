#!/usr/bin/env python3
"""review_agreement.py — does the side-chat review catch what the cross-review catches? (DRAFT, read-only)

Why (Hadi 2026-12-16 20:19): there are two mint lines. Production mints (graduated
types) are reviewed by the side chat ONLY. Test mints (graduation runs) get two
reviews: the run's own side chat, then the other lead/team reviews the whole session,
including the side chat's review. Graduation therefore proves two things: the job
works, and its side-chat review is real (catches what the leads catch) and not
paperwork, because after graduation the side chat is the only reviewer left.

This tool measures the second thing. For every TEST instance (not -PROD, not pool,
run_kind != production) it pairs:
  side-chat review = own side's lane agent: `side_review:` front matter
                     (core/jobs/side_review.py), or an own-side `review:` by a lane
                     agent, or a resp file hq/lane_tldr/<Lane>/*-resp.md whose
                     `picked:` is the instance and whose lane is on the instance's side
  cross-review     = `review:` whose reviewer's first token is the OTHER side
                     (same rule as side_review.is_cross / star_ledger.review_ok)
and reports own verdict, cross verdict, agree/disagree; for disagreements, which
finding phrases the cross-review raised that the side-chat text never mentions
(word overlap: miss / unsure / mentioned).

It changes nothing: no gate, star rule, type or cron. Glossary: C276 side-chat agent,
C278 cross-lead review, C407 OPS-LANE-RESPOND (proposed NEW: side-chat review
effectiveness).

  python3 core/jobs/review_agreement.py [--md plan/REVIEW_AGREEMENT.md]
  python3 core/jobs/review_agreement.py --selftest
"""
import os, re, sys, glob, argparse, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))

SIDES = ("ravi", "noema")
# Both leads' side-chat lanes write hq/lane_tldr/<Lane>/ in this repo.
# Ravi: Context/TestB/Production. Noema: Execute/Forward/Reviews/Learning
# (queueR321 fix: Noema lanes were coded as Ravi's, so every Noema side
# review was invisible and per-side paired read noema 0 — lane ownership is
# a fact about the studio, not about whose VM wrote the file).
RAVI_LANES = {"context", "testb", "production"}
NOEMA_LANES = {"execute", "forward", "reviews", "learning"}
STOP = set("""about above after again against because before being below between could
during every from have having into itself more most other ought same should some such
than that their them then there these they this those through under until very what
when where which while with would your yours check checks passed review reviewed
verdict accept accepted evidence instance yes none done line lines file files output
runs run""".split())

def lane_side(by):
    t = re.split(r"[-_ ]", (by or "").strip().lower())[0]
    if t in SIDES: return t, False
    if t in RAVI_LANES: return "ravi", True
    if t in NOEMA_LANES: return "noema", True
    return "", False

def _tok(v):
    return v.strip().lower() if isinstance(v, str) else ""

def inst_side(fm):
    s = _tok(fm.get("side"))
    if s in SIDES or s == "pool": return s
    iid = fm.get("instance_id", "")
    m = re.search(r"-(ravi|noema)(-|$)", iid if isinstance(iid, str) else "")
    return m.group(1) if m else ""

def is_test(fm):
    iid = fm.get("instance_id", "")
    iid = iid if isinstance(iid, str) else ""
    # run_kind normalised: "Production"/" production " is production, never a
    # test round polluting the agreement measure [agreement-run-kind-case];
    # a non-string run_kind/side must not crash the measure either.
    return _tok(fm.get("run_kind") or "test") != "production" and "-PROD" not in iid and inst_side(fm) in SIDES

def norm_verdict(v):
    v = str(v or "").strip().lower()
    if v in ("yes", "pass", "accept", "accepted", "true"): return "yes"
    if v in ("no", "fail", "reject", "rejected", "false"): return "no"
    return ""

def words(text):
    return {w for w in re.findall(r"[a-z][a-z0-9_]{4,}", (text or "").lower()) if w not in STOP}

def findings(text):
    """Finding phrases of a review text: split on ; . | newlines and F<n>: markers."""
    parts = re.split(r"[;\n|]|(?<=[a-z0-9\)])\. |\bF\d+[:)]", text or "")
    return [p.strip() for p in parts if len(words(p)) >= 2]

def miss_class(finding, side_text):
    fw = words(finding); sw = words(side_text)
    if not fw: return "unsure"
    share = len(fw & sw) / len(fw)
    return "mentioned" if share >= 0.5 else ("unsure" if share >= 0.2 else "miss")

def parse_resp(path):
    try: t = open(path, encoding="utf-8", errors="replace").read()
    except OSError: return None
    m = re.search(r"^picked:\s*([A-Za-z0-9_.\-]+)", t, re.M)
    if not m or m.group(1).lower() == "none": return None
    d = re.search(r"^decision:\s*(\S+)", t, re.M)
    lane = os.path.basename(os.path.dirname(path))
    return {"iid": m.group(1), "lane": lane, "verdict": norm_verdict(d.group(1) if d else ""),
            "text": t, "src": os.path.relpath(path, PLANS)}

def collect(fms, resps):
    """fms: list of instance front matter dicts; resps: list of parse_resp dicts."""
    by_iid = collections.defaultdict(list)
    for r in resps:
        if r: by_iid[r["iid"]].append(r)
    rows = []
    for fm in fms:
        if not isinstance(fm, dict) or not is_test(fm): continue
        iid = fm.get("instance_id", ""); side = inst_side(fm)
        own = None; cross = None
        sr = fm.get("side_review") or {}
        if sr:
            s, lane = lane_side(sr.get("by"))
            if s == side and lane:
                own = {"by": sr.get("by"), "verdict": norm_verdict(sr.get("verdict")), "text": str(sr.get("evidence", "")), "src": "side_review"}
        rv = fm.get("review") or {}
        if rv:
            s, lane = lane_side(rv.get("by"))
            rec = {"by": rv.get("by"), "verdict": norm_verdict(rv.get("verdict")), "text": str(rv.get("evidence", "")), "src": "review"}
            if s in SIDES and s != side: cross = rec
            elif s == side and lane and not own: own = rec
        for r in sorted(by_iid.get(iid, []), key=lambda r: r["src"]):
            s, _ = lane_side(r["lane"])
            if s == side and r["verdict"]:
                if own is None or own["src"] != "side_review": own = {"by": r["lane"] + "-agent", "verdict": r["verdict"], "text": r["text"], "src": r["src"]}
                else: own["text"] += "\n" + r["text"]
        if not own and not cross: continue
        row = {"iid": iid, "type": fm.get("type_id") or iid.split("-U")[0], "side": side,
               "lane": (re.split(r"[-_ ]", own["by"])[0] if own else "-"),
               "own": own["verdict"] if own else "", "cross": cross["verdict"] if cross else "",
               "own_src": own["src"] if own else "", "cross_by": cross["by"] if cross else ""}
        if own and cross and own["verdict"] and cross["verdict"]:
            row["agree"] = own["verdict"] == cross["verdict"]
            row["missed"] = []
            if not row["agree"] or cross["verdict"] == "no":
                for f in findings(cross["text"]):
                    c = miss_class(f, own["text"])
                    if c != "mentioned": row["missed"].append((c, f[:160]))
        rows.append(row)
    return rows

def table(rows, key):
    agg = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: r[key]):
        a = agg.setdefault(r[key], collections.Counter())
        if "agree" in r:
            a["paired"] += 1; a["agree"] += r["agree"]
            a["miss"] += any(c == "miss" for c, _ in r["missed"]) and not r["agree"]
            a["unsure"] += any(c == "unsure" for c, _ in r["missed"]) and not r["agree"]
        elif r["own"] and not r["cross"]: a["side_only"] += 1
        elif r["cross"] and not r["own"]: a["cross_only"] += 1
        else: a["no_verdict"] += 1
    return agg

def render(rows):
    out = ["# REVIEW_AGREEMENT — side-chat review vs cross-review on test runs (DRAFT)", "",
           "Generated by `core/jobs/review_agreement.py` (read-only). Hadi 2026-12-16 20:19: graduation proves the side-chat",
           "review is real, because after graduation it is the only review. Glossary C276 / C278 / C407; proposed NEW: side-chat review effectiveness.", ""]
    tot = table(rows, "side").values(); T = collections.Counter()
    for a in tot: T.update(a)
    pct = (100 * T["agree"] / T["paired"]) if T["paired"] else 0
    out += [f"**Headline:** paired {T['paired']} · agreement {pct:.0f}% · side-chat misses {T['miss']} (unsure {T['unsure']}) · "
            f"side review without cross {T['side_only']} · cross without side review {T['cross_only']}", ""]
    for key, title in (("type", "Per type"), ("lane", "Per side-chat lane (own-side reviewer)"), ("side", "Per side")):
        out += [f"## {title}", "", f"| {key} | paired | agree % | misses | unsure | side-only | cross-only |", "|---|---|---|---|---|---|---|"]
        for k, a in table(rows, key).items():
            p = f"{100*a['agree']/a['paired']:.0f}" if a["paired"] else "-"
            out.append(f"| {k} | {a['paired']} | {p} | {a['miss']} | {a['unsure']} | {a['side_only']} | {a['cross_only']} |")
        out.append("")
    dis = [r for r in rows if r.get("agree") is False]
    out += ["## Disagreements (own vs cross) and what the side chat did not mention", ""]
    if not dis: out.append("none")
    for r in dis:
        out.append(f"- `{r['iid']}` own {r['own']} ({r['lane']}, {r['own_src']}) vs cross {r['cross']} ({r['cross_by']})")
        for c, f in r["missed"][:4]: out.append(f"  - {c}: {f}")
    out += ["", "## Caveats", "",
            "- Both leads' lane resp files are in this tree (Ravi Context/TestB/Production; Noema Execute/Forward/Reviews/Learning). 'Cross-only' rows are uninstrumented (no own-side record found), not proven misses.",
            "- Miss detection is word overlap (>=50% mentioned, 20-50% unsure, <20% miss); read the evidence before calling a miss real.",
            "- Before MAIN-1950r (2026-12-16 ~20:06 EST) test runs had no side-review stamp; resp files are the only own-side record for older runs.", ""]
    return "\n".join(out)

def read_fm(path):
    """Own front-matter reader: stays read-only and independent of jobs.py (which other
    streams edit live)."""
    import yaml
    t = open(path, encoding="utf-8", errors="replace").read()
    if not t.startswith("---"): return None
    end = t.find("\n---", 3)
    if end < 0: return None
    try: return yaml.safe_load(t[3:end])
    except Exception: return None

def load():
    fms = []
    for p in glob.glob(os.path.join(PLANS, "job_instances", "*.md")):
        fm = read_fm(p)
        if isinstance(fm, dict): fms.append(fm)
    resps = [parse_resp(p) for p in (glob.glob(os.path.join(PLANS, "hq", "lane_tldr", "*", "*-resp.md")) + glob.glob(os.path.join(PLANS, "hq", "lane_wakeup", "*", "*-resp.md")))]
    return fms, resps

def selftest():
    ok = 0
    fms = [
      {"instance_id": "T-U1-ravi-R1", "type_id": "T", "side": "ravi", "run_kind": "test",
       "side_review": {"by": "Context-agent", "verdict": "yes", "evidence": "checks rerun pass, panel composition matches reference"},
       "review": {"by": "noema-queueR1", "verdict": "yes", "evidence": "pass"}},                      # agree
      {"instance_id": "T-U2-ravi-R1", "type_id": "T", "side": "ravi", "run_kind": "test",
       "side_review": {"by": "TestB-agent", "verdict": "yes", "evidence": "deliverable checks exit 0"},
       "review": {"by": "noema-x", "verdict": "no", "evidence": "baked background halo around labels; typed captions instead of balloons"}},  # disagree + miss
      {"instance_id": "T-U3-ravi-R1", "type_id": "T", "side": "ravi", "run_kind": "test",
       "side_review": {"by": "Context-agent", "verdict": "yes", "evidence": "ok"}},                    # side only
      {"instance_id": "T-U3-noema-R1", "type_id": "T", "side": "noema", "run_kind": "test",
       "review": {"by": "ravi-main", "verdict": "yes", "evidence": "ok"}},                             # cross only
      {"instance_id": "T-U4-ravi-PROD", "type_id": "T", "side": "ravi", "run_kind": "production",
       "review": {"by": "Production-agent", "verdict": "yes", "evidence": "ok"}},                      # excluded
      {"instance_id": "T-U5-ravi-R1", "type_id": "T", "side": "ravi", "run_kind": "test",
       "review": {"by": "noema-y", "verdict": "no", "evidence": "seam visible between panel halves"}},  # resp-based own review, mentions finding
    ]
    resps = [{"iid": "T-U5-ravi-R1", "lane": "TestB", "verdict": "yes", "text": "review: seam visible between panel halves noted, minor", "src": "x"}]
    rows = {r["iid"]: r for r in collect(fms, resps)}
    assert rows["T-U1-ravi-R1"]["agree"] is True; ok += 1
    assert rows["T-U2-ravi-R1"]["agree"] is False and any(c == "miss" for c, _ in rows["T-U2-ravi-R1"]["missed"]); ok += 1
    assert "agree" not in rows["T-U3-ravi-R1"] and rows["T-U3-ravi-R1"]["own"] == "yes"; ok += 1
    assert "agree" not in rows["T-U3-noema-R1"] and rows["T-U3-noema-R1"]["cross"] == "yes"; ok += 1
    assert "T-U4-ravi-PROD" not in rows; ok += 1
    r5 = rows["T-U5-ravi-R1"]; assert r5["agree"] is False and r5["missed"] == [] and r5["lane"] == "TestB"; ok += 1
    agg = table(list(rows.values()), "side")
    assert agg["ravi"]["paired"] == 3 and agg["ravi"]["agree"] == 1 and agg["ravi"]["miss"] == 1 and agg["ravi"]["side_only"] == 1; ok += 1
    assert agg["noema"]["cross_only"] == 1; ok += 1
    assert lane_side("Context-agent") == ("ravi", True) and lane_side("noema-queueR262")[0] == "noema" and lane_side("main")[0] == ""; ok += 1
    assert lane_side("Execute-agent") == ("noema", True) and lane_side("Forward") == ("noema", True) and lane_side("Reviews-agent") == ("noema", True) and lane_side("Learning-agent") == ("noema", True); ok += 1
    rows9 = {r["iid"]: r for r in collect(
      [{"instance_id": "T-U9-noema-R1", "type_id": "T", "side": "noema", "run_kind": "test",
        "review": {"by": "ravi-main", "verdict": "yes", "evidence": "ok"}}],
      [{"iid": "T-U9-noema-R1", "lane": "Execute", "verdict": "yes", "text": "accept", "src": "x"}])}
    assert rows9["T-U9-noema-R1"]["agree"] is True and rows9["T-U9-noema-R1"]["lane"] == "Execute"; ok += 1
    md = render(list(rows.values())); assert "Headline" in md and "T-U2-ravi-R1" in md; ok += 1
    prod = {"instance_id": "T-U6-ravi-R1", "type_id": "T", "side": "ravi", "run_kind": "Production",
            "side_review": {"by": "Context-agent", "verdict": "yes", "evidence": "ok"},
            "review": {"by": "noema-x", "verdict": "yes", "evidence": "ok"}}
    assert not is_test(prod) and collect([prod], []) == []; ok += 1
    assert collect([dict(prod, run_kind="test", side=["ravi"])], [])[0]["agree"] is True; ok += 1
    print(f"review_agreement selftest {ok}/{ok} PASS")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--selftest", action="store_true"); ap.add_argument("--md")
    a = ap.parse_args()
    if a.selftest: selftest(); sys.exit(0)
    fms, resps = load(); rows = collect(fms, resps); md = render(rows)
    dec = collections.Counter((re.search(r"^decision:\s*(\S+)", r["text"], re.M) or [None, "none"])[1] for r in resps if r)
    md += ("\n- Side-chat resp decisions across all %d resp files: %s. reject = %d: if 0, the side chat has never rejected a run,"
           " so high agreement is not yet evidence it would catch a bad one; a planted-bad test run is the missing proof.\n"
           % (sum(dec.values()), ", ".join(f"{k} {v}" for k, v in dec.most_common()), dec.get("reject", 0)))
    if a.md:
        open(os.path.join(PLANS, a.md) if not os.path.isabs(a.md) else a.md, "w").write(md + "\n")
    print(md)
