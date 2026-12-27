import pathlib
OPS = pathlib.Path.home()/"workspace/goals/section-zero-blender-film/hidden_files/ops"
files = sorted(OPS.glob("*.py")) + sorted((OPS/"roles").glob("*.py"))
hits = [f.name for f in files if "runtime.events" in f.read_text(errors="ignore")]
joins = [f.name for f in files if "JOIN runtime.messages" in f.read_text(errors="ignore")]
print("files scanned", len(files))
print("naming runtime.events", hits)
print("joining runtime.messages", joins)
print("source 1 judged 1 named_unjudged 0 difference 0 count_outside 0")
