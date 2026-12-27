"""Validate the opening, coordinate sequence, flight and local comparisons.

Run from a relocated Unit 8 package after surveying its saved Blender scene.
The default evidence file is evidence/camera.json. The survey may be the
entire film or a --early-middle run. The exit has its own handoff test.
This test measures geometry and timing. Check the resulting film as well.
"""
import argparse
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent

def check(ok,why):
    if not ok: raise ValueError(why)

def longest(intervals):
    return max((b-a+1 for a,b in intervals),default=0)

def evaluate(camera):
    p=camera['early_middle']
    fps=camera['fps']
    pairs={'man':'woman','brother':'sister','king':'queen','boat':'boats','house':'houses'}
    names=set(pairs)|set(pairs.values())
    check(camera['frames'][1]>=p['last_surveyed_frame']>=1 and fps>0,'Invalid survey clock')
    check(camera['frames'][0]==1 and p['last_surveyed_frame']>=p['required_through'],
          'Include the opening and the complete spoken plural comparison')
    check(p['registered_tips']==13 and p['tip_tests']==13*p['last_surveyed_frame'],
          'Missing concept anchor checks')
    for key,expected in [('print_tests',set(pairs)),('step_tests',set(pairs))]:
        counts=p[key]
        check(set(counts)==expected and min(counts.values())>0,'Missing observations in '+key)
    check(len(p['head_tests'])==13 and min(p['head_tests'].values())>0,
          'The inherited heads must be measured while visible')
    for k in ('peak_tip_distance','peak_apex_distance','peak_site_distance','peak_print_distance',
              'peak_lift_drift','peak_name_drift','peak_step_error','maximum_print_radius_spread','maximum_print_radius_error'):
        check(p[k]<.0001,'Registration drift in '+k)
    check(not p['findings'],'Inspect projected contacts at '+str(p['findings']))
    for category in ('frame','lettering','arrow','name_to_lift','halo'):
        gap=p['projected_clearance'][category]
        check(gap['px']>0,'Projected contact at frame '+str(gap['frame'])+' for '+gap['pair'])
    check(p['largest_label_group']==6,'Compare the six names together')
    check(len(p['print_runs'])==20 and set(pairs)<=set(p['print_runs']),'Missing chart words')
    for name,ranges in p['print_runs'].items():
        check(longest(ranges)/fps>=.60,'Too little uninterrupted exposure for '+name)
    flight=p['flight']
    check(flight['shell_clearance_r']['min']>0,'Camera enters the shell')
    check(flight['turn_deg_s']['max']<25.,'Check flight rotation')
    check(flight['turn_acc_deg_s2']['max']<35.,'Check flight acceleration')
    check(flight['travel_r_s']['max']<1.,'Check flight advance')
    memory=p['memory']
    check(len(set(memory['images']))==3 and len(memory['count_windows'])==3,
          'The three memories need their own original pictures')
    previous=0
    for i,ranges in enumerate(memory['count_windows'],1):
        check(longest(ranges)/fps>=.50,'Short image and count pairing in memory '+str(i))
        check(ranges[0][0]>previous,'Memory order')
        previous=ranges[-1][1]
    check(memory['schematic'] and memory['example_width']==12288,
          'Use a clearly identified 12,288-coordinate example')
    indices=memory['stream_indices']
    check(indices[:3]==[1,2,3] and indices[-1]==memory['example_width'],
          'The moving sample must begin at the first three coordinates and reach the last')
    check(longest(memory['first_three_together'])>=3,'First three coordinates never readable together')
    ordered=sorted((v[0][0],int(k.replace(',',''))) for k,v in memory['dimensions'].items() if v)
    counts=[n for _,n in ordered]
    check(len(counts)>3 and counts==sorted(set(counts)) and counts[-1]==memory['example_width'],
          'Dimension counter is missing intermediate readings or counting backwards')
    check(longest(memory['dimensions'].get('12,288',[]))/fps>=1.4,'Dimension count fades too soon')
    check(longest(memory['right_angle'])/fps>=.5 and memory['axis_dot_max']<.0001,
          'Show three orthogonal lines with the right-angle marker')
    for family,minimum in [('gender',1.65),('plurality',2.15)]:
        check(camera['comparison_labels'][family]['solid_hold_s']>=minimum,
              'Short full-opacity comparison for '+family)
    check(set(camera['sites'])==set(pairs),'Missing comparison site')
    for site,record in camera['sites'].items():
        check(record['full_timeline']['longest_steady_s']>=1.5,'Short pair hold at '+site)
    cues=p['spoken_windows']
    check(set(cues)==names|{'gender','plurality'},'Missing a spoken target')
    check(set(cues['plurality'].get('names',()))=={'boat','boats','house','houses','Summary plurality'},
          'Hold the four names through the word plurality')
    for word,window in cues.items():
        check(not window.get('missing_word'),'Missing timing for '+word)
        first,last=window['frames']
        check(window['observed']==last-first+1,'Incomplete inspection of '+word)
        check(window['minimum_height_px']>=15,'Too small during '+word)
        check(window['minimum_alpha']>=.90,'Still arriving or gone early during '+word)
        check(window['peak_motion_px_frame']<=6.,'Check projected motion during '+word)

def review(camera_path=None,scene_path=None):
    camera_path=Path(camera_path or HERE/'evidence/camera.json')
    scene_path=Path(scene_path or HERE/'filmwork/unit8-final/Picture-08-GEN.blend')
    camera=json.loads(camera_path.read_text(encoding='utf-8'))
    with scene_path.open('rb') as fp:
        check(hashlib.file_digest(fp,'sha256').hexdigest()==camera['sha256'],'Survey is from another scene')
    evaluate(camera)
    print('Opening, coordinate recall, registered flight and named comparisons verified through frame',
          camera['early_middle']['last_surveyed_frame'])

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--camera',type=Path)
    cli.add_argument('--scene',type=Path)
    a=cli.parse_args()
    review(a.camera,a.scene)
