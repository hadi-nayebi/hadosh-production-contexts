import importlib.util, pathlib
spec=importlib.util.spec_from_loader("c", loader=None)
# import helpers without running collector: exec only function defs extracted
src=pathlib.Path(__file__).with_name("collect.py").read_text()
ns={}
for name in ["_staged_refresh_needed","_workers_face"]:
    start=src.index(f"def {name}")
    end=src.index("\ndef ", start+1)
    exec(src[start:end], ns)
f=ns["_staged_refresh_needed"]; w=ns["_workers_face"]
assert f(11,"5cd0c38","4f66fcb") is True   # planted: fresh read, moved head (19:37 case)
assert f(11,"4f66fcb","4f66fcb") is False  # same head, young read: no re-read
assert f(20,"4f66fcb","4f66fcb") is False  # same head never stale by age alone
assert f(999,None,"4f66fcb") is True
assert w(4,4,6,True,6,4)=="4/4 slots · ghost 6 · STATUS 6≠cron 4"
assert w(4,4,0,False,4,4)=="4/4 slots"
assert len(w(4,4,6,True,6,4))<45
print("test_v167 PASS")
