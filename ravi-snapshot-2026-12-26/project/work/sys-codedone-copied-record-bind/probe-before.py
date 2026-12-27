#!/usr/bin/env python3
"""Run probe.py against pre/jobsdb.py (gate before the fix), so the
before log matches the final probe. Run from OPS."""
import importlib.util, os, sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "jobsdb", os.path.join(HERE, "pre", "jobsdb.py"))
pre = importlib.util.module_from_spec(spec)
sys.modules["jobsdb"] = pre
spec.loader.exec_module(pre)
pre.OPS = OPS
pre.PATH = os.path.join(OPS, "jobs.json")
pre.CODE_DONE_ROOTS["OPS"] = OPS
with open(os.path.join(HERE, "probe.py")) as f:
    exec(compile(f.read(), "probe.py", "exec"),
         {"__name__": "__main__", "__file__": os.path.join(HERE,
                                                           "probe.py")})
