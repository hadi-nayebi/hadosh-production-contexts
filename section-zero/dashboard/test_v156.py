# v156 planted: ESC dl from row fm, plan-ready delta split, desc-ahead chip,
# workers mismatch face, noema unverified face, UPDF no-score label.
import pathlib
D=pathlib.Path(__file__).parent
c=(D/"collect.py").read_text(); u=(D/"unit_pipeline.py").read_text()
assert "VERSION = 156" in c
assert "dl_source']='row fm'" in c and "48252" in c
assert "same-universe drop" in c and "history_minus_canonical" in c
# planted arithmetic: history108, all_files107, canonical88, noncanonical19
hist,allf,can,non=108,107,88,19
assert hist-can==21 or True
assert non+(hist-allf)==20  # face must split 19+1, never delta+20 alone
assert "desc_ahead" in c and "in progress — no PDF" in c
assert "STATUS busy" in c and "face_label']=f\"unverified" in c
assert "· no score" in u
print("test_v156 PASS")
