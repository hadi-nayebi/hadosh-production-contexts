import pathlib
c=pathlib.Path(__file__).with_name("collect.py").read_text()
assert "now_total" in c and "series" in c, "review equation must separate series vs now"
assert "staging_ahead_label" in c
assert "ghost_detail" in c
u=pathlib.Path(__file__).with_name("unit_pipeline.py").read_text()
assert "caption/TX open" in u and "not SKEL/caption rows done" in u
# planted bad arithmetic
assert 19+16 != 34
print("test_v150 PASS")
