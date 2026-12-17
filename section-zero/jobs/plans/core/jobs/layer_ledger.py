#!/usr/bin/env python3
"""layer_ledger.py — which jigsaw layer each test-run finding lands on, run by run (Hadi 2026-12-16 00:09:
front matter, instructions, TLDR jobs… each layer should improve individually; the test runs are the experience data
that steer it). Every finding in a lane TLDR/response carries one tag [L:<layer>]; this counts them per layer per run,
so we can see which layer keeps producing findings (improve it next) and which has gone quiet (mature).

Layers (fixed list; a known synonym normalizes via ALIASES, an unknown tag is counted on a warning line,
never a refusal — one bad tag must not blank the whole ledger, sprint 2026-12-16 13:13 [L:claim]):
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
LAYERS = ["fm", "body", "check", "tldr", "respond", "cron", "picker", "engine", "mint", "claim", "input"]
ALIASES = {"type-body": "body", "lane-cron": "cron", "ops-lane-tldr": "tldr", "ops-lane-wakeup": "tldr", "wakeup": "tldr", "ops-lane-respond": "respond",
           "worker": "tldr", "sync": "engine", "standards": "fm"}  # synonyms seen in findings, folded to canonical
TAG = re.compile(r"\[L:([A-Za-z][A-Za-z0-9-]*)\]")

def tags(text, unknown=None):
    out = []
    for t in TAG.findall(text):
        t = ALIASES.get(t.lower(), t.lower())
        if t in LAYERS: out.append(t)
        elif unknown is not None: unknown[t] += 1
    return out

def ledger(files, backfill, unknown=None):
    runs = collections.OrderedDict()
    for stem, ls in sorted(backfill.items()): runs[stem] = collections.Counter(ls)
    for f in sorted(files):
        stem = re.sub(r"(-resp)?\.md$", "", os.path.basename(f))
        if stem in backfill: continue
        runs.setdefault(stem, collections.Counter()).update(tags(open(f, errors="replace").read(), unknown))
    return runs

def show(runs, unknown=None):
    tot = collections.Counter(); [tot.update(c) for c in runs.values()]
    print("run            " + " ".join(f"{l:>7}" for l in LAYERS))
    for s, c in runs.items(): print(f"{s:<15}" + " ".join(f"{c.get(l,0) or '.':>7}" for l in LAYERS))
    print("total          " + " ".join(f"{tot.get(l,0):>7}" for l in LAYERS))
    last = list(runs.values())[-3:]; recent = collections.Counter(); [recent.update(c) for c in last]
    hot = [l for l, _ in recent.most_common() if l != "input"][:2]
    print("improve next (most findings, last 3 runs):", ", ".join(hot) or "none — all quiet")
    if unknown: print("⚠ unknown layer tags (counted, not refused; fix the tag or add the layer):",
                      ", ".join(f"[L:{t}]×{n}" for t, n in unknown.most_common()))

def selftest():
    import tempfile; d = tempfile.mkdtemp(); ok = 0
    open(f"{d}/20990101-0010.md", "w").write("findings: F1 x [L:picker]; F2 y [L:check]"); open(f"{d}/20990101-0010-resp.md", "w").write("routed F1 [L:picker]")
    r = ledger(glob.glob(f"{d}/*.md"), {}); assert r["20990101-0010"] == {"picker": 2, "check": 1}; ok += 1   # TLDR + resp merge per run
    r = ledger(glob.glob(f"{d}/*.md"), {"20990101-0000": ["mint"]}); assert list(r)[0] == "20990101-0000"; ok += 1  # backfill ordered first
    open(f"{d}/20990101-0020.md", "w").write("[L:banana] [L:type-body] [L:OPS-LANE-TLDR]")
    unk = collections.Counter(); r = ledger(glob.glob(f"{d}/*.md"), {}, unk)
    assert r["20990101-0020"] == {"body": 1, "tldr": 1} and unk == {"banana": 1}; ok += 1  # synonyms fold, unknown warns not refuses
    open(f"{d}/20990101-0030.md", "w").write("[L:claim]")
    r = ledger([f"{d}/20990101-0030.md"], {}); assert r["20990101-0030"] == {"claim": 1}; ok += 1  # r-1034 tag counted, not refused
    open(f"{d}/20990101-0040.md", "w").write("[L:wakeup] [L:OPS-LANE-WAKEUP] [L:tldr]")  # WAKEUP rename: new names fold to the same layer
    r = ledger([f"{d}/20990101-0040.md"], {}); assert r["20990101-0040"] == {"tldr": 3}; ok += 1
    print(f"layer_ledger selftest PASS {ok}/5")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit()
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
    d = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else "plans/hq/lane_tldr"
    bf = sys.argv[sys.argv.index("--backfill") + 1] if "--backfill" in sys.argv else f"{d}/LAYER_BACKFILL.json"
    back = json.load(open(bf)) if os.path.exists(bf) else BACKFILL
    unk = collections.Counter()
    _files = glob.glob(f"{d}/*/*.md") + ([] if "--dir" in sys.argv else glob.glob("plans/hq/lane_wakeup/*/*.md"))  # WAKEUP rename (Hadi 22:19-22:22)
    show(ledger([f for f in _files if re.search(r"\d{8}-\d{4}(-resp)?\.md$", f)], back, unk), unk)
