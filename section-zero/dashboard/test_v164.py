import importlib.util,pathlib
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location("collect",D/"collect.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
# planted: all-zero film units = unavailable, not placeholders
lab,unav=c._tree_units_label([{'id':'U01','beats':0},{'id':'U02','beats':0}],14)
assert unav and 'unavailable' in lab and 'empty placeholders' not in lab, lab
lab2,unav2=c._tree_units_label([{'id':'U01','beats':8},{'id':'U02','beats':0}],14)
assert not unav2 and '1 with beats' in lab2
# planted: ghost count == deduped list (was 4 beside 5 names)
assert c._ghost_count(['A','B','C','D','E','A'])==5
# swarm labels present
sw={s[0]:s for s in c.SWARMS}
for k in ('ESC','DESC','UPDF-DESC'): assert k in sw and 'label owed' not in sw[k][2]
print("test_v164 PASS")
