import importlib.util,pathlib
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location("collect",D/"collect.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
# planted: NORMAL+ELEVATED flow note is not held SURGE
n=c._operating_note({'review_mode':'NORMAL','backlog':10,'projected_1h':25.4,'oldest_h':0.3,'finished_1h':40,'reviewed_1h':30,'slope_per_h':15.4},'ELEVATED',None)
assert 'operating ELEVATED' in n and 'held-3-runs' not in n and 'SURGE' not in n, n
n2=c._operating_note({'review_mode':'SURGE','backlog':10,'projected_1h':25,'oldest_h':0.3},'ELEVATED',None)
assert 'held-3-runs' in n2, n2
assert c._operating_note({'review_mode':'NORMAL'},'NORMAL',None) is None
# branch clean
assert c._branch_clean({'ok':True,'conflicts':0})
assert not c._branch_clean({'ok':True,'conflicts':2})
# tree label regression
lab,unav=c._tree_units_label([{'id':'U01','beats':0}],14); assert unav and 'not empty' in lab
print("test_v165 PASS")
