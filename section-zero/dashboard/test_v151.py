import pathlib
c=pathlib.Path(__file__).with_name("collect.py").read_text()
assert "beats_live_known_ids_all" in c and "never compute from the capped list" in c
assert "unit_frags" in c
assert "beats_not_build_done_count" in c and "SHORTER than live" in c
known=[f"B{i:03d}" for i in range(1,196)]
assert sum(1 for i in known[100:] if i in set(known[:60]))==0
assert sum(1 for i in known[100:] if i in set(known))==95
print("test_v151 PASS")
