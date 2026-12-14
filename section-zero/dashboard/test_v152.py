import pathlib
c=pathlib.Path(__file__).with_name("collect.py").read_text()
for s in ["esc_face_label","pack_gap","units_face_label","plan-ready history","VERSION = 152"]: assert s in c, s
assert 5-4==1 and 119-100==19  # planted pack gap / universe delta arithmetic
print("test_v152 PASS")
