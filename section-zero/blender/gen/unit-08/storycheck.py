"""Verify that a scene and its motion survey still describe the reviewed edit."""
from pathlib import Path
import sys, hashlib, json, math
P=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(k):return json.loads((P/k).read_text())
def check(condition,why):
 if not condition:raise ValueError(why)

def review():
 camera=read('evidence/camera.json')
 report=read('evidence/scene-check.json')
 exit=read('exit.json')
 s=exit['shared_scene']
 digest=sha(P/'filmwork/unit8-final/Picture-08-GEN.blend')
 check(digest==report['scene_sha256']==exit['scene_sha256']==camera['sha256'],'Resurvey the current Blender scene')
 check(report['evaluated_frames']==s['frame']==camera['frames'][1]==2805,'Clock')
 check(not report['source_drift'] and not report['notes'] and report['ok'],'Source or asset change')
 check(report['card_projection']['max_count_frame'][0]<=6 and not report['card_projection']['first_last_count'],'Typography collision')
 check(len(report['print_frames_720p'])==20 and min(report['print_frames_720p'].values())>=20,'Brief contour print')
 check(camera['overall']['turn_deg_s']['max']<31,'Inspect the fastest camera turn')
 check(camera['beats']['B082.8']['stats']['turn_deg_s']['max']<22,'Inspect English camera')
 for word,row in camera['sites'].items():
  check(min(row['type_height_at_word_start'])>=15,'Type still arriving at noun '+word)
  check(min(row['object_alpha_at_word_start'])>=.9,'Word still fading at noun '+word)
  check(row['full_timeline']['longest_steady_s']>=1.1,'Missing settled comparison '+word)
 check(min(r['longest_steady_s'] for r in camera['comparison_labels'].values())>=1.2,'Brief comparison')
 for family,minimum in [('plurality',.75),('gender',1.0)]:
  check(camera['comparison_labels'][family]['solid_hold_s']>=minimum,'Short full-opacity hold '+family)
 check(camera['beats']['B082.7']['stats']['tips_px_f']['max']<6,'Unstable tips during gold reveal')
 check(not camera['offscreen_hub_from_perspective'] and camera['origin_margin_px']['hub_x']['min']>=40,'Distant origin leaves the safe area')
 check(set(s['languages'])=={'English'} and set(s['labels'])=={'English','common origin'},'Keep other languages for B083 onward')
 check(s['transfer']['id']=='boat' and len(s['active'])==13 and s['camera']['hold_frames']>=30,'B083 reference lost')
 check(s['grid']['grid_reveal']>.999 and math.dist(s['distant_origin'],s['grid']['origin'])<.0001,'Unregistered grid')
 check(math.dist(s['english_mean'],s['languages']['English']['tip'])<.0001,'Mean endpoint drift')
 check(math.dist(s['english_mean'],[sum(v['tip'][k] for v in s['active'].values())/13 for k in range(3)])<.0001,'Mean is not the centroid')
 offset=s['transfer']['idea_offset_world']
 check(math.dist([p+q for p,q in zip(offset,s['english_mean'])],s['active']['boat']['tip'])<1e-5,'Boat transfer vector')
 for n in ('7','8'):
  edge=read('evidence/seam'+n+'.json')
  check(edge['ok'] and edge['last_07_frame']==2560 and edge['cut_sample_zero_based']==4096000,'R2 join')
  check(edge['reference_sha256']==sha(P/'filmwork/unit8-build/spec/B079.json'),'Reference mismatch')
 print('Verified the timing and framing limits of this edit and its English-only exit')
if __name__=='__main__':review()
