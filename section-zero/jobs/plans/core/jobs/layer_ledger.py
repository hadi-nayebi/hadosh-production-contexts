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

def validate_backfill(backfill):
    # Backfill is curated data, not findings text: a malformed shape must refuse,
    # never count. A string value ("picker") used to Counter() into single
    # letters and print "improve next: p, i" exit 0; an unknown layer ("banana")
    # used to print as the hottest layer [layer-ledger-backfill-blind].
    if not isinstance(backfill, dict):
        raise ValueError(f"backfill must be a JSON object of run -> [layers], got {type(backfill).__name__}")
    out = {}
    for stem, ls in backfill.items():
        if not isinstance(stem, str) or not stem:
            raise ValueError(f"backfill run key must be a non-empty string, got {stem!r}")
        if not isinstance(ls, list):
            raise ValueError(f"backfill[{stem!r}] must be a list of layers, got {type(ls).__name__}")
        norm = []
        for t in ls:
            if not isinstance(t, str):
                raise ValueError(f"backfill[{stem!r}] layer must be a string, got {t!r}")
            t = ALIASES.get(t.lower(), t.lower())
            if t not in LAYERS:
                raise ValueError(f"backfill[{stem!r}] unknown layer {t!r} (fix the tag or add the layer)")
            norm.append(t)
        out[stem] = norm
    return out

def ledger(files, backfill, unknown=None):
    backfill = validate_backfill(backfill)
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
    for bad in ({"20990101-0000": "picker"},          # string value: was Counter() of letters, "improve next: p, i"
                {"20990101-0000": ["banana", "picker"]},  # unknown layer: was printed hottest
                {"20990101-0000": [7]}, ["picker"], "picker", None):
        try: ledger([], bad); raise AssertionError(f"backfill {bad!r} accepted")
        except ValueError: pass
    ok += 1  # malformed backfill refuses, never counts
    r = ledger([], {"20990101-0000": ["type-body", "PICKER"]})
    assert r["20990101-0000"] == {"body": 1, "picker": 1}; ok += 1  # backfill aliases/case fold like tags
    assert parse_args(["--bogus"]) is None and parse_args(["--dir"]) is None \
        and parse_args(["--selftest", "extra"]) is None and parse_args(["--dir", "x", "--dir", "y"]) is None; ok += 1  # CLI exact
    assert parse_args([]) == {} and parse_args(["--selftest"]) == {"selftest": True} \
        and parse_args(["--dir", "x"]) == {"dir": "x"}; ok += 1
    print(f"layer_ledger selftest PASS {ok}/9")

def parse_args(argv):
    """{} | {'selftest': True} | {'dir':..,'backfill':..} subset; None = usage error.
    An unknown flag used to be silently ignored and print the default ledger exit 0."""
    if argv == ["--selftest"]: return {"selftest": True}
    out = {}; i = 0
    while i < len(argv):
        if argv[i] not in ("--dir", "--backfill") or i + 1 >= len(argv) or argv[i][2:] in out:
            return None
        out[argv[i][2:]] = argv[i + 1]; i += 2
    return out

def main(argv):
    args = parse_args(argv)
    if args is None:
        print("usage: layer_ledger.py [--dir DIR] [--backfill FILE] | --selftest", file=sys.stderr); return 2
    if args.get("selftest"): selftest(); return 0
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
    d = args.get("dir", "plans/hq/lane_tldr")
    if not os.path.isdir(d):
        print(f"layer_ledger: --dir {d!r} is not a directory; refusing a backfill-only ledger", file=sys.stderr); return 1
    bf = args.get("backfill", f"{d}/LAYER_BACKFILL.json")
    if "backfill" in args and not os.path.isfile(bf):
        print(f"layer_ledger: --backfill {bf!r} is not a file", file=sys.stderr); return 1
    try:
        back = json.load(open(bf)) if os.path.exists(bf) else BACKFILL
        unk = collections.Counter()
        _files = glob.glob(f"{d}/*/*.md") + ([] if "dir" in args else glob.glob("plans/hq/lane_wakeup/*/*.md"))  # WAKEUP rename (Hadi 22:19-22:22)
        show(ledger([f for f in _files if re.search(r"\d{8}-\d{4}(-resp)?\.md$", f)], back, unk), unk)
    except (OSError, ValueError) as e:  # unreadable/bad-JSON backfill or report: named refusal, no traceback
        print(f"layer_ledger: {e}", file=sys.stderr); return 1
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
