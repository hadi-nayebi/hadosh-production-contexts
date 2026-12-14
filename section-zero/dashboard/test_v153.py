import pathlib, importlib.util, sys
# planted: same-duration film fix must move live_film_time; read-age != stale at same head
src=pathlib.Path(__file__).with_name("collect.py").read_text()
for s in ["VERSION = 153","live_film_head_checked","_staged_is_stale","pending series","held series"]:
    assert s in src, s
# extract helpers without running collector main
ns={}
import datetime
ns["datetime"]=datetime
for name in ["_staged_is_stale","_live_film_time_newer"]:
    start=src.index(f"def {name}")
    end=src.index("\ndef ", start+1)
    exec(src[start:end], ns)
assert ns["_staged_is_stale"](67,"0d241fc","0d241fc") is False  # planted current-head old read
assert ns["_staged_is_stale"](5,"0d241fc","abc1234") is True   # planted head moved
assert ns["_live_film_time_newer"]("2026-12-14T06:02:00-05:00","2026-12-14T07:35:00-05:00") is True
assert ns["_live_film_time_newer"]("2026-12-14T07:35:00-05:00","2026-12-14T06:02:00-05:00") is False
assert "section-zero/muse-polish&per_page" in src and "_head_msg_is_film" in src
print("test_v153 PASS")
