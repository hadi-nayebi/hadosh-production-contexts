import sys, os, types, runpy
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
src = open(sys.argv[1]).read()
m = types.ModuleType("focus"); m.__file__ = os.path.join(OPS, "focus.py")
exec(compile(src, m.__file__, "exec"), m.__dict__)
sys.modules["focus"] = m
sys.argv = [os.path.join(OPS, "test_rework_gate.py")]
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
except SystemExit as e:
    print("EXIT", e.code)
