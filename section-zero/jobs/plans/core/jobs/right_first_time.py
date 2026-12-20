#!/usr/bin/env python3
"""right_first_time.py -- deterministic gate before a minted job is CLAIMABLE.

Concept C446, ask A-483. Hadi 2026-12-17 16:56: "Stop fucking producing
garbage to fix later... Do the things in the first time right... in the most
objectively correct way"; 2026-12-17 14:52: a flawed batch is deleted whole
and the condition added as a gate before reminting; 2026-12-17 01:30:
create -> criticize -> update at least twice before anything goes out.
Until now that was prose: critique (test rounds) and landed-pin checks
existed in pieces, but nothing bound all four conditions at the CLAIMABLE
flip, and the flaw condition that deleted a batch lived only in the
INVALIDATED history line of the deleted copies.

The four conditions, checked by errors() on the instance front matter:
 1. Inputs: every named source input exists, and where it carries a pin
    (git blob sha) the bytes supplied hash to that pin -- the input passes
    its checker. Every deliverable carries a non-empty proof `check`.
 2. Exactly one owner/lane: `owner` and `default_lane` are each one
    non-empty name (a list of two owners, or none, refuses).
 3. Critique record of >=2 passes: mint_critique.critique_ok (pass 1 plus
    an independent pass >=2, distinct critics, newest clean/fixed).
    EVERY minted job, production included (Hadi 2026-12-17 01:30 binds
    everything created; tightened 2026-12-19): critique_ok's own
    production exemption does not apply here. Graduated production keeps
    its side-chat review of the run as well -- that reviews the output,
    this critiques the mint before it is claimable.
 4. Flaw condition: core/jobs/_flaw_conditions.json records, per type, the
    condition that deleted that type's last flawed batch. The instance must
    carry `flaw_checks:` naming each recorded condition with the check that
    now guards it. A type with no recorded deleted batch must still carry
    the field explicitly (`flaw_checks: []` + `flaw_condition:
    none-recorded`, stamped at mint) -- an absent field is unproven, never
    a pass.

Hooks: jobs.mint stamps flaw_checks from the registry; jobs.readiness and
jobs.reactivate refuse the CLAIMABLE flip while errors() is non-empty;
batch_gate rule 42 refuses landing an instance entering CLAIMABLE with
errors (covers hand/batch flips that bypass jobs.py).

Usage: right_first_time.py --selftest | check <instance.md> | stamp <instance.md>
Exit 0 = ok, 3 = refused (reasons on stderr), 2 = usage.
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY_NAME = "_flaw_conditions.json"


def _registry_paths():
    roots = [os.path.join(HERE, "..", ".."), HERE, os.getcwd(),
             os.path.join(os.getcwd(), "plans"),
             os.path.expanduser("~/workspace/section-zero/polish/plans")]
    out = []
    out.append(os.path.join(HERE, REGISTRY_NAME))
    for r in roots:
        out.append(os.path.normpath(os.path.join(r, "core", "jobs", REGISTRY_NAME)))
        out.append(os.path.normpath(os.path.join(r, "plans", "core", "jobs", REGISTRY_NAME)))
    return out


def load_registry(text=None):
    """{type_id: [{name, condition, evidence}]}; {} when unreadable.

    text: registry JSON supplied by the caller (batch_gate passes the
    manifest copy so a registry update binds in the same landing)."""
    if text is None:
        for p in _registry_paths():
            if os.path.isfile(p):
                try:
                    text = open(p).read()
                    break
                except OSError:
                    continue
    if not text:
        return {}
    try:
        d = json.loads(text)
    except Exception:
        return {}
    types = d.get("types") if isinstance(d, dict) else None
    return types if isinstance(types, dict) else {}


def stamp(fm, registry=None):
    """Write flaw_checks (and flaw_condition when none recorded) into fm.

    Called by jobs.mint so every new mint carries the named checks for its
    type's last deleted flawed batch, or the explicit none-recorded mark."""
    reg = load_registry() if registry is None else registry
    conds = reg.get(str(fm.get("type_id") or "")) or []
    fm["flaw_checks"] = [{"name": c["name"], "check": c["check"]}
                         for c in conds if isinstance(c, dict)
                         and c.get("name") and c.get("check")]
    if fm["flaw_checks"]:
        fm.pop("flaw_condition", None)
    else:
        fm["flaw_condition"] = "none-recorded"
    return fm


def _blob_sha(data):
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _critique_ok(fm):
    """critique_ok with NO production exemption: every minted job needs
    >=2 critique passes before CLAIMABLE (Hadi 01:30). critique_ok itself
    returns True for run_kind != test, so judge a copy as a test round --
    same independence/verdict rules, no run_kind escape. Fail closed."""
    try:
        sys.path.insert(0, HERE)
        import mint_critique
        judged = dict(fm, run_kind="test")
        return mint_critique.critique_ok(judged)
    except Exception:
        return False  # fail closed, every run_kind


# C313/A-1237 mint-time shell-parse gate. mint_critique C70 audits the
# same fault and pass 2 refuses clean over it, but neither bound the
# mint itself nor a hand/batch flip to CLAIMABLE: REG11 (both copies)
# reached workers with balloons_effects_briefs exit 2 while the other
# checks exited 0. This is the one parse rule every door shares:
# jobs.mint (refuses the mint), jobs.readiness/reactivate and
# batch_gate rule 42 (refuse entering CLAIMABLE), batch_gate rule 45
# (refuses landing a new mint or a CLAIMABLE flip). Fail closed.
_BASH_N_CACHE = {}
def shell_parse_error(check):
    """'' when `check` shell-parses under bash -n, else the error line."""
    if check not in _BASH_N_CACHE:
        try:
            r = subprocess.run(["bash", "-n"], input=check, text=True,
                               capture_output=True, timeout=10)
            err = "" if r.returncode == 0 else \
                f"bash -n exit {r.returncode}: {(r.stderr.strip().splitlines() or [''])[0][:160]}"
        except Exception as e:   # fail closed: unparseable-by-us is not clean
            err = f"bash -n could not run: {type(e).__name__}: {e}"
        _BASH_N_CACHE[check] = err
    return _BASH_N_CACHE[check]


def deliverable_check_errors(fm):
    """Refusals for deliverable checks that do not shell-parse.

    Each refusal names the exact offending command verbatim so the
    minter fixes the type quoting (or the fill) and remints; an
    unfilled <placeholder> fails parse too and is the same class.
    Empty/missing checks stay with the no-proof-check refusal."""
    iid = fm.get("instance_id") or fm.get("type_id") or "instance"
    errs = []
    for d in fm.get("deliverables") or []:
        if not isinstance(d, dict):
            continue
        check = str(d.get("check") or "")
        if not check.strip():
            continue
        err = shell_parse_error(check)
        if err:
            errs.append(
                f"right-first-time: {iid} deliverable "
                f"{d.get('kind') or d.get('path') or '?'} check does not "
                f"shell-parse ({err}); exact offending command: {check} "
                f"-- fix the type check quoting / fill, bump version, "
                f"remint; never hand-repair the instance check (C313/A-1237)")
    return errs


def errors(fm, exists, contents=None, registry=None):
    """Right-first-time refusals for fm entering CLAIMABLE ([] = pass).

    exists(path)->bool for named inputs; contents: optional {path: text}
    of input bytes supplied, pin-checked when present. Source paths are
    plans/-relative; exists/contents keys must use the same spelling the
    caller resolves (batch_gate passes repo paths via its own adapter)."""
    errs = []
    iid = fm.get("instance_id") or fm.get("type_id") or "instance"
    # 1. inputs exist and pass their pin checker; deliverables checked
    src = fm.get("source")
    if not isinstance(src, list) or not src:
        errs.append(f"right-first-time: {iid} names no source inputs "
                    f"(inputs exist+pass is unproven)")
    else:
        for s in src:
            if not isinstance(s, dict) or not str(s.get("path") or "").strip():
                errs.append(f"right-first-time: {iid} source entry without "
                            f"a path: {s!r}")
                continue
            p = str(s["path"]).strip()
            if not exists(p):
                errs.append(f"right-first-time: {iid} input {p} does not "
                            f"exist (mint on real inputs, never garbage "
                            f"to fix later)")
                continue
            pin = str(s.get("sha") or "").strip()
            if pin and contents is not None and p in contents:
                got = _blob_sha(contents[p])
                if got != pin:
                    errs.append(f"right-first-time: {iid} input {p} fails "
                                f"its pin checker (pinned {pin[:12]}, "
                                f"bytes hash {got[:12]}; repin at mint "
                                f"or remint on the real input)")
    for d in fm.get("deliverables") or []:
        if isinstance(d, dict) and not str(d.get("check") or "").strip():
            errs.append(f"right-first-time: {iid} deliverable "
                        f"{d.get('kind') or d.get('path') or '?'} carries "
                        f"no proof check")
    errs += deliverable_check_errors(fm)  # C313/A-1237 shell-parse
    # 2. exactly one owner/lane
    for field in ("owner", "default_lane"):
        v = fm.get(field)
        if isinstance(v, (list, tuple)):
            errs.append(f"right-first-time: {iid} {field} names "
                        f"{len(v)} owners/lanes {list(v)!r} (exactly one "
                        f"owner/lane per job)")
        elif not str(v or "").strip():
            errs.append(f"right-first-time: {iid} {field} missing "
                        f"(exactly one owner/lane must be named)")
    # 3. critique record >=2 passes, EVERY run_kind (production included)
    if not _critique_ok(fm):
        n = len(fm.get("critique") or []) if isinstance(
            fm.get("critique"), list) else 0
        errs.append(f"right-first-time: {iid} critique record does not "
                    f"prove >=2 passes ({n} recorded; create -> criticize "
                    f"-> update twice before CLAIMABLE)")
    # 4. flaw condition of the type's last deleted batch, as named checks
    reg = load_registry() if registry is None else registry
    conds = [c for c in reg.get(str(fm.get("type_id") or "")) or []
             if isinstance(c, dict) and c.get("name")]
    fc = fm.get("flaw_checks")
    if not isinstance(fc, list):
        errs.append(f"right-first-time: {iid} carries no flaw_checks "
                    f"(the condition that deleted the last flawed "
                    f"{fm.get('type_id')} batch must ride as a named "
                    f"check; mint stamps it, stamp <instance> repairs "
                    f"a pre-gate mint)")
    else:
        named = {str(c.get("name")): str(c.get("check") or "").strip()
                 for c in fc if isinstance(c, dict)}
        for c in conds:
            if not named.get(str(c["name"])):
                errs.append(f"right-first-time: {iid} missing flaw check "
                            f"{c['name']!r} ({c.get('condition', '')}; "
                            f"deleted batch condition must be a named "
                            f"check before CLAIMABLE)")
        if not conds and not fc and fm.get("flaw_condition") != "none-recorded":
            errs.append(f"right-first-time: {iid} flaw_checks empty "
                        f"without flaw_condition: none-recorded "
                        f"(explicit mark, never an absent field)")
    return errs


def _read_fm(path):
    import yaml
    text = open(path).read()
    fm = yaml.safe_load(text.split("---", 2)[1]) or {}
    body = text.split("---", 2)[2] if text.count("---") >= 2 else ""
    return fm, body


def selftest():
    ok = 0
    reg = {"PDF-SEG-DRAFT": [{"name": "segments-sha-matches-panel-list",
                              "condition": "segments_sha of another unit",
                              "check": "segments_sha == blob(panel_list)"}]}
    pin = _blob_sha("input bytes\n")
    clean = {
        "instance_id": "PDF-SEG-DRAFT-U99-ravi-R1", "type_id": "PDF-SEG-DRAFT",
        "run_kind": "test", "owner": "lane", "default_lane": "builder",
        "minted_by": "ravi",
        "source": [{"path": "plans/context/in.md", "sha": pin}],
        "deliverables": [{"kind": "draft", "path": "plans/x.json",
                          "check": "test -f plans/x.json"}],
        "critique": [
            {"pass": 1, "by": "ravi-mint", "verdict": "clean",
             "note": "pass1", "side": "ravi"},
            {"pass": 2, "by": "ravi-critic9", "verdict": "clean",
             "note": "pass2 independent", "side": "ravi"}],
        "flaw_checks": [{"name": "segments-sha-matches-panel-list",
                         "check": "segments_sha == blob(panel_list)"}],
    }
    exists = lambda p: p == "plans/context/in.md"
    contents = {"plans/context/in.md": "input bytes\n"}
    assert errors(clean, exists, contents, reg) == []; ok += 1  # clean PASS
    bad = dict(clean, source=[{"path": "plans/context/gone.md", "sha": pin}])
    assert any("does not exist" in e for e in errors(bad, exists, contents, reg)); ok += 1  # missing input FAIL
    bad = dict(clean)
    assert any("pin checker" in e for e in errors(
        bad, exists, {"plans/context/in.md": "other bytes\n"}, reg)); ok += 1  # input fails checker FAIL
    bad = dict(clean, owner=["ravi", "noema"])
    assert any("exactly one" in e for e in errors(bad, exists, contents, reg)); ok += 1  # two owners FAIL
    bad = dict(clean, default_lane="")
    assert any("default_lane missing" in e for e in errors(bad, exists, contents, reg)); ok += 1  # no lane FAIL
    bad = dict(clean, critique=clean["critique"][:1])
    assert any("critique" in e for e in errors(bad, exists, contents, reg)); ok += 1  # one critique pass FAIL
    bad = {k: v for k, v in clean.items() if k != "flaw_checks"}
    assert any("flaw_checks" in e for e in errors(bad, exists, contents, reg)); ok += 1  # missing flaw-condition FAIL
    bad = dict(clean, flaw_checks=[])
    assert any("missing flaw check" in e for e in errors(bad, exists, contents, reg)); ok += 1  # recorded condition unnamed FAIL
    none_type = dict(clean, type_id="NEW-TYPE", flaw_checks=[],
                     flaw_condition="none-recorded")
    assert errors(none_type, exists, contents, reg) == []; ok += 1  # explicit none-recorded PASS
    bad = dict(none_type)
    del bad["flaw_condition"]
    assert any("none-recorded" in e for e in errors(bad, exists, contents, reg)); ok += 1  # silent empty FAIL
    stamped = stamp({"type_id": "PDF-SEG-DRAFT"}, reg)
    assert stamped["flaw_checks"][0]["name"] == "segments-sha-matches-panel-list"; ok += 1  # mint stamp carries condition
    stamped = stamp({"type_id": "NEW-TYPE"}, reg)
    assert stamped["flaw_checks"] == [] and stamped["flaw_condition"] == "none-recorded"; ok += 1  # mint stamp explicit none
    prod = dict(clean, run_kind="production", critique=[])
    assert any("critique" in e for e in errors(prod, exists, contents, reg)); ok += 1  # production without critique FAILs (no exemption)
    prod = dict(clean, run_kind="production")
    assert errors(prod, exists, contents, reg) == []; ok += 1  # production with critique >=2 PASSes
    # C313/A-1237 plants: apostrophe in panel text inside a
    # single-quoted python3 -c (the REG11 balloons_effects_briefs
    # shape) refuses naming the exact command; clean check passes.
    _apos = "python3 -c 'import sys; sys.exit(0 if \"panel's purpose\" else 1)' draft.json"
    bad = dict(clean, deliverables=[{"kind": "balloons_effects_briefs",
                                     "path": "plans/x.json", "check": _apos}])
    _e = errors(bad, exists, contents, reg)
    assert any("does not shell-parse" in e and _apos in e for e in _e); ok += 1  # apostrophe-in-text refused at gate, exact command named
    assert deliverable_check_errors(clean) == []; ok += 1  # clean command passes
    bad = dict(clean, run_kind="production",
               deliverables=[{"kind": "draft", "path": "plans/x.json",
                              "check": "test $(git hash-object <transcript>) = <sha>"}])
    assert any("does not shell-parse" in e for e in errors(bad, exists, contents, reg)); ok += 1  # production + unfilled placeholder refused too
    print(f"right_first_time selftest {ok}/{ok} ok")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    if len(sys.argv) == 3 and sys.argv[1] in ("check", "stamp"):
        fm, body = _read_fm(sys.argv[2])
        if sys.argv[1] == "stamp":
            import yaml
            stamp(fm)
            with open(sys.argv[2], "w") as f:
                f.write("---\n" + yaml.safe_dump(fm, sort_keys=False) + "---" + body)
            print(f"stamped {sys.argv[2]}: flaw_checks={fm['flaw_checks']!r}")
            sys.exit(0)
        root = os.path.dirname(os.path.dirname(HERE))  # plans/
        polish = os.path.dirname(root)
        def _exists(p):
            return os.path.exists(os.path.join(polish, p)) or os.path.exists(p)
        def _contents():
            out = {}
            for s in fm.get("source") or []:
                if isinstance(s, dict) and s.get("path"):
                    for base in (polish, "."):
                        fp = os.path.join(base, s["path"])
                        if os.path.isfile(fp):
                            out[s["path"]] = open(fp, "rb").read()
                            break
            return out
        errs = errors(fm, _exists, _contents())
        for e in errs:
            print(e, file=sys.stderr)
        sys.exit(3 if errs else 0)
    print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
    sys.exit(2)
