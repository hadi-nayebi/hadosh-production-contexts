# planted: SKEL-U counted TX-U-LOCK (U4-U9 done, no skeleton row); long UPDF chip; REF denominator; completeness break dir
src=open("collect.py").read(); up=open("unit_pipeline.py").read()
assert "VERSION = 125" in src
assert "_cd['dir'] = 'break'" in src and "face_label" in src
assert 'per[int(m.group(1))]["TX"]' in up and 'r"SKEL-U' in up
assert "REF ok %d/%d rows" in up and "stage_label" in up
import unit_pipeline as U
cell=U._skel_cell({"SKEL-U":[],"TX":[("TX-U04-LOCK","done")]})
assert cell["stage"]=="no row" and "TX done" in cell["stage_label"], cell
cell=U._skel_cell({"SKEL-U":[("SKEL-U04","done")],"TX":[]})
assert cell["stage"]=="done", cell
print("test_v125 PASS")
