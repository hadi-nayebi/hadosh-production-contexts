#!/usr/bin/env python3
"""diff_to_rows.py — propagate an upstream transcript/desc diff into rows.

NS-DIFF-TO-ROWS (row 22823, NORTHSTAR-GAP gap b: "No tool turns a transcript
diff or a PDF panel diff into downstream rows. Propagation is 0% automated.")

Given an old and a new TRANSCRIPT_LOCKED.md (or unit PDF desc.md), list the
changed line ids (beats added / removed / narration changed / visual-only
changed) and print (dry run, default) or mint (--write, via rowmint.py)
exactly one row per affected compartment x layer:

  layer        family  lane     target_file
  audio-take   AUD     noema    plans/context/<beat>.md (compartment record)
  caption      TX      noema    plans/context/<beat>.md (compartment record)
  pdf-balloon  UPDF    context  newest plans/context/units/unit-NN/desc_v*.json
                                (fallback: the unit's REF.md, else beat file)
  shared-pack  REF     context  plans/shared/TRANSCRIPT_LOCKED_ALL.md

A narration change (or an added/removed beat) affects all four layers.
A visual-only change (table Visual column) affects only pdf-balloon.
Every row carries lane, target_file, claim_path and src (new file + beat,
with the old/new wording in the body), so it is claimable from lane_queue.py
with no hand-minting. Duplicate ids are refused by rowmint and reported as
skipped, never overwritten.

Parsed line formats (anything else is prose and ignored):
  | B101.0a | narration | visual |        (unit transcript table)
  - **B001**: narration                   (shared pack / locked list)
  - **B009 s1**: narration                (split beat)
  B001: narration                         (desc.md plain)

Usage:
  diff_to_rows.py OLD NEW [--unit NN] [--write] [--json]
  diff_to_rows.py --test
Exit: 0 ok (incl. no changes), 2 usage / unreadable input, 1 test failure.
"""
import glob
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(HERE)

BEAT = r"B\d+(?:\.\d+[a-z]?)?(?:\s*s\d+)?"
TABLE = re.compile(rf"^\|\s*({BEAT})\s*\|([^|]*)\|([^|]*)\|")
LIST = re.compile(rf"^-\s+\*\*({BEAT})\*\*:\s*(.*)$")
PLAIN = re.compile(rf"^({BEAT}):\s+(.*)$")


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def parse(path):
    """Return {line_id: (narration, visual)} for beat lines in a file."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            m = TABLE.match(line)
            if m:
                lid, narration, visual = m.group(1), norm(m.group(2)), norm(m.group(3))
            else:
                m = LIST.match(line) or PLAIN.match(line)
                if not m:
                    continue
                lid, narration, visual = m.group(1), norm(m.group(2)), ""
            lid = norm(lid)
            if lid in out:
                print(f"warning: {path}: duplicate line id {lid}, keeping last",
                      file=sys.stderr)
            out[lid] = (narration, visual)
    return out


def beat_of(line_id):
    """B009 s1 -> B009 (the compartment); B101.0a stays B101.0a."""
    return line_id.split()[0]


def id_part(line_id):
    """B101.0a -> B101-0A ; B009 s1 -> B009-S1 (rowmint id charset)."""
    return re.sub(r"[^A-Z0-9]+", "-", line_id.upper()).strip("-")


def unit_of(*paths):
    for p in paths:
        m = re.search(r"unit-(\d+)", p)
        if m:
            return int(m.group(1))
    return None


def pdf_target(unit, beat):
    if unit is not None:
        udir = os.path.join(PLANS, "context", "units", f"unit-{unit:02d}")
        descs = sorted(glob.glob(os.path.join(udir, "desc_v*.json")))
        if descs:
            return os.path.relpath(descs[-1], PLANS).replace(os.sep, "/")
        ref = os.path.join(udir, "REF.md")
        if os.path.exists(ref):
            return f"context/units/unit-{unit:02d}/REF.md"
    return f"context/{beat}.md"


# layer -> (family, lane, owner, done-measurable)
LAYERS = {
    "audio-take": ("AUD", "noema", "noema",
                   "beat compartment take speaks the new wording (ASR/ear check)"),
    "caption": ("TX", "noema", "noema",
                "caption text == new narration for the beat"),
    "pdf-balloon": ("UPDF", "context", "ravi",
                    "unit PDF balloon text == new narration for the beat"),
    "shared-pack": ("REF", "context", "ravi",
                    "shared/TRANSCRIPT_LOCKED_ALL.md line == new narration "
                    "(sharedpack_check.py exit 0)"),
}


def target_for(layer, unit, beat):
    if layer in ("audio-take", "caption"):
        return f"context/{beat}.md"
    if layer == "pdf-balloon":
        return pdf_target(unit, beat)
    return "shared/TRANSCRIPT_LOCKED_ALL.md"


def diff_rows(old_path, new_path, unit=None):
    """Return (changes, rows). changes: [(line_id, kind)]; rows: [dict]."""
    old, new = parse(old_path), parse(new_path)
    if unit is None:
        unit = unit_of(new_path, old_path)
    changes, rows = [], []
    for lid in sorted(set(old) | set(new),
                      key=lambda x: (beat_of(x), x)):
        o, n = old.get(lid), new.get(lid)
        # Visual compares only when both formats carry one (table vs list:
        # a missing Visual column is unknown, not a change).
        if o and n and o[0] == n[0] and (not o[1] or not n[1] or o[1] == n[1]):
            continue
        if o is None:
            kind, layers = "added", list(LAYERS)
        elif n is None:
            kind, layers = "removed", list(LAYERS)
        elif o[0] != n[0]:
            kind, layers = "narration-changed", list(LAYERS)
        else:
            kind, layers = "visual-only", ["pdf-balloon"]
        changes.append((lid, kind))
        beat = beat_of(lid)
        for layer in layers:
            fam, lane, owner, done = LAYERS[layer]
            rows.append({
                "id": f"DIFF-{id_part(lid)}-{layer.split('-')[0].upper()}",
                "family": fam, "beat": beat, "line_id": lid, "layer": layer,
                "lane": lane, "owner": owner, "kind": kind,
                "target_file": "plans/" + target_for(layer, unit, beat),
                "claim_path": f"lane_queue.py {lane} -> claim; done = {done}",
                "src": f"{new_path}#{lid} (was {old_path})",
                "old": o[0] if o else None, "new": n[0] if n else None,
            })
    return changes, rows


def mint_rows(rows, jobs_dir=None):
    """Mint each row via rowmint.py; return (minted, skipped)."""
    sys.path.insert(0, HERE)
    import rowmint
    minted, skipped = [], []
    for r in rows:
        try:
            n = rowmint.mint(r["id"], r["family"], r["beat"], r["owner"],
                             status="pending", d=jobs_dir)
        except SystemExit as e:  # duplicate id / malformed: skip, never clobber
            skipped.append((r["id"], f"rowmint exit {e.code}"))
            continue
        d = jobs_dir or os.path.join(PLANS, "jobs", "ctx")
        path = os.path.join(d, f"{n}.md")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        extra = (f"lane: {r['lane']}\nlayer: {r['layer']}\ntier: T1\n"
                 f"target_file: \"{r['target_file']}\"\n"
                 f"claim_path: \"{r['claim_path']}\"\n"
                 f"src: \"{r['src']}\"\n")
        text = text.replace("---\n# ", extra + "---\n# ", 1)
        text += (f"\nUpstream {r['kind']} at {r['line_id']} "
                 f"(diff_to_rows.py, NS-DIFF-TO-ROWS).\n"
                 f"- old: {r['old']!r}\n- new: {r['new']!r}\n"
                 f"Update the {r['layer']} layer to the new wording; "
                 f"done = {r['claim_path'].split('done = ', 1)[1]}.\n")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        minted.append((r["id"], n, path))
    return minted, skipped


def report(old_path, new_path, changes, rows):
    lines = [f"diff_to_rows: {old_path} -> {new_path}",
             f"changed line ids ({len(changes)}): "
             + (", ".join(f"{lid} [{kind}]" for lid, kind in changes) or "none"),
             f"rows ({len(rows)}):"]
    for r in rows:
        lines.append(f"  {r['id']} family={r['family']} beat={r['beat']} "
                     f"layer={r['layer']} lane={r['lane']} owner={r['owner']}")
        lines.append(f"    target_file: {r['target_file']}")
        lines.append(f"    claim_path: {r['claim_path']}")
        lines.append(f"    src: {r['src']}")
    return "\n".join(lines)


def selftest():
    fails = []

    def check(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'} {name}" + (f" {detail}" if detail else ""))
        if not cond:
            fails.append(name)

    with tempfile.TemporaryDirectory() as td:
        old_p, new_p = os.path.join(td, "old.md"), os.path.join(td, "new.md")
        with open(old_p, "w") as fh:
            fh.write("# t\n| Beat | Narration | Visual |\n|---|---|---|\n"
                     "| B001 | Hello world. | a boat |\n"
                     "| B002 | Unchanged line. | a house |\n")
        # Planted 1-line change: B001 narration only.
        with open(new_p, "w") as fh:
            fh.write("# t\n| Beat | Narration | Visual |\n|---|---|---|\n"
                     "| B001 | Hello brave world. | a boat |\n"
                     "| B002 | Unchanged line. | a house |\n")
        changes, rows = diff_rows(old_p, new_p, unit=1)
        expected = ["DIFF-B001-AUDIO", "DIFF-B001-CAPTION",
                    "DIFF-B001-PDF", "DIFF-B001-SHARED"]
        check("planted 1-line change -> changed ids == [B001]",
              changes == [("B001", "narration-changed")], str(changes))
        check("planted 1-line change -> exactly the 4 layer rows",
              [r["id"] for r in rows] == expected, str([r["id"] for r in rows]))
        check("every row carries lane/target_file/claim_path/src",
              all(r["lane"] and r["target_file"] and r["claim_path"] and r["src"]
                  for r in rows))
        check("lanes: audio/caption noema, pdf/shared context",
              [r["lane"] for r in rows] == ["noema", "noema", "context", "context"])
        # Identical files -> nothing.
        changes, rows = diff_rows(old_p, old_p, unit=1)
        check("identical files -> 0 changes, 0 rows", changes == [] and rows == [])
        # Visual-only -> pdf-balloon only.
        with open(new_p, "w") as fh:
            fh.write("| B001 | Hello world. | a bigger boat |\n"
                     "| B002 | Unchanged line. | a house |\n")
        changes, rows = diff_rows(old_p, new_p, unit=1)
        check("visual-only -> exactly 1 pdf-balloon row",
              [r["id"] for r in rows] == ["DIFF-B001-PDF"], str(changes))
        # Added beat (list format) -> 4 rows; --write mints into a scratch dir.
        with open(new_p, "w") as fh:
            fh.write("- **B001**: Hello world.\n- **B002**: Unchanged line.\n"
                     "- **B003**: Brand new beat.\n")
        changes, rows = diff_rows(old_p, new_p, unit=1)
        check("added beat -> [B003 added], 4 rows",
              changes == [("B003", "added")] and len(rows) == 4, str(changes))
        jobs = os.path.join(td, "jobs"); os.mkdir(jobs)
        minted, skipped = mint_rows(rows, jobs_dir=jobs)
        check("--write mints 4 rows via rowmint, 0 skipped",
              len(minted) == 4 and not skipped, f"minted={minted} skipped={skipped}")
        body = open(minted[0][2]).read() if minted else ""
        check("minted row carries lane/target_file/claim_path/src in front matter",
              all(k in body for k in ("lane: noema", "target_file:", "claim_path:", "src:")))
        minted2, skipped2 = mint_rows(rows, jobs_dir=jobs)
        check("re-mint same ids -> all skipped, none overwritten",
              minted2 == [] and len(skipped2) == 4)
    print("diff_to_rows --test:", "FAIL " + ", ".join(fails) if fails else "ALL PASS")
    return 1 if fails else 0


def main(argv):
    if argv == ["--test"]:
        return selftest()
    write = "--write" in argv
    as_json = "--json" in argv
    unit = None
    if "--unit" in argv:
        i = argv.index("--unit"); unit = int(argv[i + 1]); del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    old_path, new_path = args
    try:
        changes, rows = diff_rows(old_path, new_path, unit=unit)
    except OSError as e:
        print(f"diff_to_rows: {e}", file=sys.stderr)
        return 2
    if as_json:
        print(json.dumps({"changes": changes, "rows": rows}, indent=1))
    else:
        print(report(old_path, new_path, changes, rows))
    if write:
        minted, skipped = mint_rows(rows)
        for rid, n, path in minted:
            print(f"minted {rid} row {n} {path}")
        for rid, why in skipped:
            print(f"skipped {rid}: {why} (already minted?)")
    else:
        print("(dry run — pass --write to mint via rowmint.py)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
