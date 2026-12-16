#!/usr/bin/env python3
"""layer_ledger.py — which jigsaw layer each test-run finding lands on, run by run (Hadi 2026-12-16 00:09:
front matter, instructions, TLDR jobs… each layer should improve individually; the test runs are the experience data
that steer it). Every finding in a lane TLDR/response carries one tag [L:<layer>]; this counts them per layer per run,
so we can see which layer keeps producing findings (improve it next) and which has gone quiet (mature).

Layers (fixed list; an unknown tag refuses so the list stays the vocabulary):
  fm       atomic type front matter (fields, fills, deliverable check commands, standards_groups)
  body     atomic type body steps
  check    a proof script a deliverable calls (pdf_segment_check.py, pdf_checks.py…)
  tldr     OPS-LANE-TLDR (worker type)          respond  OPS-LANE-RESPOND (side-chat agent type)
  cron     the side chat's cron body            picker   lane_wake.py (filter, skip, injection)
  engine   jobs.py / jobcommit / commit_check   mint     what the lead minted (instance fill, side, priority)
  input    the real input itself (transcript, compartment) — not an instruction fault
  claim    claim visibility/race (claim commit landing before work; r-1034 duplicate-claim findings carried [L:claim] and the ledger refused its own vocabulary, queueR277)
Usage: layer_ledger.py [--dir plans/hq/lane_tldr] [--backfill plans/hq/lane_tldr/LAYER_BACKFILL.json] | --selftest"""
import re, sys, json, glob, os, collections
BACKFILL = {"20261215-2310": ["engine", "mint"], "20261215-2320": ["picker", "picker"],
            "20261215-2330": ["picker", "fm", "picker"], "20261215-2340": ["picker", "cron"],
            "20261215-2350": ["check", "engine", "input"]}  # pairs before [L:] tags existed, tagged by Ravi from their findings
LAYERS = ["fm", "body", "check", "tldr", "respond", "cron", "picker", "engine", "mint", "input", "claim"]
TAG = re.compile(r"\[L:([a-z]+)\]")

def tags(text):
    out = TAG.findall(text)
    bad = [t for t in out if t not in LAYERS]
    if bad: raise SystemExit(f"layer_ledger: unknown layer tag(s) {bad}; allowed {LAYERS}")
    return out

def ledger(files, backfill):
    runs = collections.OrderedDict()
    for stem, ls in sorted(backfill.items()): runs[stem] = collections.Counter(ls)
    for f in sorted(files):
        stem = re.sub(r"(-resp)?\.md$", "", os.path.basename(f))
        if stem in backfill: continue
        runs.setdefault(stem, collections.Counter()).update(tags(open(f, errors="replace").read()))
    return runs

def show(runs):
    tot = collections.Counter(); [tot.update(c) for c in runs.values()]
    print("run            " + " ".join(f"{l:>7}" for l in LAYERS))
    for s, c in runs.items(): print(f"{s:<15}" + " ".join(f"{c.get(l,0) or '.':>7}" for l in LAYERS))
    print("total          " + " ".join(f"{tot.get(l,0):>7}" for l in LAYERS))
    last = list(runs.values())[-3:]; recent = collections.Counter(); [recent.update(c) for c in last]
    hot = [l for l, _ in recent.most_common() if l != "input"][:2]
    print("improve next (most findings, last 3 runs):", ", ".join(hot) or "none — all quiet")

def selftest():
    import tempfile; d = tempfile.mkdtemp(); ok = 0
    open(f"{d}/20990101-0010.md", "w").write("findings: F1 x [L:picker]; F2 y [L:check]"); open(f"{d}/20990101-0010-resp.md", "w").write("routed F1 [L:picker]")
    r = ledger(glob.glob(f"{d}/*.md"), {}); assert r["20990101-0010"] == {"picker": 2, "check": 1}; ok += 1   # TLDR + resp merge per run
    r = ledger(glob.glob(f"{d}/*.md"), {"20990101-0000": ["mint"]}); assert list(r)[0] == "20990101-0000"; ok += 1  # backfill ordered first
    open(f"{d}/20990101-0020.md", "w").write("[L:banana]")
    try: ledger(glob.glob(f"{d}/*.md"), {}); raise AssertionError("unknown tag passed")
    except SystemExit: ok += 1                                                                                  # unknown layer refuses
    open(f"{d}/20990101-0030.md", "w").write("[L:claim]")
    r = ledger([f"{d}/20990101-0030.md"], {}); assert r["20990101-0030"] == {"claim": 1}; ok += 1  # r-1034 tag counted, not refused
    print(f"layer_ledger selftest PASS {ok}/4")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit()
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
    d = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else "plans/hq/lane_tldr"
    bf = sys.argv[sys.argv.index("--backfill") + 1] if "--backfill" in sys.argv else f"{d}/LAYER_BACKFILL.json"
    back = json.load(open(bf)) if os.path.exists(bf) else BACKFILL
    show(ledger([f for f in glob.glob(f"{d}/*/*.md") if re.search(r"\d{8}-\d{4}(-resp)?\.md$", f)], back))
