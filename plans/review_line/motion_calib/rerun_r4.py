import sys, json, collections, types, importlib.util
sys.path.insert(0,'/home/hatch/workspace/goals/section-zero-polish-through-language-space/hidden_files/review_line')
import motion_check as mc
def summ(fnd): return {k:[(round(f['t'],3),round(f['t_end'],3)) for f in fnd if f['fail'] and f['kind']==k] for k in 'JRZSD'}
M=json.load(open('/home/hatch/workspace/goals/section-zero-polish-through-language-space/hidden_files/review_line/MOVES.json'))['moves'][0]
d='/home/hatch/workspace/scratch/motion/live-u4u5'; dom=json.load(open(d+'/dom2.json')); fr=sorted(map(int,dom))
r,f=mc.analyse(30,fr,dom,d,[(322.935,345.008,'live',M['calibration_live_9eddaca']['subject'])],0.5)
print('LIVE',dict(collections.Counter(x['kind'] for x in f if x['fail'])),summ(f))
d='/home/hatch/workspace/scratch/u5-fix/motion-s1c'; dom=json.load(open(d+'/dom2.json')); fr=sorted(map(int,dom))
r,f=mc.analyse(30,fr,dom,d,[(327.157,345.191,'u5-opening',['u5-cluster'])],0.5)
print('S1C',dict(collections.Counter(x['kind'] for x in f if x['fail'])),summ(f))
# regression proof: old pixel rule on s1c fixture must be caught by fixtures
spec=importlib.util.spec_from_file_location('old','/home/hatch/workspace/scratch/motion/motion_check.r3-backup.py'); old=importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
mc.pixel_doubles=old.pixel_doubles
print('PLANTED old pixel rule -> fixture_selftest returns', mc.fixture_selftest())
