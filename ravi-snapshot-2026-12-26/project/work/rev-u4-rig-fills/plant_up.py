import json,sys,copy
sys.path.insert(0,'unit4-build'); sys.path.insert(0,'kit')
import fit_cam_rig_u4 as F
rig=json.load(open('unit4-build/spec-camera-fill.json'))['rig']; F.AIM_Z=rig['aim_z']
r=copy.deepcopy(rig); r['up']='UP_X'
print('plant up=UP_X worst px on moves', F.proof(r,frames=list(range(1,98))+list(range(1842,1963)))['worst_px'])
r=copy.deepcopy(rig); del r['camera_rail'][50]
try: print('plant drop knot 50 worst', F.proof(r,frames=list(range(1,98)))['worst_px'])
except Exception as e: print('plant drop knot refused', e)
