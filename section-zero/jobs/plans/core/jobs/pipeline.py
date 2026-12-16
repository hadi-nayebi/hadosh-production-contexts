#!/usr/bin/env python3
"""PIPELINE.md generator (Hadi 2026-12-16 04:10, r-981): three lists, always current.

TESTING      types in star rounds (star ledger, not graduated) + their live instances
GRADUATED    graduated types + every production instance minted/waiting/done
NEXT-TO-TEST catalog types with no instance yet, upstream layers first

Generated from job_instances/*.md front matter + star_ledger.json + catalog
type files. Never hand-edit PIPELINE.md; rerun this. A stale list is a defect:
--check refuses when the file on disk differs from a fresh generation
(timestamp line excluded).
"""
import json, os, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
# upstream-first layer order: context/PDF before assets before assembly/render
GROUP_ORDER = ["ops", "pdf", "transcript", "audio", "visual", "asset",
               "structure", "json", "render", "review", "plan"]

def fm(path):
    d = {}
    try: text = open(path, encoding="utf-8", errors="replace").read()
    except OSError: return d
    if not text.startswith("---"): return d
    for line in text.split("\n---", 1)[0].splitlines()[1:]:
        m = re.match(r"^([a-z_]+):\s*(.*?)\s*$", line)
        if m: d[m.group(1)] = m.group(2).strip("'\"")
    return d

def catalog_phrase(counted_n, drafts):
    """Denominator rule (Ravi 2026-12-16): counted = ASSIGNMENT row AND
    canonical cross-review; other written files are unlisted drafts."""
    phrase = f"{counted_n} counted"
    if drafts:
        phrase += f" + {len(drafts)} unlisted draft{'s' if len(drafts) != 1 else ''} ({', '.join(drafts)})"
    return phrase

def collect(plans=PLANS):
    inst = []
    idir = os.path.join(plans, "job_instances")
    for f in sorted(os.listdir(idir)) if os.path.isdir(idir) else []:
        if f.endswith(".md"):
            d = fm(os.path.join(idir, f)); d["_file"] = f; inst.append(d)
    ledger = {}
    try:
        doc = json.load(open(os.path.join(plans, "job_types", "_plan_jobs", "star_ledger.json")))
        ledger = {j["type"]: j for j in doc.get("jobs") or []}
    except Exception: pass
    catalog = {}
    tdir = os.path.join(plans, "job_types")
    for root, dirs, files in os.walk(tdir):
        dirs[:] = [d for d in dirs if not d.startswith("_")]
        for f in files:
            if f.endswith(".md") and f != "TEMPLATE.md":
                d = fm(os.path.join(root, f))
                # TEMPLATE.md's placeholder type_id (GROUP-NAME + inline
                # comment) leaked into NEXT-TO-TEST as a fake catalog type
                # (2026-12-16 12:00 manifesto); a real type_id is one token
                if d.get("type_id") and re.fullmatch(r"[A-Z][A-Z0-9-]*", d["type_id"]):
                    catalog[d["type_id"]] = d
    # Denominator rule: only ASSIGNMENT + canonical cross-review counts;
    # TLDR-NOEMA (neither) is an unlisted draft, never NEXT-TO-TEST.
    assigned = set()
    try:
        assigned = set(re.findall(r"^\|\s*\d+\s*\|\s*([A-Z0-9-]+)\s*\|",
                                  open(os.path.join(tdir, "ASSIGNMENT.md")).read(), re.M))
    except OSError:
        pass
    reviewed = set()
    rdir = os.path.join(tdir, "_reviews")
    for f in os.listdir(rdir) if os.path.isdir(rdir) else []:
        m = re.match(r"(.+)-(?:ravi|noema)-r\d+\.md$", f)
        if m: reviewed.add(m.group(1))
    counted = {t: d for t, d in catalog.items() if t in assigned and t in reviewed}
    drafts = sorted(set(catalog) - set(counted))
    return inst, ledger, counted, drafts

TEST_SLOTS = 3   # Hadi 2026-12-16 12:19: up to three non-TLDR types in testing at all times
MINT_AHEAD = 2   # Hadi 2026-12-16 12:19: each minted >=2 rounds ahead
OPEN_STATES = ("CLAIMABLE", "CLAIMED", "RUNNING", "SUBMITTED", "HELD")
GAP_EVERY = 10   # Hadi 2026-12-16 12:40: every 10 graduated jobs, review for a missing type (0+ added)

def gap_due(n_grad, existing):
    """Highest multiple of GAP_EVERY reached with no GAP-<N>.md written; None if none due."""
    due = [m for m in range(GAP_EVERY, n_grad + 1, GAP_EVERY) if f"GAP-{m}.md" not in existing]
    return due[-1] if due else None

def gap_files(plans=PLANS):
    d = os.path.join(plans, "plan", "gap_reviews")
    return set(os.listdir(d)) if os.path.isdir(d) else set()

def is_lane_type(t, cat):
    """TLDR/lane types are uncapped (Hadi 12:19): OPS-LANE-*, *TLDR*, group tldr."""
    return t.startswith("OPS-LANE-") or "TLDR" in t or cat.get("group") == "tldr"

def render(inst, ledger, catalog, now=None, gaps=None, drafts=()):
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    by_type = defaultdict(list)
    for i in inst: by_type[i.get("type_id", "?")].append(i)
    states = Counter(i.get("lifecycle", "?") for i in inst)
    claimable = [i for i in inst if i.get("lifecycle") == "CLAIMABLE"]
    submitted = [i for i in inst if i.get("lifecycle") == "SUBMITTED"]
    out = [f"# PIPELINE — testing / graduated / next (generated {now} by core/jobs/pipeline.py; do not hand-edit)",
           "", f"Instances {len(inst)}: " + ", ".join(f"{k} {v}" for k, v in sorted(states.items()))
           + f". Claimable now {len(claimable)}"
           + " (" + ", ".join(f"{k} {v}" for k, v in sorted(Counter(
               (i.get('side','?') + '/' + (i.get('run_kind') or 'test')) for i in claimable).items())) + ")"
           + f"; awaiting cross-review {len(submitted)}.",
           f"Catalog: {catalog_phrase(len(catalog), list(drafts))}; star denominator {5 * len(catalog)}.", ""]
    def rows(types, kind=None):
        for t in types:
            j = ledger.get(t, {})
            live = [i for i in by_type.get(t, []) if kind is None or (i.get("run_kind") or "test") == kind]
            c = Counter(i.get("lifecycle", "?") for i in live)
            stars = len(j.get("stars") or [])
            out.append(f"- {t} v{j.get('current_version') or catalog.get(t,{}).get('version','?')} stars {stars}/5"
                       + (f" post-star versions {j['versions_since_last_star']}" if j.get("versions_since_last_star") else "")
                       + " | " + (", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "no instances"))
            for i in sorted(live, key=lambda x: x.get("instance_id", "")):
                if i.get("lifecycle") in ("CLAIMABLE", "SUBMITTED", "HELD", "CLAIMED", "RUNNING", "ESCALATED"):
                    out.append(f"  - {i.get('instance_id')} {i.get('lifecycle')}"
                               + (f" held_on {i['held_on']}" if i.get("held_on") else ""))
    # a type in its first star round has test instances before any ledger row
    # exists (PDF-ASSEMBLE R1 was invisible here); testing = ledger rows not
    # graduated PLUS catalog types with test-kind instances, not graduated
    grad = {t for t, j in ledger.items() if j.get("graduated")}
    testing = sorted({t for t, j in ledger.items() if not j.get("graduated")}
                     | {t for t, ii in by_type.items() if t in catalog and t not in grad
                        and any((i.get("run_kind") or "test") == "test" for i in ii)})
    graduated = sorted(t for t, j in ledger.items() if j.get("graduated"))
    # MAIN-1213 guard (Hadi 12:13 "why only two jobs", 12:19 "up to three
    # non-TLDR types in testing at all times, minted >=2 rounds ahead"): an
    # empty atomic slot or a testing type with fewer than 2 open rounds is a
    # minting fault that must be visible in the first lines, never silent.
    lane_t = [t for t in testing if is_lane_type(t, catalog.get(t, {}))]
    atomic_t = [t for t in testing if t not in lane_t]
    openn = {t: sum(1 for i in by_type.get(t, []) if i.get("lifecycle") in OPEN_STATES
                    and (i.get("run_kind") or "test") == "test") for t in testing}
    slots_open = max(0, TEST_SLOTS - len(atomic_t))
    thin = [t for t in atomic_t if openn[t] < MINT_AHEAD]
    gd = gap_due(len(graduated), gap_files() if gaps is None else gaps)
    if gd:
        out += [f"CATALOG GAP REVIEW DUE (graduated={len(graduated)}): write plan/gap_reviews/GAP-{gd}.md "
                f"(both leads; 0+ new types, added to the list, never worked straight away; Hadi 2026-12-16 12:40)", ""]
    out += [f"TEST SLOTS OPEN: {slots_open} (non-TLDR types in testing {len(atomic_t)}/{TEST_SLOTS}: "
            f"{', '.join(sorted(atomic_t)) or 'none'}, Hadi 2026-12-16 12:19; "
            f"TLDR/lane types {len(lane_t)}, uncapped)"
            + (f" — MINT FAULT: refill from NEXT-TO-TEST this run" if slots_open else ""),
            (f"MINT-AHEAD THIN (<{MINT_AHEAD} open test instances): " + ", ".join(f"{t} {openn[t]}" for t in thin)) if thin
            else f"MINT-AHEAD OK (every non-TLDR testing type has >={MINT_AHEAD} open test instances)", ""]
    out += ["## TESTING (in star rounds, not graduated)", ""]; rows(testing)
    out += ["", "## GRADUATED (production instances minted for this video)", ""]; rows(graduated, kind="production")
    tested = set(ledger) | set(by_type)
    nxt = [t for t in catalog if t not in tested]
    nxt.sort(key=lambda t: (GROUP_ORDER.index(catalog[t].get("group", ""))
                            if catalog[t].get("group") in GROUP_ORDER else 99, t))
    out += ["", f"## NEXT-TO-TEST ({len(nxt)} catalog types, no instance yet; upstream group first, "
            "rank inside a group by instances graduation unlocks — set at mint planning)", ""]
    for t in nxt:
        out.append(f"- {t} ({catalog[t].get('group','?')}/{catalog[t].get('subgroup','?')})")
    out.append("")
    return "\n".join(out)

def write_atomic(dest, text):
    # concurrent generators must never interleave into one file (2026-12-16
    # 10:55 EST: two headers, ASSEMBLE both testing and graduated, from two
    # overlapping open("w") writes); write a sibling temp, then rename
    import tempfile
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dest), prefix=".pipeline-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f: f.write(text)
        os.replace(tmp, dest)
    except BaseException:
        try: os.unlink(tmp)
        except OSError: pass
        raise

def main(argv):
    if "--selftest" in argv:
        inst = [{"type_id": "A", "instance_id": "A-1", "lifecycle": "CLAIMABLE", "side": "noema"},
                {"type_id": "B", "instance_id": "B-1", "lifecycle": "DONE", "run_kind": "production"},
                {"type_id": "D", "instance_id": "D-1", "lifecycle": "CLAIMABLE", "run_kind": "test"}]
        led = {"A": {"graduated": False, "stars": [1, 2], "current_version": 3},
               "B": {"graduated": True, "stars": [1]*5, "current_version": 2}}
        cat_d = {"group": "pdf", "version": "7"}
        cat = {"A": {"group": "pdf"}, "B": {"group": "pdf"}, "C": {"group": "asset"}, "D": cat_d}
        s = render(inst, led, cat, now="T")
        assert "## TESTING" in s and "- A v3 stars 2/5" in s and "A-1 CLAIMABLE" in s
        assert "- B v2 stars 5/5" in s and "- C (asset/?)" in s and "Claimable now 2" in s
        assert "- D v7 stars 0/5" in s and "D-1 CLAIMABLE" in s  # first-round type, no ledger row yet
        assert s.count("# PIPELINE") == 1 and s.count("## GRADUATED") == 1
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            dest = os.path.join(td, "PIPELINE.md")
            write_atomic(dest, "one\n"); write_atomic(dest, "two\n")
            assert open(dest).read() == "two\n" and os.listdir(td) == ["PIPELINE.md"]
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "job_instances"))
            os.makedirs(os.path.join(td, "job_types", "pdf"))
            open(os.path.join(td, "job_types", "TEMPLATE.md"), "w").write(
                "---\ntype_id: GROUP-NAME            # unique, sortable\ngroup: pdf\n---\n")
            open(os.path.join(td, "job_types", "pdf", "REAL-TYPE.md"), "w").write(
                "---\ntype_id: REAL-TYPE\ngroup: pdf\n---\n")
            os.makedirs(os.path.join(td, "job_types", "tldr"))
            open(os.path.join(td, "job_types", "tldr", "TLDR-NOEMA.md"), "w").write(
                "---\ntype_id: TLDR-NOEMA\ngroup: tldr\n---\n")
            open(os.path.join(td, "job_types", "ASSIGNMENT.md"), "w").write(
                "| 1 | REAL-TYPE | pdf | Ravi | Noema | written |\n")
            os.makedirs(os.path.join(td, "job_types", "_reviews"))
            open(os.path.join(td, "job_types", "_reviews", "REAL-TYPE-noema-r1.md"), "w").write("review\n")
            _, _, cat2, drafts2 = collect(plans=td)
            assert list(cat2) == ["REAL-TYPE"], cat2  # template placeholder is not a type
            # 16-18 denominator: unlisted+unreviewed draft excluded + named
            assert drafts2 == ["TLDR-NOEMA"], drafts2
            assert catalog_phrase(len(cat2), drafts2) == "1 counted + 1 unlisted draft (TLDR-NOEMA)"
            assert "TLDR-NOEMA" not in render([], {}, cat2, now="T", gaps=set(), drafts=drafts2).split("NEXT-TO-TEST")[1]
        # 9-11 MAIN-1213 slot guard: planted 1 atomic + 2 lane types -> 2 open, thin flagged
        led2 = {"X": {"stars": []}, "OPS-LANE-TLDR": {"stars": []}, "OPS-LANE-RESPOND": {"stars": []}}
        cat2b = {k: {"group": "ops" if k.startswith("OPS") else "pdf"} for k in led2}
        s2 = render([{"type_id": "X", "instance_id": "X-1", "lifecycle": "CLAIMABLE"}], led2, cat2b, now="T")
        assert "TEST SLOTS OPEN: 2 (non-TLDR types in testing 1/3: X," in s2 and "MINT FAULT" in s2, s2
        assert "MINT-AHEAD THIN (<2 open test instances): X 1" in s2
        led3 = dict(led2, Y={"stars": []}, Z={"stars": []}); cat3 = dict(cat2b, Y={"group": "asset"}, Z={"group": "pdf"})
        inst3 = [{"type_id": t, "instance_id": f"{t}-{n}", "lifecycle": "CLAIMABLE"} for t in "XYZ" for n in (1, 2)]
        s3 = render(inst3, led3, cat3, now="T")
        assert "TEST SLOTS OPEN: 0 (non-TLDR types in testing 3/3: X, Y, Z," in s3 and "MINT FAULT" not in s3 and "MINT-AHEAD OK" in s3, s3
        # 12-14 D30 catalog gap gate: 10 graduated + no GAP-10.md -> due; file present -> quiet;
        # 9 graduated -> quiet; 21 graduated with GAP-10 only -> GAP-20 due
        assert gap_due(10, set()) == 10 and gap_due(10, {"GAP-10.md"}) is None
        assert gap_due(9, set()) is None and gap_due(21, {"GAP-10.md"}) == 20
        ledg = {f"G{k}": {"graduated": True, "stars": [1]*5} for k in range(10)}
        sg = render([], ledg, {t: {"group": "pdf"} for t in ledg}, now="T", gaps=set())
        assert "CATALOG GAP REVIEW DUE (graduated=10): write plan/gap_reviews/GAP-10.md" in sg, sg
        sq = render([], ledg, {t: {"group": "pdf"} for t in ledg}, now="T", gaps={"GAP-10.md"})
        assert "CATALOG GAP REVIEW DUE" not in sq
        print("pipeline selftest 18/18 PASS"); return 0
    _inst, _ledger, _catalog, _drafts = collect()
    text = render(_inst, _ledger, _catalog, drafts=_drafts)
    dest = os.path.join(PLANS, "plan", "PIPELINE.md")
    if "--check" in argv:
        try: cur = open(dest, encoding="utf-8").read()
        except OSError: print("PIPELINE.md missing"); return 1
        strip = lambda s: "\n".join(l for l in s.splitlines() if not l.startswith("# PIPELINE"))
        if strip(cur) != strip(text): print("PIPELINE.md stale: rerun pipeline.py"); return 1
        print("PIPELINE.md current"); return 0
    write_atomic(dest, text)
    print(f"wrote {dest} ({len(text.splitlines())} lines)"); return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
