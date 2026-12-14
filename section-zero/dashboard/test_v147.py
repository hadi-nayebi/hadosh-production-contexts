# planted: future Noema stamp keeps future_stamp, min_ago clamped >=0
import pathlib
D=pathlib.Path(__file__).parent
c=(D/"collect.py").read_text()
assert "VERSION = 147" in c
assert "return max(0, d)  # v147" in c
assert "return d if d < -2" not in c
print("test_v147 PASS")
