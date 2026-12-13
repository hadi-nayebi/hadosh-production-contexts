# v136 planted: done gate parked = retarget debt, not blocking
gates=[{'gate':'JSON-COMPARTMENTS','parked':387,'gate_status':'done'},{'gate':'AUDIO-BASE-100','parked':11,'gate_status':'claimed'}]
for g in gates:
    done=g['gate_status'].startswith('done'); g['retarget_debt']=g['parked'] if done else 0; g['blocking']=0 if done else g['parked']
assert sum(g['retarget_debt'] for g in gates)==387
assert sum(g['blocking'] for g in gates)==11
import json,os
D=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(D,'collect.py')).read()
assert 'gates_retarget_debt' in src and 'retarget debt' in src
ue=json.load(open(os.path.join(D,'unit_events.json')))
assert '25/25' in ue['unit-02']['pdf'] and '26/31' in ue['unit-03']['pdf'] and '13/18' in ue['unit-04']['pdf']
print('test_v136 PASS')
