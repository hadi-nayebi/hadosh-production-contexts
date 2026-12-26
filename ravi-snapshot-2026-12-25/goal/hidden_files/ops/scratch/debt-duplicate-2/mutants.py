"""SYS-DEBT-DUPLICATE-2 self-probe: the agreement test must FAIL on each
known-bad, injected in-process (live files untouched)."""
import importlib.util, io, os, runpy, sys, contextlib, types
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
TEST = os.path.join(OPS, "test_debt_duplicate.py")


def load(name, src):
    m = types.ModuleType(name)
    m.__file__ = os.path.join(OPS, name + ".py")
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    sys.modules[name] = m
    return m


def run(label, rd_src=None, dc_src=None):
    for k in ("request_dup", "drift_check", "dashboard"):
        sys.modules.pop(k, None)
    rd = load("request_dup", rd_src or open(os.path.join(OPS, "request_dup.py")).read())
    load("drift_check", dc_src or open(os.path.join(OPS, "drift_check.py")).read())
    out = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out):
        try:
            runpy.run_path(TEST, run_name="__main__")
        except SystemExit as e:
            code = e.code
    lines = [l for l in out.getvalue().splitlines() if l.startswith(" - ")]
    print(f"{label}: exit={code} failing checks={len(lines)}"
          + (f" e.g. {lines[0][:110]}" if lines else ""))
    return code


RD = open(os.path.join(OPS, "request_dup.py")).read()
DC = open(os.path.join(OPS, "drift_check.py")).read()
OLD_DC = open(os.path.join(OPS, "scratch/drift_check.before-debt-dup-2.py")).read().replace(
    "import render_policy  # noqa", "import request_dup  # noqa\nimport render_policy  # noqa", 1)

results = {}
results["base (must pass)"] = run("base", RD, DC) == 0
results["M1 old r_ledger (no resolution)"] = run("M1", RD, OLD_DC) != 0
results["M2 one-hop resolution"] = run("M2", RD.replace(
    '        if "duplicate_of" not in nxt:\n            return cur, None', '        return cur, None'), DC) != 0
results["M3 drift silent on broken marker"] = run("M3", RD, DC.replace(
    'broken.append(f"row', 'str(f"row')) != 0
results["M4 broken marker links named target"] = run("M4", RD.replace(
    "    if problem:\n        return rid, problem",
    "    if problem:\n        v = r.get('duplicate_of')\n        return (v if isinstance(v, str) else rid), problem"), DC) != 0
results["M5 drift links own + target (dup jobs not under target)"] = run("M5", RD, DC.replace(
    "            linked += byreq.get(wid, [])",
    "            linked += byreq.get(wid, []) + (byreq.get(h, []) if wid != h else [])")) != 0
results["M6 malformed padded id accepted"] = run("M6", RD.replace(
    "or cur != cur.strip()", "or False"), DC) != 0
print({k: ("OK" if v else "HOLE") for k, v in results.items()})
sys.exit(0 if all(results.values()) else 1)
