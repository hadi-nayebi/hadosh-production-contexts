#!/usr/bin/env python3
"""C458 / A-1054: Hadi feedback scope gate.

Hadi 2026-12-18 20:17/20:34: a note on a specific panel/unit stays with
that unit; only generally-worded feedback carries across units. Until
now that was prose only. This gate makes it checkable:

  feedback_scope.py scan [--plans DIR] [--root DIR ...] [--report-only]
      List Hadi feedback notes and report every note lacking a scope
      tag. A tag is a line anywhere in the note:
          scope: general
          scope: unit:U8
          scope: units:U1,U2        (a named set of units, e.g. Hadi scoring
                                     U1+U2 together; covers exactly those)
          scope: part:U8-P30        (a panel/beat/part id; never general)
      Exit 1 if any note is untagged or carries an invalid scope value
      (--report-only: always exit 0). Existing notes are never edited;
      an untagged note under context/units/unit-<n>/ is reported with
      its inferred unit as a tagging hint, but still counts untagged.
      Default discovery (real locations, verified 2026-12-19; there is
      no _hadi_feedback/ dir in the plans tree yet, but one is picked
      up automatically if created):
          <plans>/_hadi_feedback/*.md
          <plans>/context/_hadi_feedback/*.md
          <plans>/context/HADI_*.md
          <plans>/context/units/unit-*/HADI*.md
      --root DIR instead scans DIR recursively for *.md (fixtures,
      a future _hadi_feedback tree, ...).

  feedback_scope.py brief-check --unit U9 (--brief FILE | --brief-text TEXT)
                     [--part U9-P3] [--plans DIR] [--root DIR ...]
      Refuse (exit 3) a worker brief that cites a feedback note whose
      scope does not cover the target unit: a unit:U8 / part:U8-P30 note
      cited for U9 is refused; general, same-unit and same-part citations
      pass. An untagged note is refused wherever cited (C458 closure
      2026-12-19: tagging is the gate, inference is only a hint). A bare
      basename shared by several notes (HADI_DESCRIPTION.md in unit-09
      and unit-10) is refused as ambiguous; cite the unit path.
      Wired into the mint path as mint_critique C76 (audit of every open
      instance: objective/title/source paths/brief+prompt files).
      Citations are note filenames (or paths ending in them) appearing
      in the brief text. Exit 0 = brief clean, 2 = usage.

  feedback_scope.py selftest
      Planted fixtures: untagged note flagged, invalid scope flagged,
      cross-unit citation refused, same-unit/general/same-part pass,
      untagged-unknown citation refused. No network, temp dirs only.
"""
import os, re, sys, tempfile

SCOPE_RE = re.compile(r"^scope:\s*(\S+)\s*$", re.M)
SCOPE_OK = re.compile(r"^(general|unit:U(\d{1,2})|units:U\d{1,2}(,U\d{1,2})+|part:([A-Za-z0-9][A-Za-z0-9._-]*))$")
UNIT_IN_PATH = re.compile(r"unit-(\d{1,2})(?:/|$)")
UNIT_IN_NAME = re.compile(r"(?:^|[-_])U(\d{1,2})(?:[-_.]|$)")


def parse_scope(text):
    """-> (scope_str|None, error|None). scope_str: 'general'|'unit:U8'|'part:<id>'"""
    m = SCOPE_RE.search(text)
    if not m:
        return None, None
    val = m.group(1)
    if not SCOPE_OK.match(val):
        return None, f"invalid scope value {val!r} (want general|unit:U<n>|units:U<n>,U<m>|part:<id>)"
    if val.startswith("units:"):
        us = sorted({int(x[1:]) for x in val[6:].split(",")})
        if len(us) < 2:
            return None, f"invalid scope value {val!r} (units: needs 2+ distinct units; use unit:U<n>)"
        val = "units:" + ",".join("U%d" % u for u in us)
    elif val.startswith("unit:"):
        val = "unit:U%d" % int(val[6:])
    return val, None


def infer_unit(path):
    """Unit a note evidently belongs to, from its path/filename, or None."""
    m = UNIT_IN_PATH.search(path.replace(os.sep, "/"))
    if m:
        return int(m.group(1))
    m = UNIT_IN_NAME.search(os.path.basename(path))
    return int(m.group(1)) if m else None


def discover(plans=None, roots=None):
    """Feedback note paths. roots: recursive *.md scan; else plans layout."""
    if roots:
        out = []
        for r in roots:
            for dp, _dn, fn in os.walk(r):
                out += [os.path.join(dp, f) for f in fn if f.endswith(".md")]
        return sorted(out)
    plans = plans or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    plans = os.path.normpath(plans)
    out = []
    for sub in ("_hadi_feedback", os.path.join("context", "_hadi_feedback")):
        d = os.path.join(plans, sub)
        if os.path.isdir(d):
            out += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".md")]
    ctx = os.path.join(plans, "context")
    if os.path.isdir(ctx):
        out += [os.path.join(ctx, f) for f in sorted(os.listdir(ctx))
                if f.startswith("HADI") and f.endswith(".md")]
        units = os.path.join(ctx, "units")
        if os.path.isdir(units):
            for u in sorted(os.listdir(units)):
                d = os.path.join(units, u)
                if os.path.isdir(d):
                    out += [os.path.join(d, f) for f in sorted(os.listdir(d))
                            if f.startswith("HADI") and f.endswith(".md")]
    return sorted(out)


def note_scope(path):
    """-> dict(path, scope, error, inferred_unit). Unreadable = error."""
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError as e:
        return dict(path=path, scope=None, error=f"unreadable: {e.strerror or e}",
                    inferred_unit=infer_unit(path))
    scope, err = parse_scope(text)
    return dict(path=path, scope=scope, error=err, inferred_unit=infer_unit(path))


def scan(plans=None, roots=None, report_only=False):
    notes = [note_scope(p) for p in discover(plans, roots)]
    untagged = [n for n in notes if not n["scope"] and not n["error"]]
    bad = [n for n in notes if n["error"]]
    for n in notes:
        if n["error"]:
            print(f"BAD      {n['path']}  {n['error']}")
        elif n["scope"]:
            print(f"tagged   {n['path']}  scope: {n['scope']}")
        else:
            hint = (f"  (inferred unit:U{n['inferred_unit']}; add that tag)"
                    if n["inferred_unit"] else "  (no inferable unit; tag general/unit/part)")
            print(f"UNTAGGED {n['path']}{hint}")
    print(f"feedback notes: {len(notes)}  tagged: {len(notes)-len(untagged)-len(bad)}"
          f"  untagged: {len(untagged)}  bad: {len(bad)}")
    if (untagged or bad) and not report_only:
        print("REFUSED untagged/invalid feedback notes exist (C458: scope tag required)")
        return 1
    return 0


def scope_covers(scope, inferred_unit, target_unit, target_part=None):
    """-> (ok, why). Unknown scope never covers."""
    if scope == "general":
        return True, "general"
    if scope and scope.startswith("units:"):
        us = [int(x[1:]) for x in scope[6:].split(",")]
        if target_unit is None:
            return False, f"scope {scope} cited with no target unit named"
        return (target_unit in us), f"scope {scope} vs target U{target_unit}"
    if scope and scope.startswith("unit:"):
        u = int(scope[6:])
        if target_unit is None:
            return False, f"scope unit:U{u} cited with no target unit named"
        return (u == target_unit), f"scope unit:U{u} vs target U{target_unit}"
    if scope and scope.startswith("part:"):
        pid = scope[5:]
        if target_part and pid == target_part:
            return True, f"same part {pid}"
        m = re.match(r"U(\d{1,2})[-_.]", pid)
        if m and int(m.group(1)) == target_unit and not target_part:
            return False, f"part-scoped {pid} cited for whole unit U{target_unit} (name --part)"
        return False, f"part-scoped {pid} does not cover U{target_unit}" + \
                      (f"/{target_part}" if target_part else "")
    if inferred_unit is not None:
        return False, (f"untagged (inferred unit:U{inferred_unit}); "
                       "scope tag required, untagged never carries")
    return False, "untagged, scope unknown (never carries across units)"


_NOTES_CACHE = {}


def _notes(plans=None, roots=None):
    """note_scope dicts for discover(), cached on path+mtime+size so the
    mint audit can call this per instance without re-reading every note."""
    paths = discover(plans, roots)
    sig = []
    for pth in paths:
        try:
            st = os.stat(pth)
            sig.append((pth, st.st_mtime_ns, st.st_size))
        except OSError:
            sig.append((pth, None, None))
    key = (plans, tuple(roots or ()), tuple(sig))
    if key not in _NOTES_CACHE:
        _NOTES_CACHE.clear()
        _NOTES_CACHE[key] = [note_scope(pth) for pth in paths]
    return _NOTES_CACHE[key]


def brief_violations(brief_text, target_unit, target_part=None,
                     plans=None, roots=None):
    """[(citation, ok, why)] for every feedback note cited in brief_text.
    Citations are note basenames or paths ending in them; a path citation
    (unit-09/HADI_DESCRIPTION.md) resolves that copy, a bare basename
    shared by several notes is ambiguous and refused. Unknown HADI*.md
    citations are refused: they cannot be scope-checked."""
    by_base = {}
    for n in _notes(plans, roots):
        by_base.setdefault(os.path.basename(n["path"]), []).append(n)
    out = []
    for name in sorted(by_base):
        if name not in brief_text:
            continue
        cands = by_base[name]
        if len(cands) > 1:
            cited = [n for n in cands
                     if n["path"].replace(os.sep, "/") in brief_text
                     or "/".join(n["path"].replace(os.sep, "/").split("/")[-2:])
                     in brief_text]
            if len(cited) != 1:
                out.append((name, False,
                            f"ambiguous citation: {len(cands)} notes named "
                            f"{name}; cite the unit path"))
                continue
            cands = cited
        n = cands[0]
        if n["error"]:
            out.append((name, False, n["error"]))
            continue
        ok, why = scope_covers(n["scope"], n["inferred_unit"],
                               target_unit, target_part)
        out.append((name, ok, why))
    for name in sorted(set(re.findall(
            r"[A-Za-z0-9._-]*HADI[A-Za-z0-9._-]*\.md", brief_text))
            - set(by_base)):
        out.append((name, False,
                    "unknown feedback note: cannot scope-check"))
    return out


def brief_check(brief_text, target_unit, target_part=None, plans=None, roots=None):
    rows = brief_violations(brief_text, target_unit, target_part, plans, roots)
    rc = 0
    for name, ok, why in rows:
        print(f"{'ok      ' if ok else 'REFUSED '} brief cites {name}: {why}")
        if not ok:
            rc = 3
    if rc == 0:
        print(f"OK brief for U{target_unit}: {len(rows)} feedback citation(s), all in scope")
    else:
        print("REFUSED C458: unit/part-specific Hadi feedback does not carry "
              "across units; only scope: general does")
    return rc


def selftest():
    with tempfile.TemporaryDirectory() as d:
        def w(rel, body):
            p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w").write(body); return p
        w("unit-08/HADI-U8-NOTE.md", "# fan of languages\nscope: unit:U8\nkeep fan\n")
        w("unit-08/HADI-U8-PART.md", "# panel\nscope: part:U8-P30\nno sphere\n")
        w("HADI-GENERAL.md", "# choreography first\nscope: general\n")
        w("HADI-U1U2-NOTE.md", "# U1 and U2 scored together\nscope: units:U2,U1\n")
        w("unit-09/HADI-U9-UNTAGGED.md", "# no tag here\n")
        w("HADI-MYSTERY.md", "# no tag, no unit\n")
        w("HADI-BADSCOPE.md", "# x\nscope: everywhere\n")
        w("unit-09/HADI_DESCRIPTION.md", "# U9 desc\nscope: unit:U9\n")
        w("unit-10/HADI_DESCRIPTION.md", "# U10 desc\nscope: unit:U10\n")
        import io, contextlib
        def run(fn, *a, **k):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = fn(*a, **k)
            return rc, buf.getvalue()
        rc, out = run(scan, roots=[d])
        cases = [
            ("scan flags untagged+bad, exit 1", rc == 1 and "untagged: 2" in out and "bad: 1" in out),
            ("scan report-only exit 0", run(scan, roots=[d], report_only=True)[0] == 0),
            ("cross-unit citation refused exit 3",
             run(brief_check, "apply HADI-U8-NOTE.md to this unit", 9, roots=[d])[0] == 3),
            ("same-unit citation passes",
             run(brief_check, "apply HADI-U8-NOTE.md", 8, roots=[d])[0] == 0),
            ("units:U1,U2 citation passes U1 and U2, refused U3 (A-1576)",
             run(brief_check, "per HADI-U1U2-NOTE.md", 1, roots=[d])[0] == 0
             and run(brief_check, "per HADI-U1U2-NOTE.md", 2, roots=[d])[0] == 0
             and run(brief_check, "per HADI-U1U2-NOTE.md", 3, roots=[d])[0] == 3),
            ("general citation passes any unit",
             run(brief_check, "per HADI-GENERAL.md", 11, roots=[d])[0] == 0),
            ("part citation cross-unit refused",
             run(brief_check, "per HADI-U8-PART.md", 9, roots=[d])[0] == 3),
            ("part citation same part passes",
             run(brief_check, "per HADI-U8-PART.md", 8, target_part="U8-P30", roots=[d])[0] == 0),
            ("untagged inferred-unit cross-unit refused",
             run(brief_check, "per HADI-U9-UNTAGGED.md", 10, roots=[d])[0] == 3),
            ("untagged inferred-unit same-unit refused (tag required)",
             run(brief_check, "per HADI-U9-UNTAGGED.md", 9, roots=[d])[0] == 3),
            ("untagged unknown-scope citation refused",
             run(brief_check, "per HADI-MYSTERY.md", 9, roots=[d])[0] == 3),
            ("unknown feedback citation refused",
             run(brief_check, "per HADI-NOPE-2099.md", 9, roots=[d])[0] == 3),
            ("brief with no citations passes",
             run(brief_check, "build panels from transcript", 9, roots=[d])[0] == 0),
            ("bare duplicate basename refused ambiguous",
             run(brief_check, "per HADI_DESCRIPTION.md", 9, roots=[d])[0] == 3),
            ("unit-path citation resolves its copy, same unit passes",
             run(brief_check, "per unit-09/HADI_DESCRIPTION.md", 9, roots=[d])[0] == 0),
            ("unit-path citation cross-unit refused",
             run(brief_check, "per unit-09/HADI_DESCRIPTION.md", 10, roots=[d])[0] == 3),
            ("brief_violations API flags cross-unit (mint C76 path)",
             any(not ok for _n, ok, _w in brief_violations(
                 "apply HADI-U8-NOTE.md", 9, roots=[d]))),
            ("brief_violations API clean on general",
             all(ok for _n, ok, _w in brief_violations(
                 "per HADI-GENERAL.md", 12, roots=[d]))),
        ]
        for name, ok in cases:
            print(("PASS " if ok else "FAIL ") + name)
        if not all(ok for _n, ok in cases):
            print("SELFTEST FAIL"); return 1
        print(f"SELFTEST PASS ({len(cases)} cases)"); return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 0 if argv else 2
    cmd, args = argv[0], argv[1:]
    opts, roots, i = {}, [], 0
    while i < len(args):
        a = args[i]
        if a == "--report-only":
            opts["report_only"] = True; i += 1
        elif a == "--root" and i + 1 < len(args):
            roots.append(args[i + 1]); i += 2
        elif a in ("--plans", "--unit", "--part", "--brief", "--brief-text") and i + 1 < len(args):
            if a in opts:
                print(f"REFUSED duplicate {a}"); return 2
            opts[a] = args[i + 1]; i += 2
        else:
            print(f"REFUSED unknown/incomplete arg {a!r}"); return 2
    if cmd == "selftest":
        return selftest() if not args else 2
    if cmd == "scan":
        return scan(opts.get("--plans"), roots or None, bool(opts.get("report_only")))
    if cmd == "brief-check":
        m = re.fullmatch(r"U(\d{1,2})", opts.get("--unit", ""))
        if not m or ("--brief" in opts) == ("--brief-text" in opts):
            print("REFUSED brief-check needs --unit U<n> and exactly one of --brief/--brief-text")
            return 2
        if "--brief" in opts:
            try:
                text = open(opts["--brief"], encoding="utf-8", errors="replace").read()
            except OSError as e:
                print(f"REFUSED brief unreadable: {e.strerror or e}"); return 2
        else:
            text = opts["--brief-text"]
        return brief_check(text, int(m.group(1)), opts.get("--part"),
                           opts.get("--plans"), roots or None)
    print(f"REFUSED unknown command {cmd!r} (scan|brief-check|selftest)"); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
