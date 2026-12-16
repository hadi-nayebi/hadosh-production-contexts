#!/usr/bin/env python3
"""skill_lint.py — DRAFT D32 (Hadi 2026-12-16 13:21-13:22; Noema's view owed, not wired into any gate yet).

Hadi: "Don't create unnecessary bias by the skills ... only bias for bad or low quality aspects of it."
      "It's a one-sided bias it doesn't reduce variability but it constrains some variability."

A skill line may do exactly one of two things:
  - floor:    forbid a defect. Must say what is refused (never/no/not/reject/fail/refuse...) and cite a
              bad example:  `bad: <path or run id>`.
  - decision: carry a choice Hadi (or an approved unit) already made. Must cite its source:
              `std: <id in context/STANDARDS.draft.json>` or `Hadi YYYY-MM-DD HH:MM`.
Anything else is refused. A line that asks the worker to copy/match a look ("match the warm brown
palette of U1", "in the style of Unit 5") narrows legitimate variation and is refused unless it is a
decision carrying a std id or a timed Hadi source (e.g. thirteen arrows = std V1).

Scope: every non-empty line after the first `## ` heading, except headings, blank lines and lines
starting with `>` (quoted examples / notes for humans that are NOT injected).

usage: skill_lint.py <skill.md> [--standards <STANDARDS.json>]    exit 0 clean, 1 refused lines
       skill_lint.py --selftest
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STD_DEFAULT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "context", "STANDARDS.draft.json"))

NEG = re.compile(r"\b(never|no|not|refuse[sd]?|reject(s|ed)?|fail(s|ed)?|forbid(den)?|without|don't|cannot)\b", re.I)
BAD = re.compile(r"\bbad:\s*\S+")
STD = re.compile(r"\bstd:\s*([A-Z]\d+)")
HADI = re.compile(r"\bHadi\s+20\d\d-\d\d-\d\d\s+\d\d:\d\d")
NARROW = re.compile(r"\b(match(es|ing)?|copy|copies|imitate|same (look|palette|style|colou?rs?|framing)|"
                    r"in the style of|look(s)? like (u|unit)\s*\d|palette of|keep (the|their) (look|style))\b", re.I)


def load_ids(path):
    try:
        d = json.load(open(path))
    except Exception:
        return set()
    ids = set()
    def walk(x):
        if isinstance(x, dict):
            if "id" in x: ids.add(str(x["id"]))
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(d)
    return ids


def lint_line(line, ids):
    s = line.strip()
    body = s[2:].strip() if s.startswith("- ") else s
    m = re.match(r"(floor|decision):\s*(.*)", body, re.I)
    if not m:
        return "not tagged floor:/decision:"
    kind, text = m.group(1).lower(), m.group(2)
    if kind == "floor":
        if not NEG.search(text): return "floor line does not forbid anything"
        if not BAD.search(text): return "floor line cites no bad example (bad: <path|run>)"
        if NARROW.search(text): return "floor line asks to copy/match a look (narrows variation)"
        return None
    std = STD.findall(text)
    if std:
        unknown = [i for i in std if ids and i not in ids]
        if unknown: return f"decision cites unknown std id(s) {unknown}"
        return None
    if HADI.search(text):
        return None
    if NARROW.search(text): return "copy/match-a-look line without a std id or timed Hadi source (narrows variation)"
    return "decision line cites no source (std: <id> or 'Hadi YYYY-MM-DD HH:MM')"


def lint_text(text, ids):
    out, started = [], False
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "): started = True; continue
        if not started or not line.strip() or line.lstrip().startswith(("#", ">")): continue
        why = lint_line(line, ids)
        if why: out.append((n, why, line.strip()))
    return out


def selftest():
    ids = {"V1", "V5"}
    doc = "\n".join([
        "# T", "intro prose is fine before the first section", "## Lines",
        "- floor: never seal an image whose frame is split into sub-panels. bad: job_instances/PDF-PANEL-IMAGE-U8S3P4-ravi",
        "- decision: every local space shows thirteen arrows. std: V1",
        "- match the warm brown palette of U1",
    ])
    got = lint_text(doc, ids)
    assert [n for n, _, _ in got] == [6], got                       # only the copy-this-look line refused
    assert lint_line("- decision: match the warm brown palette of U1", ids)            # untagged narrowing, as decision
    assert lint_line("- floor: match the U1 palette, no grey. bad: x", ids)            # narrowing hidden in a floor
    assert lint_line("- floor: dark void behind the subject. bad: x", ids)             # floor that forbids nothing
    assert lint_line("- floor: never typed captions under panels", ids)                # floor without bad example
    assert lint_line("- decision: thirteen arrows. std: V99", ids)                     # unknown std id
    assert lint_line("- decision: arrows straight in local views. Hadi 2026-12-14 14:26", ids) is None
    print("skill_lint selftest 7/7 OK")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--selftest": selftest(); sys.exit(0)
    if not a: print(__doc__); sys.exit(2)
    std = a[a.index("--standards") + 1] if "--standards" in a else STD_DEFAULT
    res = lint_text(open(a[0]).read(), load_ids(std))
    for n, why, l in res: print(f"REFUSED L{n}: {why}: {l[:140]}")
    print(f"{a[0]}: {len(res)} refused")
    sys.exit(1 if res else 0)
