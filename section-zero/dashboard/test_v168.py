import importlib.util, pathlib
spec=importlib.util.spec_from_file_location("c", pathlib.Path(__file__).with_name("collect.py"))
# collect.py runs panels only under __main__ guard for --help; import helpers via exec of defs is unsafe, so test by source exec of the two functions
src=pathlib.Path(__file__).with_name("collect.py").read_text()
ns={}
for name in ("_ghost_split","_workers_face"):
    start=src.index(f"def {name}"); end=src.index("\ndef ",start+1); exec(src[start:end],ns)
assert ns["_ghost_split"](["ESC-ALARM-X","ESC-CLAIMED-Y","UPDF-U06"])==(2,1)
assert ns["_ghost_split"]([])==(0,0)
assert ns["_workers_face"](4,4,23,False,4,None,22)=="4/4 slots \u00b7 ghost 23 (22 ESC-ack + 1 other)"
assert ns["_workers_face"](4,4,1,False,4,None,0)=="4/4 slots \u00b7 ghost 1"
print("test_v168 PASS")
