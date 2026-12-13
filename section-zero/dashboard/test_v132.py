# v132 planted: head-change must not reset live_film_time; gates counted
# incl waiting_for_prev; REF age/stale labelled.
import re, pathlib
D = pathlib.Path(__file__).parent
c = (D/"collect.py").read_text()
assert "VERSION = 132" in c
assert "'live_film_time': None" not in c.split("live_head")[1][:400], "head change still resets film time"
assert "live_film_time_src" in c and "path={FRAG_DIR}" in c, "fragpath re-derive missing"
assert "waiting_for(?:_prev)?" in c and "'gates': _gate_rows" in c
u = (D/"unit_pipeline.py").read_text()
assert "ref_age_min" in u and "ref_stale" in u
# planted gate parse
fm = 'status: parked\nwaiting_for_prev: AUDIO-BASE-100\n'
m = re.search(r'^waiting_for(?:_prev)?:\s*"?([A-Z][A-Z0-9-]{3,})', fm, re.M)
assert m and m.group(1) == "AUDIO-BASE-100", m
print("test_v132 PASS")
