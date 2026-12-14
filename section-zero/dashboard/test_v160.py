import importlib.util,pathlib
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location("collect",D/"collect.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
# gate attribution planted
assert c._gate_ids_from_fm('waiting_for: "held by HADI-PDF-STAMP (atomic AUDIO-BASE-100 dropped)"\nwaiting_for_prev: AUDIO-BASE-100','parked')=={'HADI-PDF-STAMP'}
assert c._gate_ids_from_fm('waiting_for_prev: AUDIO-BASE-100','pending')==set()
assert c._gate_ids_from_fm('waiting_for_prev: AUDIO-BASE-100','parked')=={'AUDIO-BASE-100'}
# adoption carryover planted
msgs=[{'kind':'ack','at':'2026-12-14 13:20 EST','id':'a1','body':'ADOPT keep NORMAL backlog13'}]
assert c._adopted_mode(msgs,'2026-12-14 13:31','NORMAL')[1]=='NORMAL'
assert c._adopted_mode(msgs,'2026-12-14 13:31','SURGE') is None
assert c._adopted_mode(msgs,'2026-12-14 15:31','NORMAL') is None
print("test_v160 PASS")
