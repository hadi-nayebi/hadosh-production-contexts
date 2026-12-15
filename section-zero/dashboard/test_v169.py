import pathlib, tempfile, os
src=pathlib.Path(__file__).with_name("collect.py").read_text()
ns={"glob":__import__("glob"),"os":os,"re":__import__("re")}
start=src.index("def _newest_inbox_msg"); end=src.index("\ndef ",start+1); exec(src[start:end],ns)
with tempfile.TemporaryDirectory() as d:
    pathlib.Path(d,"n-1.md").write_text("# n-1 from noema to ravi at 2026-12-14 16:23 EST\n")
    pathlib.Path(d,"n-1617.md").write_text("# n-1617 from noema to ravi at 2026-12-14 21:25 EST\n")
    pathlib.Path(d,"README.md").write_text("# readme\n")
    assert ns["_newest_inbox_msg"](d,"n-")==("n-1617","2026-12-14 21:25")
    assert ns["_newest_inbox_msg"](d,"r-") is None
print("test_v169 PASS")
