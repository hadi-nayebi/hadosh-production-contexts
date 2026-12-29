"""Portable offline verification for Direction Unit 9 R4, including optional movies and pose cache."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import tempfile

if not __debug__:
    raise RuntimeError('Python assertions must be enabled')
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parent
A = 'filmwork/audio/'
S = 'filmwork/unit9-build/spec/'
SCENE = 'filmwork/unit9-final/Picture-09-GEN.blend'
DEPENDENCIES = 'filmwork/unit9-build/dependencies.json'
R3_REV = '9ad96b760e89d6ff4698e8490db583e6cd11ded3'
R3_SCENE = 'd2afa8b705b00bd99eb718157212dc6722b25ecc9e77ac8fe3ad6626c18d5f88'
R3_PINS = 'eaf194dd8a75b4bb4579b0444a021e6c6fcfeccb8ad49bdd09523262b67106d4'
R3_EXIT = '965ebeb75ab7fb5f3359866c1dd523c2b18e8547851fffac9d954994be6cff4b'
R3_RAIL = '6669bfaf71182c62707532ac76029d7cfd085c23263aab5a73678a5b2d58b30a'
R3_SOURCE = {
    'unit':'776ad7824c3bc4e3ced0f76bc73466eef559a00b3480a6cfc91a22eec1114b14',
    'phone':'71a03a278c90d8caad90411e564101104cd07d009d0c058bc01e5bbfbe245e1a',
    'master':'511749ce7a8e26cc796560d3553c3f4620da464f6064e74d0ea1cdf85e3e9000',
}
ROLES = {
    'unit': ('Direction-Unit-09-R4.mp4',2700),
    'phone': ('Direction-Units-01-09-R4-Review.mp4',24806),
    'master': ('Direction-Units-01-09-R4.mp4',24806),
}
# AAC packet payloads, native timestamps, priming and short final duration in the verified R3 videos.
AAC = {'unit':'121e907c2a5d7df867c2d3843321ea590b997e5555b173ea20b0b0dcfdc33930', 'joined':'680d6d8f924e2f6759da488eb38a0286efeb047ed6347cc468869eaecdec39fb'}
REPORTS = {'exit.json','checks/visual-story.json','checks/geometry.json','checks/lettering.json'}
SUPPLEMENT = {'README.md','verify.py','assemble_r4.py','test_languages09.py'}
NEW = {'checks/assembly.json','checks/receipt.json','checks/intervals.json','checks/render-inputs.json',
       'checks/rebuild.json','source09.json'}
TAGS = ['B083','B083.1','B084','B085','B085.1','B086']+['B086.'+str(i) for i in range(1,7)]

def need(ok,msg):
    if not ok:
        raise ValueError(msg)

def sha(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def canonical(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def safe(root,key):
    p=root/key
    need(key==Path(key).as_posix() and not Path(key).is_absolute() and '..' not in Path(key).parts
         and '\\' not in key and p.resolve()==p.absolute() and p.is_file(), 'Missing or unsafe member '+key)
    return p

def read(root,key):
    return json.loads(safe(root,key).read_text())

def hashes(root,keys):
    return {k:sha(safe(root,k)) for k in sorted(keys)}

def checked(root):
    listed={}
    for line in safe(root,'SHA256SUMS').read_text().splitlines():
        h,k=line.split('  ',1)
        need(k not in listed and re.fullmatch('[0-9a-f]{64}',h),'Duplicate or malformed checksum')
        listed[k]=h
    found=set()
    for f in root.rglob('*'):
        need(not f.is_symlink(),'Unexpected link inside archive')
        if f.is_dir():
            continue
        if f.parent.name=='__pycache__' and f.suffix=='.pyc':
            src=f.parent.parent/(f.name.split('.')[0]+'.py')
            if src.relative_to(root).as_posix() in listed:
                continue
        found.add(f.relative_to(root).as_posix())
    need(found==set(listed)|{'SHA256SUMS'}, 'Unlisted or missing files '+str(sorted(found^(set(listed)|{'SHA256SUMS'}))))
    for k,v in listed.items():
        need(sha(safe(root,k))==v,'Modified '+k)
    return listed

def rgb_digest(path):
    from PIL import Image
    with Image.open(path) as im:
        need(im.size==(1280,720) and im.mode=='RGB','Expected full-size RGB pose')
        return hashlib.sha256(im.tobytes()).hexdigest()

def locked(root):
    pins=read(root,DEPENDENCIES)
    need(len(pins)==41,'Missing shared inputs')
    keys={'filmwork/'+k for k in pins}|{DEPENDENCIES,'Unit-09.srt'}
    keys.update(S+k+'.json' for k in ('approved','entrance','render','timing'))
    keys.update(A+k for k in ('mix09.json','timing.json','music09.flac','Dialogue.wav','Unit-09.wav'))
    keys.update(A+'takes/'+c+'.wav' for c in TAGS if c!='B085.1')
    baseline=hashes(root,keys)
    need(len(keys)==63 and canonical(baseline)==R3_PINS,
         'Shared inputs, narration, music, subtitles, timing or Unit 8 entrance changed')
    need(all(baseline['filmwork/'+k]==h for k,h in pins.items()),'Linked asset mismatch')
    t,approval,plan=(read(root,S+k+'.json') for k in ('timing','approved','render'))
    speech=lambda x:[(r['id'],r.get('text') or '') for r in x['cues']]
    need(speech(t)==speech(approval) and [k for k,_ in speech(t)]==TAGS and
         t['performance']=='measured' and not t.get('study_only') and
         t['frames']==plan['frame_end']==2700 and t['samples']==4320000 and t['sample_rate']==48000
         and t['fps']==30 and [[c['id'],round(c['start']*30)+1] for c in t['cues']]==plan['markers'],
         'Speech or marker schedule changed')
    mix=read(root,A+'mix09.json')
    need(mix['mix_sha256']==baseline[A+'Unit-09.wav'] and mix['dialogue_sha256']==baseline[A+'Dialogue.wav']
         and mix['timing_sha256']==baseline[A+'timing.json']==baseline[S+'timing.json'] and
         mix['music']['excerpt_sha256']==baseline[A+'music09.flac'] and
         mix['music']['last_sample_exclusive']==26427462,'Inconsistent sound pin')
    return keys

def boundary(root):
    e=read(root,'exit.json')
    subset={k:e[k] for k in ('camera','active','world_origin','english_mean','boat_step_world','labels',
                             'score_sample_next','fps','frames','from_beat','to_beat','audio_rate')}
    need(canonical(subset)==R3_EXIT,'Camera, last three poses, next pose, endpoints, boat, clock or label differs from the R3 handoff')
    need(canonical(read(root,S+'camera.json')['rail'][-4:])==R3_RAIL,'Last four camera controls differ from Unit 10')
    return subset

def native(root):
    protected=locked(root)
    boundary(root)
    scene=sha(safe(root,SCENE))
    need(scene!=R3_SCENE and read(root,'exit.json')['state'].startswith('R4'),'Expected fresh R4 build and export')
    check=read(root,'checks/visual-story.json')
    letters=read(root,'checks/lettering.json')
    shape=read(root,'checks/geometry.json')
    need(check['scene_sha256']==scene and not letters['exceptions'] and
         letters['tested']==shape['frames_tested']==2700,'Run export on the exact final R4 scene')
    return protected

def probe(file,*args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',file]))

def track(file,n):
    rows=probe(file,'-select_streams','a:0','-show_packets','-show_entries',
               'packet=pts,dts,duration,data_hash','-show_data_hash','sha256')['packets']
    need(len(rows)==1+(n*1600+1023)//1024,'Wrong AAC count')
    digest=hashlib.sha256()
    for i,row in enumerate(rows):
        start=(i-1)*1024
        need(row['pts']==row['dts']==start and row['duration']==min(1024,n*1600-start),'Wrong AAC clock')
        digest.update(f"{start},{row['duration']},{row['data_hash']}\n".encode())
    return digest.hexdigest()

def check_clock_and_sound(file,n,decode=True):
    streams=probe(file,'-show_streams')['streams']
    need(len(streams)==2,'Unexpected stream count')
    v,a=streams
    need(v['codec_name']=='h264' and v['width']==1280 and v['height']==720 and
         v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='30/1' and int(v['nb_frames'])==n and
         v['start_pts']==0 and int(v['duration_ts'])*30*int(v['time_base'].split('/')[0])==n*int(v['time_base'].split('/')[1]),
         'Unexpected picture format or clock')
    need(a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000' and
         a['time_base']=='1/48000' and a['start_pts']==0 and a['duration_ts']==n*1600,'Unexpected audio format or clock')
    rows=probe(file,'-select_streams','v:0','-show_packets','-show_entries','packet=pts,duration')['packets']
    num,den=map(int,v['time_base'].split('/'))
    need(len(rows)==n and all(int(q['pts'])*num*30==i*den and int(q['duration'])*num*30==den
        for i,q in enumerate(sorted(rows,key=lambda q:q['pts']))),'Missing, repeated or mistimed video packet')
    need(track(file,n)==AAC['unit' if n==2700 else 'joined'],'Audio changed relative to R3')
    if decode:
        sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','3','-i',file,
                '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)

def check_movie(file,entry):
    name,n=ROLES[entry['role']]
    need(entry['name']==name and entry['frames']==n and entry['bytes']==file.stat().st_size and
         entry['sha256']==sha(file),'Movie does not match this package')
    check_clock_and_sound(file,n)
    print('Verified',name,n,'frames, 30 fps, stereo track identical to R3',flush=True)

def verify_windows(assembly,stamp,rows):
    need(assembly['inputs']==stamp['inputs'] and assembly['settings']==stamp['settings'] and
         assembly['frames']==2700 and stamp['settings']['SIZE']==100,'Assembly settings do not match render')
    intervals=assembly['replacement_intervals_1based']
    def expand(ranges):
        out=[]
        for a,b in ranges:
            need(1<=a<=b<=2700 and (not out or out[-1]<a),'Overlapping, out-of-order or invalid range')
            out.extend(range(a,b+1))
        return out
    replaced=expand(intervals)
    need(replaced and expand([[q['first'],q['last']] for q in rows])==replaced,
         'Intervals do not cover the assembled replacement ranges exactly')
    listed=[[q['first'],q['last']] for q in rows]
    actual=assembly.get('actual_reels_1based',listed)
    selected=expand(actual)
    need(selected and all(pair in listed for pair in actual),'Unverified active reel')
    return len(selected)

def cache_files(root,cache):
    rows=read(root,'checks/intervals.json')
    stamp=sha(safe(root,'checks/render-inputs.json'))
    need(sha(safe(cache,'render-inputs.json'))==stamp,'Render cache comes from a different build')
    files={'render-inputs.json'}
    for row in rows:
        key=f"{row['first']:05d}"
        image=key+'.mp4'
        receipt=key+'.interval.json'
        need(read(cache,receipt)==row and row['sha256']==sha(safe(cache,image)) and
             row['render_inputs_sha256']==stamp,'Changed cached interval '+key)
        files.update([image,receipt])
    return files

def receipt(root):
    source=read(root,'source09.json')
    need(re.fullmatch('[0-9a-f]{40}',source['revision']) and source['revision']!=R3_REV
         and source['base_revision']==R3_REV,'Use the matching Unit 9 source revision')
    need(hashes(root,source['files'])==source['files'] and hashes(root,SUPPLEMENT)==source['supplement'],
         'Stale source index')
    assembly=read(root,'checks/assembly.json')
    stamp=read(root,'checks/render-inputs.json')
    spans=read(root,'checks/intervals.json')
    need(assembly['reels']==spans and assembly['assembler_sha256']==source['supplement']['assemble_r4.py'],
         'Reel list or assembly script does not match the producing run')
    need(sha(safe(root,SCENE))==stamp['inputs']['files'][SCENE],'Old scene in render cache')
    need(hashes(root,stamp['inputs']['files'])==stamp['inputs']['files'] and
         stamp['inputs']['shared']==read(root,DEPENDENCIES),'Different input set')
    tag=sha(safe(root,'checks/render-inputs.json'))
    need(all(row['render_inputs_sha256']==tag and re.fullmatch('[a-f0-9]{64}',row['sha256']) for row in spans),
         'Interval receipts refer to a different render')
    n=verify_windows(assembly,stamp,spans)
    films=assembly['films']
    names={v[0] for v in ROLES.values()}
    need(names-{ROLES['master'][0]}<=set(films)<=names,'Need standalone and through-nine R4 review films')
    sizes=source['film_bytes']
    need(set(sizes)==set(films) and all(int(sizes[k])>0 for k in sizes),'Missing media lengths')
    roles={role for role,(name,_) in ROLES.items() if name in films}
    need(assembly['source_r3']=={role:R3_SOURCE[role] for role in roles} and set(assembly['methods'])==roles,
         'Wrong prior media or verification scope')
    for role,method in assembly['methods'].items():
        name,total=ROLES[role]
        need(method['bytes']==sizes[name] and method['verified_video_packets']==total and
             method['matched_aac_packets']==(1+(total*1600+1023)//1024) and method['changed_packet_rows']>0,
             'Missing edited pictures or invalid verification counts for '+role)
        if role=='unit':
            need(method['protected_video_packets']==total-n,'Unexpected standalone edit extent')
            continue
        all_windows=[]
        for q in method['encoded_windows']:
            a,b=q['joined_interval_0based']
            need(22106<=a<b<=24806 and (not all_windows or all_windows[-1]<a),'Overlap with locked pictures')
            all_windows.extend(range(a,b))
        need(method['protected_video_packets']==total-len(all_windows) and
             {22106+f-1 for lo,hi in assembly['actual_reels_1based'] for f in range(lo,hi+1)}.issubset(all_windows),
             'Encoded windows do not contain all edits')
        if role=='master':
            need(method['unit_9_decoded_yuv_frames_verified']==2700,'Missing master decode verification')
    need(all(re.fullmatch('[0-9a-f]{64}',h) and h not in R3_SOURCE.values() for h in films.values()),
         'Stale or invalid movie pins')
    rebuild=read(root,'checks/rebuild.json')
    need(rebuild['scene_sha256']==sha(root/SCENE) and len(rebuild['rgb_sha256'])>=4,
         'Missing or stale clean rebuild comparison')
    need(canonical(hashes(root,locked(root)|set(source['files'])|REPORTS|{SCENE}))==rebuild['source_set_sha256'],
         'Clean rebuild used different sources')
    intake=dict(
        standalone=ROLES['unit'][0],
        relative_to='directory containing verify.py',
        review_args=['--prior-sha256',films[ROLES['unit'][0]],'--prior-camera',S+'camera.json',
                     '--prior-timing',S+'timing.json','--prior-exit','exit.json'],
        score_args=['--prior-timing',S+'timing.json','--prior-exit','exit.json'],
        lead_in_local_frames_inclusive=[2551,2700],unit10_first_joined_frame=24807,
        next_score_sample_48khz=26427462,
        join_status='Incoming state only. Test the actual Unit 10 performance and bridge in the next build.')
    return dict(schema='direction.unit09.private.r4',revision=source['revision'],scene_sha256=sha(root/SCENE),
        mix_sha256=sha(root/(A+'Unit-09.wav')),timing_sha256=sha(root/(S+'timing.json')),
        approved_sha256=sha(root/(S+'approved.json')),camera_sha256=sha(root/(S+'camera.json')),
        exit_sha256=sha(root/'exit.json'),replacement_frames=n,unit10_intake=intake,
        films=[dict(name=name,role=k,sha256=films[name],frames=count,bytes=sizes[name]) for k,(name,count)
               in ROLES.items() if name in films])

def verify(root,films=(),cache=None):
    data=checked(root)
    protected=native(root)
    source=read(root,'source09.json')
    expected=protected|set(source['files'])|SUPPLEMENT|REPORTS|NEW|{SCENE}
    need(set(data)==expected,'Unexpected R4 membership')
    q=receipt(root)
    need(read(root,'checks/receipt.json')==q,'Receipt mismatch')
    if cache:
        need(cache_files(root,cache)==set(checked(cache)),'Unexpected cache membership')
    for file in films:
        h=sha(file)
        row=next((item for item in q['films'] if item['sha256']==h),None)
        need(row,'Wrong movie for this package')
        check_movie(file,row)
    print('Verified',len(data),'files, including 41 shared assets, measured clock and outgoing Unit 10 state',flush=True)
    return q

def replay(root):
    """Rebuild with no prebuilt scene, cached pictures or reference movies in the working copy."""
    proof=read(root,'checks/rebuild.json')
    scene=read(root,'source09.json')
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
             THREADS=os.getenv('THREADS','3'),**{k:str(v) for k,v in proof['settings'].items()})
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp).resolve()
        fresh=base/'clean'
        for key in (set(scene['files'])|locked(root)):
            path=fresh/key
            path.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(safe(root,key),path)
        (fresh/SCENE).parent.mkdir(parents=True,exist_ok=True)
        (fresh/'checks').mkdir()
        numbers=sorted(map(int,proof['rgb_sha256']))
        for cmd in [['build'],['audit'],['render',base/'renders',*map(str,numbers)]]:
            sp.run([sys.executable,'-B','run.py',*cmd],env=env,cwd=fresh,check=True)
        for i in numbers:
            need(rgb_digest(base/'renders'/f'{i:05d}.png')==proof['rgb_sha256'][str(i)],
                 'Rebuilt image mismatch at '+str(i))
    print('Cold source replay matched RGB at',numbers)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--film',action='append',type=Path,default=[],help='Repeat to check multiple supplied movies')
    parser.add_argument('--cache',type=Path,help='Optional separate extracted render cache')
    parser.add_argument('--rebuild',action='store_true',help='Rebuild in isolation and compare decoded RGB at all recorded sample poses')
    a=parser.parse_args()
    verify(R,a.film,a.cache.resolve() if a.cache else None)
    if a.rebuild:
        replay(R)
