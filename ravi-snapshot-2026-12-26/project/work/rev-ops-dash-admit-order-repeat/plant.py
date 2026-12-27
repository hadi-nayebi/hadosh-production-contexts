import sys, copy
sys.path.insert(0, str(__import__('pathlib').Path.home()/"workspace/goals/section-zero-blender-film/hidden_files/ops"))
import focus
# base: valid wait, no proven
base={'jobs':[
 {'id':'LOCK-U3','status':'held','depends_on':[],
  'waiting_on':{'who':'hadi','since':'2026-12-26T07:33:00-05:00','delivered':['DAILY-X']}},
 {'id':'DAILY-X','status':'done','preview_delivery':True}]}
print('base', focus.blender_admit_state(copy.deepcopy(base)))
# unseen 1: who case variant
r=copy.deepcopy(base); r['jobs'][0]['waiting_on']['who']='Hadi'
print('who=Hadi', focus.blender_admit_state(r)['state'])
# unseen 2: status case variant
r=copy.deepcopy(base); r['jobs'][0]['status']='Held'
print('status=Held', focus.blender_admit_state(r)['state'])
# unseen 3: proven session beside wait (waiting_blender_admission render)
r=copy.deepcopy(base); r['jobs'].append({'id':'RENDER-U4','status':'waiting_blender_admission','render_kind':'draft','unit':['U3']})
print('proven-beside-wait', focus.blender_admit_state(r))
# unseen 4: proven session with hostile fields that may raise in held_by_policy
r=copy.deepcopy(base); r['jobs'].append({'id':'RENDER-U4','status':'waiting_blender_admission','render_kind':'draft','unit':['U3'],'depends_on':'LOCK-U3','final_queue':'yes'})
print('hostile-proven', focus.blender_admit_state(r))
# unseen 5: since with Z suffix
r=copy.deepcopy(base); r['jobs'][0]['waiting_on']['since']='2026-12-26T12:33:00Z'
print('since-Z', focus.blender_admit_state(r)['state'])
# unseen 6: delivered contains ghost plus real
r=copy.deepcopy(base); r['jobs'][0]['waiting_on']['delivered']=['DAILY-X','GHOST']
print('delivered+ghost', focus.blender_admit_state(r)['state'])
