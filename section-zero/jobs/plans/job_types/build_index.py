#!/usr/bin/env python3
"""Build INDEX.md: every job type in the catalog, grouped, computed from files.

Sources (never hand-edited numbers):
  ASSIGNMENT.md            type, group, writer (owner), reviewer
  <group>/<TYPE>.md        front matter: title, version, kind, estimated_minutes,
                           info_flow, compartment
  _reviews/<TYPE>-<reviewer>-r<N>.md   latest round by the assigned reviewer:
                           header `type: <TYPE> vN` + `verdict:` line
  _later/<TYPE>.md         DO LATER lines (`- [L…`)

Verdict: accept | problems | change when the latest review names the current
version; stale when it names an older one; none when there is no review.

Usage:
  build_index.py            write INDEX.md
  build_index.py --check    exit 1 if INDEX.md differs from what would be built
  build_index.py --check --tree-file tree.json [--allow PATH ...]
                            also exit 1 if any INDEX input (ASSIGNMENT, type,
                            review, later file) differs from, is missing from,
                            or is extra to the fresh git tree in tree.json
                            ({"entries":[{path,sha,type}]} or {"tree":[...]}).
                            --allow names repo paths landing in the same commit
                            as the INDEX (new review/type), exempt from the
                            divergence refusal. INDEX.md itself is exempt: it
                            is the file being queued. Stale-base gate:
                            HARDENING.md "INDEX stale-base gate" (r-883, n-1945:
                            a phantom local v7 reached a landed INDEX).
  build_index.py --check-head --tree-file tree.json [--allow PATH ...]
                            r-884/r-885 merged mode: --check-head implies
                            --check and requires --tree-file (no clone on
                            Noema VM, head inputs arrive as the tree dump);
                            refuses input divergence from head and an INDEX
                            differing from rows built from those inputs, so
                            no row can regress vs head. Without --tree-file
                            it refuses exit 2, never silently passes.
  build_index.py --selftest planted tests
"""
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROW_RE = re.compile(r"^\|\s*\d+\s*\|\s*([A-Z0-9]+(?:-[A-Z0-9]+)+)\s*\|\s*([a-z]+)\s*\|\s*(\w+)\s*\|\s*(\w+)\s*\|", re.M)
GROUP_ORDER = ["transcript", "pdf", "json", "asset", "ab", "review", "delivery", "ops", "system"]
FIELDS = ["title", "version", "kind", "estimated_minutes", "info_flow", "compartment"]


def front(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    out = {}
    if not m:
        return out
    for line in m.group(1).splitlines():
        k = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if k and k.group(1) in FIELDS:
            v = re.sub(r"\s+#.*$", "", k.group(2)).strip().strip('"').strip("'")
            out[k.group(1)] = v
    return out


# WAKEUP rename (Hadi 2026-12-16 22:19-22:22, D61): a renamed type keeps its
# review/_later history under the legacy id until it is reviewed under the new one.
LEGACY_IDS = {"OPS-LANE-WAKEUP": ("OPS-LANE-TLDR",)}


def verdict(root, tid, reviewer, version):
    best = None
    for p in (root / "_reviews").glob(f"{tid}-{reviewer.lower()}-r*.md"):
        m = re.match(rf"^{re.escape(tid)}-{reviewer.lower()}-r(\d+)\.md$", p.name)
        if m and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), p)
    if not best:
        for old in LEGACY_IDS.get(tid, ()):
            v, rnd = verdict(root, old, reviewer, version)
            if rnd:
                return ("stale" if v != "stale" else v), rnd  # reviewed under the old id = never current for the new one
        return "none", 0
    text = best[1].read_text(errors="replace")
    head = "\n".join(text.splitlines()[:3])
    hv = re.search(rf"^(?:type:\s*|#\s*){re.escape(tid)}\s+v(\d+)\b", head, re.M)
    vd = re.search(r"^verdict:\s*(\w+)", text, re.M | re.I)
    if not hv or hv.group(1) != str(version):
        return "stale", best[0]
    return (vd.group(1).lower() if vd else "none"), best[0]


def later_count(root, tid):
    p = root / "_later" / f"{tid}.md"
    if not p.exists():
        for old in LEGACY_IDS.get(tid, ()):
            if (root / "_later" / f"{old}.md").exists():
                return later_count(root, old)
        return 0
    return sum(1 for l in p.read_text(errors="replace").splitlines() if l.startswith("- [L"))


def build(root):
    rows = ROW_RE.findall((root / "ASSIGNMENT.md").read_text(encoding="utf-8"))
    if not rows:
        raise SystemExit("build_index: no rows in ASSIGNMENT.md")
    types, missing = [], []
    for tid, group, writer, reviewer in rows:
        path = root / group / f"{tid}.md"
        if not path.exists():
            missing.append(f"{group}/{tid}.md")
            continue
        fm = front(path.read_text(errors="replace"))
        v, rnd = verdict(root, tid, reviewer, fm.get("version", "?"))
        types.append(dict(tid=tid, group=group, writer=writer, reviewer=reviewer, path=f"{group}/{tid}.md",
                          later=later_count(root, tid), verdict=v, round=rnd, **{k: fm.get(k, "") for k in FIELDS}))
    if missing:
        raise SystemExit("build_index: type file missing: " + ", ".join(missing))
    by_group = OrderedDict((g, []) for g in GROUP_ORDER)
    for t in types:
        by_group.setdefault(t["group"], []).append(t)
    gc = Counter(t["group"] for t in types)
    oc = Counter(t["writer"] for t in types)
    vc = Counter(t["verdict"] for t in types)
    kc = Counter(t["kind"] for t in types)
    out = ["# Job types index", "",
           "GENERATED by `build_index.py` from ASSIGNMENT.md, the type files, `_reviews/` and `_later/`.",
           "Do not edit by hand. Rebuild: `python3 build_index.py`. Check: `python3 build_index.py --check`.", "",
           f"**{len(types)} types.** " + " · ".join(f"{g} {gc[g]}" for g in by_group if gc[g]), "",
           "**By owner (writer):** " + " · ".join(f"{o} {n}" for o, n in sorted(oc.items())), "",
           "**Verdict now:** " + " · ".join(f"{k} {n}" for k, n in sorted(vc.items())) +
           "  ·  **Kind:** " + " · ".join(f"{k} {n}" for k, n in sorted(kc.items())), "",
           "Verdict = latest review by the assigned reviewer: accept, problems, or stale (it reviewed an older version).",
           "Later = parked DO LATER findings in `_later/<TYPE>.md`.", ""]
    for g, ts in by_group.items():
        if not ts:
            continue
        out += [f"## {g} ({len(ts)})", "",
                "| Type | Purpose | Owner | Reviewer | Kind | Min | Flow | Depth | v | Verdict | Later |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for t in ts:
            title = t["title"].replace("|", "/")
            vd = t["verdict"] + (f" (r{t['round']})" if t["round"] else "")
            out.append(f"| [{t['tid']}]({t['path']}) | {title} | {t['writer']} | {t['reviewer']} | {t['kind']} | "
                       f"{t['estimated_minutes']} | {t['info_flow']} | {t['compartment']} | {t['version']} | {vd} | {t['later']} |")
        out.append("")
    return "\n".join(out)


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def tree_divergences(root, entries, allow=()):
    """INDEX inputs whose local bytes disagree with the fresh git tree.

    entries: git tree rows {path, sha, type}; paths may carry any prefix
    before job_types/. allow: repo paths (or job_types-relative paths)
    landing in the same commit, exempt. Returns sorted divergence lines.
    """
    allow_rel = {a.split("job_types/")[-1] for a in allow}
    remote = {}
    for e in entries:
        if e.get("type") != "blob" or "job_types/" not in e.get("path", ""):
            continue
        rel = e["path"].split("job_types/", 1)[1]
        if rel == "INDEX.md" or "/" not in rel and rel not in ("ASSIGNMENT.md",):
            continue
        if rel.startswith("_reviews/") and not re.search(r"-r\d+\.md$", rel):
            continue  # resp/attack files are not INDEX inputs
        if rel.startswith(("_reviews/", "_later/")) or rel == "ASSIGNMENT.md" or \
                (rel.count("/") == 1 and rel.endswith(".md")
                 and not rel.startswith("_")):  # _plan_jobs/_claims not inputs
            remote[rel] = e["sha"]
    local = {}
    for rel in remote:
        f = root / rel
        if f.exists():
            local[rel] = blob_sha(f.read_bytes())
    for sub in ("_reviews", "_later"):
        d = root / sub
        if d.exists():
            for f in d.glob("*.md"):
                if sub == "_reviews" and not re.search(r"-r\d+\.md$", f.name):
                    continue
                local[f"{sub}/{f.name}"] = blob_sha(f.read_bytes())
    for f in root.glob("*/*.md"):
        if f.parent.name.startswith("_"):
            continue  # _reviews/_later handled above; _claims/_plan_jobs not inputs
        local[f"{f.parent.name}/{f.name}"] = blob_sha(f.read_bytes())
    if (root / "ASSIGNMENT.md").exists():
        local["ASSIGNMENT.md"] = blob_sha((root / "ASSIGNMENT.md").read_bytes())
    out = []
    for rel in sorted(set(remote) | set(local)):
        if rel in allow_rel:
            continue
        if rel not in local:
            out.append(f"missing locally (stale base): {rel}")
        elif rel not in remote:
            out.append(f"not in git tree (unlanded input): {rel}")
        elif local[rel] != remote[rel]:
            out.append(f"differs from git tree (phantom/stale base): {rel}")
    return out


def selftest():
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        (r / "json").mkdir(); (r / "_reviews").mkdir(); (r / "_later").mkdir()
        (r / "ASSIGNMENT.md").write_text("| # | Type | Group | Writer | Reviewer | Status |\n|---|---|---|---|---|---|\n"
                                          "| 1 | AA-ONE | json | Ravi | Noema | written |\n| 2 | BB-TWO | json | Noema | Ravi | written |\n")
        fm = '---\ntype_id: {t}\ntitle: "T {t}"\nversion: {v}\nkind: atomic\nestimated_minutes: 5   # own\ninfo_flow: "transcript"\ncompartment: beat\n---\n'
        (r / "json/AA-ONE.md").write_text(fm.format(t="AA-ONE", v=3))
        (r / "json/BB-TWO.md").write_text(fm.format(t="BB-TWO", v=2))
        (r / "_reviews/AA-ONE-noema-r1.md").write_text("type: AA-ONE v2\nverdict: change\n")
        (r / "_reviews/AA-ONE-noema-r2.md").write_text("type: AA-ONE v3\nverdict: accept\n")
        (r / "_reviews/BB-TWO-ravi-r1.md").write_text("# BB-TWO v1 deep review r1\nverdict: accept\n")
        (r / "_later/AA-ONE.md").write_text("# x\n- [L1xI4=4] a\n- [L2xI3=6] b\n")
        s = build(r)
        ok = 0
        assert "**2 types.** json 2" in s; ok += 1
        assert "| [AA-ONE](json/AA-ONE.md) | T AA-ONE | Ravi | Noema | atomic | 5 | transcript | beat | 3 | accept (r2) | 2 |" in s, s; ok += 1
        assert "| 2 | stale (r1) | 0 |" in s; ok += 1                      # planted: review names old version
        assert "accept 1 · stale 1" in s; ok += 1
        (r / "INDEX.md").write_text(s)
        assert (r / "INDEX.md").read_text() == build(r); ok += 1           # --check fresh
        (r / "json/BB-TWO.md").write_text(fm.format(t="BB-TWO", v=1))       # planted: type changes
        assert (r / "INDEX.md").read_text() != build(r); ok += 1           # --check stale
        (r / "json/BB-TWO.md").unlink()
        try:
            build(r); raise AssertionError("missing type file accepted")
        except SystemExit as e:
            assert "missing" in str(e); ok += 1
        # WAKEUP rename plant: new id with only legacy-id reviews reads stale (old round), never accept
        (r / "_reviews/OPS-LANE-TLDR-noema-r12.md").write_text("type: OPS-LANE-TLDR v12\nverdict: accept\n")
        assert verdict(r, "OPS-LANE-WAKEUP", "Noema", "13") == ("stale", 12); ok += 1
        assert verdict(r, "OPS-LANE-WAKEUP", "Ravi", "13") == ("none", 0); ok += 1
        (r / "_reviews/OPS-LANE-TLDR-noema-r12.md").unlink()
        # stale-base gate plants: tree agrees, then phantom local edit,
        # unlanded extra review, missing review, --allow exemption
        def entries_for(root):
            rows = []
            for f in sorted(root.rglob("*.md")):
                rel = f.relative_to(root).as_posix()
                if rel == "INDEX.md":
                    continue
                rows.append({"path": f"section-zero/jobs/plans/job_types/{rel}",
                             "sha": blob_sha(f.read_bytes()), "type": "blob"})
            return rows
        (r / "json/BB-TWO.md").write_text(fm.format(t="BB-TWO", v=2))
        ent = entries_for(r)
        assert tree_divergences(r, ent) == []; ok += 1
        (r / "json/BB-TWO.md").write_text(fm.format(t="BB-TWO", v=7))   # phantom v7
        assert any("BB-TWO" in x for x in tree_divergences(r, ent)); ok += 1
        assert tree_divergences(r, ent, allow=["json/BB-TWO.md"]) == []; ok += 1
        (r / "json/BB-TWO.md").write_text(fm.format(t="BB-TWO", v=2))
        (r / "_reviews/BB-TWO-ravi-r2.md").write_text("verdict: accept\n")  # unlanded
        assert any("r2" in x for x in tree_divergences(r, ent)); ok += 1
        (r / "_reviews/BB-TWO-ravi-r2.md").unlink()
        (r / "_reviews/AA-ONE-noema-r2.md").unlink()                    # stale base
        assert any("missing locally" in x for x in tree_divergences(r, ent)); ok += 1
        assert unknown_args(["--bogus"]) == ["--bogus"] and unknown_args(["--check-head"]) == [] and \
            unknown_args(["--check", "--tree-file", "t.json", "--allow", "x.md"]) == []; ok += 1
    print(f"build_index --selftest PASS {ok}/15")
    return 0


KNOWN_ARGS = {"--selftest", "--check", "--check-head", "--tree-file", "--allow"}

def unknown_args(argv):
    """Args this script does not implement. Unknown flags must refuse:
    wake2053 plant: `--check-head` (prescribed in AGENTS.md/HARDENING,
    never landed in this file) fell through to the write path, rewrote
    INDEX.md and exited 0 -- a gate command that silently passes."""
    out, skip = [], False
    for a in argv:
        if skip:
            skip = False
            continue
        if a in ("--tree-file", "--allow"):
            skip = True
        elif a not in KNOWN_ARGS:
            out.append(a)
    return out


def main():
    bad = unknown_args(sys.argv[1:])
    if bad:
        print(f"build_index: unknown argument(s) {bad}; refusing "
              "(known: --check, --check-head, --tree-file FILE, --allow PATH, --selftest)")
        return 2
    if "--selftest" in sys.argv:
        return selftest()
    if "--check-head" in sys.argv:
        if "--tree-file" not in sys.argv:
            print("build_index --check-head: requires --tree-file <fresh tree.json> "
                  "(head inputs); refusing unproven base")
            return 2
        if "--check" not in sys.argv:
            sys.argv.append("--check")
    if "--tree-file" in sys.argv:
        tf = sys.argv[sys.argv.index("--tree-file") + 1]
        allow = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--allow"]
        try:
            data = json.loads(open(tf).read())
            entries = data.get("entries") or data.get("tree") or []
        except Exception as e:
            print(f"build_index --tree-file: unreadable {tf}: {e}")
            return 2
        if not entries:
            print("build_index --tree-file: no tree entries; refusing unproven base")
            return 2
        div = tree_divergences(ROOT, entries, allow)
        if div:
            print("build_index: INDEX base diverges from fresh git tree; refusing:")
            for d in div:
                print("  " + d)
            return 1
        print("build_index: INDEX inputs match fresh git tree")
        # queueR88 plant: --tree-file build returned 0 here without writing
        # INDEX.md (gate passed, census silently stale). Fall through to
        # build/write (or --check compare) below.
    s = build(ROOT)
    idx = ROOT / "INDEX.md"
    if "--check" in sys.argv:
        if not idx.exists() or idx.read_text() != s:
            print("build_index --check: INDEX.md is stale; run python3 build_index.py")
            return 1
        print("build_index --check: INDEX.md is current")
        return 0
    idx.write_text(s)
    print(f"build_index: wrote INDEX.md ({s.count('](') } types)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
