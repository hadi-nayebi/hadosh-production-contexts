"""Run test_rework_gate.py with a mutated jobsdb module (read-only; register via JOBSDB_PATH)."""
import sys, os, types, runpy, importlib.util
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
mut_src = open(sys.argv[1]).read()
os.environ.setdefault("JOBSDB_PATH", os.path.join(OPS, "jobs.json"))
m = types.ModuleType("jobsdb"); m.__file__ = os.path.join(OPS, "jobsdb.py")
exec(compile(mut_src, m.__file__, "exec"), m.__dict__)
sys.modules["jobsdb"] = m
sys.argv = [os.path.join(OPS, sys.argv[2] if len(sys.argv) > 2 else "test_rework_gate.py")]
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
except SystemExit as e:
    print("EXIT", e.code)
