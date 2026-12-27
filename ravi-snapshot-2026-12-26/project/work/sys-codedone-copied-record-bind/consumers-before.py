#!/usr/bin/env python3
"""Run consumer suites against pre/jobsdb.py to show which failures
pre-date SYS-CODEDONE-COPIED-RECORD-BIND. Run from OPS with suite
names as argv."""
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
for name in sys.argv[1:]:
    path = os.path.join(OPS, name + ".py")
    print("===", name, "against pre/jobsdb.py")
    try:
        with open(path) as f:
            exec(compile(f.read(), path, "exec"),
                 {"__name__": "__main__", "__file__": path})
        print(name, "rc 0")
    except SystemExit as e:
        print(name, "rc", e.code)
    except Exception as e:
        print(name, "raised", type(e).__name__, str(e)[:200])
