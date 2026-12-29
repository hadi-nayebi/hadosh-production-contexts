"""Verify, replay and package Direction Unit 9 R5. Use --legacy-r4 for the original R4 archive."""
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

def check_clock_and_sound(file,n,decode=True,expected_r5=False):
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
    audio_hash=track(file,n)
    if not expected_r5:need(audio_hash==AAC['unit' if n==2700 else 'joined'],'Audio changed relative to R3')
    if decode:
        sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-i',file,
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

# R4 remains independently checkable with --legacy-r4. Its AAC, 2700-frame
# cut, archived report hashes and replacement-window checks are intentionally
# never treated as the reference soundtrack or duration of the new edit.
N = 2394
START = 22106
TOTAL = N+START
SCORE = 22107462+N*1600
PRIOR = '8ff4b507ab0f74128203fec4700d986ac9305ad982140ca9a4960980b844dfcc'
PRIOR_REVIEW = '76c14d935c53363af9e6bd21366bd86d30defbdb93b95d659be0c220aa0ef13f'
PRIOR_AUDIO = '8afe8a81098599f36a04c073b88656e95e5c856fbb3f7cbf447f6342acedba81'
PRIOR_PCM = '77bee29b8371bb32ecf690e529f6edc30d09eb4f0e91ebbc674366050931e02f'
BASE = '7705fc84479c4aecc9c9ca859ec03566ab29a31f'
PINS5 = 'a8c88834a94f961f2b4a3595c3dc51112003520bb25a6d48900840dbcbf21f48'
R5_FILMS = {'unit':('Direction-Unit-09-R5.mp4',N),
            'phone':('Direction-Units-01-09-R5-Review.mp4',TOTAL),
            'master':('Direction-Units-01-09-R5.mp4',TOTAL),
            'lead':('Direction-Unit-09-R5-Lead.mp4',150)}
SETTINGS = dict(SAMPLES=4,SIZE=100,GLOW=1)
ASSEMBLY = {'assembly.json','master-audio.json','review-audio.json','standalone-sound.json',
            'sound.json','bridge.json'}
POSES = (1,631,901,1312,1361,1857,2241,2394)
R5_REPORTS = REPORTS|{'checks/rebuild.json','checks/motion.json','checks/links.json'}
R5_SUPPLEMENT = SUPPLEMENT|{'inspect09.py','assemble_r5.py','volumes09.py','export_r5.py','reuse09.py'}
EVIDENCE = {'checks/'+k for k in ASSEMBLY}|{'checks/render-inputs.json','checks/intervals.json',
           'checks/receipt.json','source09.json'}

def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    target=path.with_suffix('.writing')
    with target.open('x') as f:
        json.dump(data,f,indent=2,sort_keys=True,ensure_ascii=False)
        f.write('\n')
    target.replace(path)

def copyset(src,dst,keys):
    for k in sorted(keys):
        p=safe(src,k)
        (dst/k).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,dst/k)

def inventory(root):
    return {p.relative_to(root).as_posix() for p in root.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and p.name!='SHA256SUMS'}

def freeze(root):
    members=hashes(root,inventory(root))
    with (root/'SHA256SUMS').open('x') as f:
        f.writelines(f'{h}  {k}\n' for k,h in members.items())
    need(checked(root)==members,'Sealed inventory changed')

def access(root):
    pins=read(root,DEPENDENCIES)
    need(len(pins)==41 and hashes(root,{'filmwork/'+k for k in pins})==
         {'filmwork/'+k:h for k,h in pins.items()},'Shared dependency changed')
    protected={'filmwork/'+k for k in pins}|{DEPENDENCIES,'Unit-09.srt'}
    protected.update(S+k+'.json' for k in ('approved','entrance','render','timing'))
    protected.update(A+k for k in ('mix09.json','timing.json','music09.flac','Dialogue.wav','Unit-09.wav'))
    protected.update(A+'takes/'+c+'.wav' for c in TAGS if c!='B085.1')
    need(len(protected)==63 and canonical(hashes(root,protected))==PINS5,
         'Check shared assets, measured R5 voice, approved wording, score and R7 entrance')
    t,approval,plan,layout=(read(root,S+k+'.json') for k in ('timing','approved','render','map'))
    def speech(d):return [(c['id'],c.get('text') or '') for c in d['cues']]
    need(speech(t)==speech(approval) and [i for i,_ in speech(t)]==TAGS and
         t['performance']=='measured' and not t.get('study_only') and
         t['frames']==plan['frame_end']==N and t['samples']==N*1600 and t['sample_rate']==48000 and
         t['fps']==30 and [[c['id'],round(c['start']*30)+1] for c in t['cues']]==plan['markers'],
         'Wrong R5 markers, words or clock')
    need(len(layout['language'])>=13 and layout['language']['Turkish'][1]=='tekne' and
         dict(speech(t))['B086'].endswith('bateau, Boot, fune, tekne.'),'Missing language or pickup')
    mix=read(root,A+'mix09.json')
    need(mix['mix_sha256']==sha(root/(A+'Unit-09.wav')) and
         mix['dialogue_sha256']==sha(root/(A+'Dialogue.wav')) and
         mix['timing_sha256']==sha(root/(A+'timing.json'))==sha(root/(S+'timing.json')) and
         mix['music']['excerpt_sha256']==sha(root/(A+'music09.flac')) and
         mix['music']['last_sample_exclusive']==SCORE and mix['music']['playback_rate']==1,'Wrong score')
    return protected

def final_pose(root):
    e=read(root,'exit.json')
    need(e['state'].startswith('R5') and e['frames']==N and e['score_sample_next']==SCORE and
         e['from_beat']=='B086.6' and e['to_beat']=='B087' and len(e['active'])==13 and
         set(e['languages'])==set(read(root,S+'map.json')['language']),'Wrong outgoing state')
    # Normalize only clock labels, then require the actual pre-existing
    # camera matrices, velocity, labels, concept transforms and colors.
    preserved={k:e[k] for k in ('camera','active','world_origin','english_mean','boat_step_world',
        'labels','score_sample_next','fps','frames','from_beat','to_beat','audio_rate')}
    for p in e['camera']['last_three']+[e['camera']['next_sample']]:
        p['frame']+=2700-N
    preserved.update(frames=2700,score_sample_next=26427462)
    need(canonical(preserved)==R3_EXIT and
         canonical(read(root,S+'camera.json')['rail'][-4:])==R3_RAIL,'Exit optics, boat or active tips changed')

def check_export(root):
    final_pose(root)
    story=read(root,'checks/visual-story.json')
    geom=read(root,'checks/geometry.json')
    glyph=read(root,'checks/lettering.json')
    names=read(root,S+'map.json')['language']
    need(story['scene_sha256']==sha(root/SCENE) and glyph['tested']==geom['frames_tested']==N and
         not glyph['exceptions'] and geom['entry_max_object_error']<.000045 and
         story['language_names']==sorted(names) and story['minimum_yacht_or_pin_alpha']>.15 and
         story['word_count']>360 and story['word_cap_fraction_bound']<.18 and
         story['calculator_error']<.00005 and story['carrier_position_error']<.00004,
         'Export the current scene with run.py export and resolve continuity errors')

def image_files(root):
    import render_stamp09
    return render_stamp09.sources(root)['files']

def picture_set(root):
    return set(image_files(root))|{'filmwork/'+k for k in read(root,DEPENDENCIES)}|{DEPENDENCIES}

def viewer_set(root):
    return (picture_set(root)-{SCENE})|{'Unit-09.srt','assemble09.py','edit_test.py','continuity.py'}

def private_set(root):
    # Only produced takes and the single approved score excerpt belong here.
    # No raw pickup, provider metadata, discarded takes or voice identity data.
    return (viewer_set(root)|access(root)|{
      'cumulative_audio.py','preflight09.py','prepare_through08.py','test_join.py',
      *(A+s+'.py' for s in ('bridge09','ingest09','listen09','mix09','pickup09','remix',
                           'split_session09','test_pacing09'))})

def native_links(target):
    # Run inside Blender. Compare evaluated curve ends, not control points.
    import bpy
    from mathutils import Vector as V
    from bpy_extras.object_utils import world_to_camera_view
    scene=bpy.context.scene
    need(bpy.app.version[:3]==(4,3,2) and scene.frame_end==N,'Use the R5 scene in Blender 4.3.2')
    need(Path(bpy.data.filepath).resolve()==(R/SCENE),'Check scene location')
    sys.path.insert(0,str(R/'filmwork/kit'))
    from clock09 import curve,points
    knots=json.loads(scene['staging_clock'])
    need(knots==[list(row) for row in points()],'Stale Blender timeline')
    at=curve(knots)
    objects=scene.objects
    e=read(R,'exit.json')
    camera=scene.camera
    observed=[]
    for p in e['camera']['last_three']+[e['camera']['next_sample']]:
        scene.frame_set(p['frame'])
        matrix=[list(r) for r in camera.matrix_world]
        need(matrix==p['optical_world'] and camera.data.lens==p['lens'],'Reported and evaluated optics differ')
        observed.append(p['frame'])
    need(observed==list(range(N-2,N+2)),'Missing camera sample')
    scene.frame_set(N)
    for k,row in e['active'].items():
        need(list(objects['Tip | '+k].matrix_world.translation)==row['tip'],'Drifting tip '+k)
        for part in ('shaft','head'):
            ob=objects['Concept | '+k+' · '+part]
            need([list(v) for v in ob.matrix_world]==row[part]['world'] and
                not ob.hide_render and ob.color[3]>.9,'Detached or hidden concept '+k)
    hull=[o for o in objects if o.name.startswith('Yacht | traveller | ') and not o.hide_render]
    need(len(hull)==4 and min(o.color[3] for o in hull)>.85,'Missing outbound yacht')
    def px(v):
        q=world_to_camera_view(scene,camera,v)
        need(q.z>0,'Point behind camera')
        return V((1280*q.x,720*q.y))
    def frame(t):return round(at(t*30+1))
    result=[]
    for i,row in enumerate(read(R,S+'examples.json')['pairs']):
        a,b=row['languages']
        path=objects['Evidence | '+a+' / '+b]
        need(json.loads(path['examples'])==row['lines'],'Sentence text changed')
        traces=[objects[f'Trace {i} | {k} • sweep'] for k in (a,b)]
        heads=[objects[f'Sentence tip | {i} | {k} · head'] for k in (a,b)]
        begin=row['start']
        gaps=[]
        first,last=frame(begin+.36),frame(begin+1.84)
        for f in list(range(first,last+1))+[frame(54.79),frame(55.12)]:
            scene.frame_set(f)
            live=path.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh=live.to_mesh()
            try:
                n=len(path.data.splines[0].points)
                need(len(mesh.vertices)%n==0 and live.data.bevel_factor_end>.999 and
                     not path.hide_render and path.color[3]>.34,'Unseated or incomplete strand')
                width=len(mesh.vertices)//n
                ends=[live.matrix_world @ (sum((mesh.vertices[j*width+k].co for k in range(width)),V())/width)
                      for j in (0,n-1)]
            finally:
                live.to_mesh_clear()
            for x,h in zip(ends,heads):
                y=h.matrix_world@V((0,0,1))
                gaps.append(((x-y).length,(px(x)-px(y)).length))
            if f==(first+last)//2:
                need(all(not ob.hide_render and ob.color[3]>.25 for ob in traces),'Invisible reference trace')
        w,p=map(max,zip(*gaps))
        need(w<.11 and p<1.,f'Joint {i} moved by {p:.3f} pixels')
        result.append(dict(languages=[a,b],samples=len(gaps),pull_frames=[first,last],
                           max_gap_native_px=p,max_gap_scene_units=w))
    write(target,dict(blender=bpy.app.version_string,scene_sha256=sha(R/SCENE),
          camera_samples=observed,exit_tips=len(e['active']),yacht_curves=len(hull),pairs=result))
    print('Checked 13 tips, yacht, last three poses and next pose. Joint gaps',result,flush=True)

def motion_ok(root):
    links=read(root,'checks/links.json')
    report=read(root,'checks/motion.json')
    need(links['scene_sha256']==sha(root/SCENE) and links['camera_samples']==list(range(N-2,N+2)) and
        len(links['pairs'])==len(report['pulls'])==3 and
        all(v['samples']>=20 and v['max_gap_native_px']<1. for v in links['pairs']) and
        not report['checks'] and report['frames']==N and report['next_unit_frame']==TOTAL+1 and
        report['next_score_sample']==SCORE and
        all(a['readable_seeds']==13 and a['inherited']>=.90 for a in report['return_samples']),
        'Verify actual motion and the English return')
    for row in report['pulls']:
        x,y=row['first_visible'],row['last_visible']
        need(x['px']-y['px']>=25 and x['degrees']-y['degrees']>5,
             'Check visible movement on both the 420-pixel view and the sphere')

def env5():
    return dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
                THREADS=os.getenv('THREADS','2'),**{k:str(v) for k,v in SETTINGS.items()})

def run5(root,*args):
    sp.run([sys.executable,'-B','run.py',*map(str,args)],check=True,cwd=root,env=env5())

def probe5(root,script,*args):
    sp.run([os.getenv('BLENDER','blender'),'-t',env5()['THREADS'],'-b','--factory-startup',
            '--disable-autoexec',root/SCENE,'--python-exit-code','1','-P',root/script,'--',*args],
             check=True,cwd=root,env=env5())

def samples(root,target,poses=POSES):
    run5(root,'render',target,*poses)
    return {str(n):rgb_digest(target/f'{n:05d}.png') for n in poses}

def cold(root,stage,expected):
    copyset(root,stage,viewer_set(root))
    (stage/SCENE).parent.mkdir(exist_ok=True,parents=True)
    (stage/'checks').mkdir()
    run5(stage,'build')
    run5(stage,'audit')
    run5(stage,'edit-test',stage.parent/'scratch-edit')
    actual=samples(stage,stage.parent/'rebuilt')
    need(actual==expected,'Independent RGB replay differs at '+str([n for n in actual if actual[n]!=expected.get(n)]))
    print('Clean rebuild matched all native RGB pixels at',POSES,flush=True)

def prove(root,viewer):
    access(root)
    final_pose(root)
    basis=canonical(hashes(root,picture_set(root)))
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d).resolve()
        run5(root,'audit')
        sp.run([sys.executable,'-B',root/(A+'test_pacing09.py')],check=True,cwd=root,env=env5())
        probe5(root,'verify.py','--native-links',tmp/'links.json')
        probe5(root,'inspect09.py',tmp/'motion.json')
        rgb=samples(root,tmp/'reference')
        stage=tmp/'clean'
        cold(root,stage,rgb)
        if viewer:
            make_viewer(stage,viewer,rgb)
        need(basis==canonical(hashes(root,picture_set(root))),'Inputs changed during proof')
        for name in ('links.json','motion.json'):
            write(root/'checks'/name,read(tmp,name))
        motion_ok(root)
        proof=dict(blender='4.3.2',rgb_sha256=rgb,scene_sha256=sha(root/SCENE),settings=SETTINGS,
            source_set_sha256=basis,checks=['packed-mix','three-relative-libraries','exit-optics',
            'evaluated-link-ends','screen-and-world-pulls','English-return','reversible-title',
            'independent-clean-picture-build-with-final-stereo-track'])
        write(root/'checks/rebuild.json',proof)
        print('R5 proof',proof,flush=True)

def require_proof(root):
    proof=read(root,'checks/rebuild.json')
    need(proof['settings']==SETTINGS and proof['scene_sha256']==sha(root/SCENE) and
         proof['source_set_sha256']==canonical(hashes(root,picture_set(root))) and
         set(map(int,proof['rgb_sha256']))==set(POSES),'Run --prove on this exact build')
    motion_ok(root)
    return proof

VIEWER_NOTES = """# Direction · Unit 9 · Language space

Open `filmwork/unit9-final/Picture-09-GEN.blend` in Blender 4.3.2. Keep the extracted directory together. The 79.8-second scene uses a single 35 mm camera, 2,394 frames at 30 fps, the linked grid, arrow profiles and yacht, and a synchronized stereo mix at 48 kHz. Use camera view and play from frame 1 with sound enabled.

## Check this copy

Use Python 3.12, Pillow, Blender 4.3.2 and FFmpeg with libx264. Run these commands in the extracted folder. Set BLENDER to the executable path if needed.

```bash
python3 -B verify.py
python3 -B verify.py --rebuild
```

The first check compares every supplied file against its checksum and opens the scene in Blender to test its three libraries, fonts, drivers and packed soundtrack. The second builds a new scene in a temporary directory from source and compares the full RGB pixels of selected renders. Different Blender versions or processor architectures may change pixels slightly.

## Edit and render

Keep the original intact. Run the commands below in an independent work copy. The build command replaces that copy's generated Blender scene. Save direct Blender edits under another filename first.

- Edit the camera in `filmwork/unit9-build/spec/camera.json` and the illustrative bearings and word populations in `map.json` in that same folder. Distances between languages in this illustration are schematic.
- Edit the translation examples in `examples.json`. Their motion is in `filmwork/kit/training09.py`. The irregular word groups and shared rays use `atlas09.py`. The same yacht follows the moving meaning step in `traveller09.py`.
- Use `timing.json` for the spoken cues and `render.json` for the final frame markers. Keep the finished stereo soundtrack at its original speed. `Unit-09.srt` contains optional captions.

```bash
python3 -B run.py build
python3 -B run.py audit
python3 -B run.py render ../sample-poses 1 631 901 1312 1361 1857 2241 2394
python3 -B run.py render ../all-frames 1:2394
python3 -B run.py encode ../all-frames ../Unit09-edit.mp4
```

Use a fresh render directory for each build. Run the full render and encode only when ready. A complete image sequence needs additional disk space. The soundtrack here is the finished mix. This package confers no publication or sharing permission.
"""
VIEWER_TEST = r'''"""Check the editable Unit 9 picture and optionally rebuild it without the existing scene."""
import argparse,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
def require(flag,reason):
    if not flag:raise ValueError(reason)
def run(p,*args):
    env=dict(os.environ,SAMPLES='4',SIZE='100',GLOW='1',THREADS=os.getenv('THREADS','2'))
    subprocess.run([sys.executable,'-B','run.py',*map(str,args)],check=True,cwd=p,env=env)
args=argparse.ArgumentParser(description=__doc__)
args.add_argument('--rebuild',action='store_true')
options=args.parse_args()
rows={}
for line in (root/'SHA256SUMS').read_text().splitlines():
    h,name=line.split('  ',1)
    path=root/name
    require(name not in rows and path.resolve()==path and path.is_relative_to(root),'Unsafe member')
    with path.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==h,'Check '+name)
    rows[name]=path
actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
require(actual==set(rows)|{'SHA256SUMS'},'Unexpected or missing files')
run(root,'audit')
print('Checked',len(rows),'files and native scene')
if options.rebuild:
    from PIL import Image
    poses=json.loads((root/'checks/poses.json').read_text())
    with tempfile.TemporaryDirectory() as folder:
        base=Path(folder)
        p=base/'scene'
        for name,source in rows.items():
            target=p/name
            target.parent.mkdir(exist_ok=True,parents=True)
            if name!='filmwork/unit9-final/Picture-09-GEN.blend':shutil.copyfile(source,target)
        run(p,'build')
        run(p,'audit')
        run(p,'render',base/'frames',*sorted(map(int,poses)))
        for n,expected in poses.items():
            with Image.open(base/'frames'/f'{int(n):05d}.png') as image:
                require(image.mode=='RGB' and image.size==(1280,720) and
                        hashlib.sha256(image.tobytes()).hexdigest()==expected,'Render mismatch '+n)
    print('Matched',len(poses),'fresh native renders')
'''

def archive(source,target,keys=None):
    from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
    members=sorted(keys or (set(checked(source))|{'SHA256SUMS'}))
    with ZipFile(target,'x',compression=ZIP_DEFLATED) as z:
        for name in members:
            info=ZipInfo(name)
            info.compress_type=ZIP_DEFLATED
            info.external_attr=0o100644<<16
            with safe(source,name).open('rb') as f,z.open(info,'w') as dst:
                shutil.copyfileobj(f,dst)
    with ZipFile(target) as z:
        need(z.namelist()==members and z.testzip() is None,'Damaged or incomplete archive')
        for name in members:
            with z.open(name) as fp:
                need(hashlib.file_digest(fp,'sha256').hexdigest()==sha(source/name),'Archive mismatch '+name)
    return dict(name=target.name,sha256=sha(target),bytes=target.stat().st_size)

def make_viewer(stage,viewer,rgb):
    need(not viewer.exists(),'Choose an unused viewer ZIP filename')
    viewer.parent.mkdir(exist_ok=True,parents=True)
    need(not list((stage/'checks').iterdir()),'Unexpected production reports in viewer build')
    (stage/'README.md').write_text(VIEWER_NOTES)
    (stage/'verify.py').write_text(VIEWER_TEST)
    write(stage/'checks/poses.json',rgb)
    files=inventory(stage)
    need(files==viewer_set(stage)|{SCENE,'README.md','verify.py','checks/poses.json'},'Unexpected snapshot member')
    need({f for f in files if f.startswith(A)}=={A+'Unit-09.wav'},'Only the stereo mix may accompany the scene')
    for key in files:
        if key.endswith(('.py','.md','.json','.srt')):
            need(not re.search(r'fal\.ai|api[_-]key\s*=|/mnt/data|/workspace/|drive\.google|github\.com/|request[_-]id\s*[=:]|bearer [A-Za-z0-9]+',
                               (stage/key).read_text(),re.I),'Review viewer metadata in '+key)
    freeze(stage)
    with tempfile.TemporaryDirectory(dir=viewer.parent) as d:
        from zipfile import ZipFile
        base=Path(d)
        target=base/viewer.name
        row=archive(stage,target)
        with ZipFile(target) as z:z.extractall(base/'extracted')
        sp.run([sys.executable,'-B','verify.py'],check=True,env=env5(),cwd=base/'extracted')
        target.rename(viewer)
    print('Viewer ZIP',row,flush=True)

def check_films5(root,assembly):
    need(assembly['frames']==N and assembly['joined_frames']==TOTAL and
         assembly['next_joined_frame_1based']==TOTAL+1 and assembly['next_score_sample_48khz']==SCORE and
         assembly['assembler_sha256']==sha(root/'assemble_r5.py') and
         assembly['prefix_sha256']==PRIOR and assembly['prior_review_sha256']==PRIOR_REVIEW,
         'Check source, assembly adapter and R5 clocks')
    master=assembly['master']
    review=assembly['review']
    lead=assembly['lead']
    need(master['protected_picture_packets']==START and master['appended_picture_packets']==N and
         master['matched_picture_packets']==TOTAL and master['verified_decoded_tail']==N and
         re.fullmatch('[0-9a-f]{64}',master['tail_yuv420p_sha256']) and 0<master['mean_delta_8_to_9_rgb_255']<5,
         'Master entrance or lossless picture verification missing')
    stop=review['protected_picture_packets']
    need(START-300<=stop<=START and review['matched_picture_packets']==TOTAL and
         review['appended_picture_packets']==TOTAL-stop and review['reencoded_joined_frames_1based']==[stop+1,TOTAL]
         and 0<review['mean_y_ssim']<=1,'Review picture coverage mismatch')
    need(lead['local_frames_1based']==[N-149,N] and lead['pictures']==150 and
         lead['insert_in_master'] is False,'Invalid five-second lead')
    shots=assembly['films']
    need(set(shots)=={name for name,count in R5_FILMS.values()} and
         len({row['sha256'] for row in shots.values()})==4,'Missing or duplicated film')
    result=[]
    for role,(name,n) in R5_FILMS.items():
        row=shots[name]
        need(row['frames']==n and row['bytes']>0 and re.fullmatch('[0-9a-f]{64}',row['sha256']),
             'Invalid movie receipt '+name)
        result.append(dict(role=role,name=name,**row))
    bridge=read(root,'checks/bridge.json')
    need(bridge['first_unit9_sample']==360*1600 and bridge['prior_frames']==360 and
         bridge['joined_samples']==(360+N)*1600 and bridge['speech_samples_changed']==0 and
         bridge['source_at_join']==22107462,'Bridge changed')
    encoded=read(root,'checks/standalone-sound.json')
    need(encoded['mix_sha256']==sha(root/(A+'Unit-09.wav')) and encoded['encoded']['samples']==N*1600 and
         encoded['timing_sha256']==sha(root/(S+'timing.json')),'Missing measured soundtrack')
    for row in encoded['encoded']['stem_correlations'].values():
        need((row['dialogue'] is None or row['dialogue']>=.99) and row['music']>=.74,'Check decoded mix')
    reference=read(root,'checks/sound.json')
    for key,role in [('sound',None),('master-audio','master'),('review-audio','phone')]:
        sound=read(root,'checks/'+key+'.json')
        need(sound['frames']==TOTAL and sound['samples']==TOTAL*1600 and
             sound['source_sha256']==PRIOR and sound['bridge_sha256']==bridge['sha256'] and
             sound['unit9_start_sample']==START*1600 and sound['protected_stereo_sample_frames']==35337216 and
             sound['prefix_packets']==34510 and sound['audio_packets']==1+(TOTAL*1600+1023)//1024 and
             sound['packet_identity_verified'] and sound['pcm_identity_verified'] and
             sound['bridge_and_unit9_correlation']>.995 and sound['first_new_packet_residual_dbfs']<-55 and
             sound['prefix_packet_manifest_sha256']==PRIOR_AUDIO and sound['prefix_pcm_f32le_sha256']==PRIOR_PCM and
             sound['audio_packet_manifest_sha256']==reference['audio_packet_manifest_sha256'] and
             (not role or sound['output_sha256']==shots[R5_FILMS[role][0]]['sha256']),
             'Missing or changed protected audio evidence '+key)
    return result

def intervals5(root,assembly):
    import render_stamp09
    stamp=read(root,'checks/render-inputs.json')
    tag=sha(root/'checks/render-inputs.json')
    need(stamp['inputs']==render_stamp09.sources(root) and stamp['settings']==SETTINGS,'Stale render cache')
    rows=read(root,'checks/intervals.json')
    if 'intervals' in assembly:
        info=assembly['intervals']
        need(info['reels']==rows and info['settings']==SETTINGS and info['matched_packets']==N and
             info['render_inputs_sha256']==tag,'Assembly uses other reels')
    else:
        need('input_unit_sha256' in assembly,'Unknown picture source')
    next_frame=1
    for row in rows:
        need(row['first']==next_frame<=row['last']<=N and row['render_inputs_sha256']==tag and
             re.fullmatch('[0-9a-f]{64}',row['sha256']),'Stale, missing or overlapping reel')
        next_frame=row['last']+1
    need(next_frame==N+1,'Missing final reel')
    return rows

def receipt5(root):
    source=read(root,'source09.json')
    need(source['base_revision']==BASE and source['revision']!=BASE and re.fullmatch('[a-f0-9]{40}',source['revision']),
         'Specify a committed R5 source revision')
    need(source['files']==hashes(root,private_set(root)-access(root)) and
         source['supplement']==hashes(root,R5_SUPPLEMENT),'Source or review tools changed')
    proof=require_proof(root)
    check_export(root)
    assembly=read(root,'checks/assembly.json')
    films=check_films5(root,assembly)
    rows=intervals5(root,assembly)
    digest=films[0]['sha256']
    intake=dict(standalone=films[0]['name'],relative_to='directory containing verify.py',
        review_args=['--prior-sha256',digest,'--prior-camera',S+'camera.json',
                     '--prior-timing',S+'timing.json','--prior-exit','exit.json'],
        score_args=['--prior-timing',S+'timing.json','--prior-exit','exit.json'],
        lead_in_local_frames_inclusive=[N-149,N],unit10_first_joined_frame=TOTAL+1,
        next_score_sample_48khz=SCORE,
        join_status='Incoming state only. Use the lead once for review and append only new pictures.')
    return dict(schema='direction.unit09.private.r5',revision=source['revision'],fps=30,
        frames=N,joined_frames=TOTAL,scene_sha256=sha(root/SCENE),mix_sha256=sha(root/(A+'Unit-09.wav')),
        timing=S+'timing.json',timing_sha256=sha(root/(S+'timing.json')),
        approved_sha256=sha(root/(S+'approved.json')),camera_controls=S+'camera.json',
        camera_sha256=sha(root/(S+'camera.json')),exit='exit.json',exit_sha256=sha(root/'exit.json'),
        unit_9_start_joined_frame_1based=START+1,unit_10_start_joined_frame_1based=TOTAL+1,
        next_score_sample=SCORE,lead_in_preview_only_frames=150,replacement_frames=N,
        intervals=len(rows),rebuild_pose_frames=sorted(map(int,proof['rgb_sha256'])),
        unit10_intake=intake,films=films)

def verify5(root,films=(),cache=None):
    members=checked(root)
    allowed=private_set(root)|R5_SUPPLEMENT|R5_REPORTS|EVIDENCE|{SCENE}
    need(set(members)==allowed,'Extra or missing R5 files '+str(sorted(set(members)^allowed)))
    receipt=receipt5(root)
    need(receipt==read(root,'checks/receipt.json'),'Stale R5 receipt')
    if cache:
        need(cache_files(root,cache)==set(checked(cache)),'Unexpected cache membership')
    for file in films:
        h=sha(file)
        row=next((q for q in receipt['films'] if h==q['sha256']),None)
        need(row and file.stat().st_size==row['bytes'],'Wrong movie for this package: '+file.name)
        check_clock_and_sound(file,row['frames'],expected_r5=True)
        if row['role'] in ('phone','master'):
            from cumulative_audio import packets
            measures=packets(file,TOTAL*1600)
            need(measures['prefix_packet_manifest_sha256']==PRIOR_AUDIO and
                 measures['audio_packet_manifest_sha256']==read(root,'checks/sound.json')['audio_packet_manifest_sha256'],
                 'Joined audio differs from bridge or protected prefix')
        print('Decoded and verified',row['name'],row['frames'],'pictures, stereo clock and byte identity',flush=True)
    print('Verified',len(members),'R5 members, 41 shared inputs and the complete outgoing state',flush=True)
    return receipt

def seal(root,movies,cache,revision,out):
    need(not out.exists(),'Choose an unused package directory')
    need(re.fullmatch('[a-f0-9]{40}',revision) and revision!=BASE,'Specify the committed R5 revision')
    check_export(root)
    require_proof(root)
    assembly=read(movies,'assembly.json')
    need('intervals' in assembly,'Seal the complete assembly from the verified render reels')
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as path:
        temp=Path(path).resolve()
        stage=temp/'source'
        packed=temp/'deliverables'
        packed.mkdir()
        copyset(root,stage,private_set(root)|R5_SUPPLEMENT|R5_REPORTS|{SCENE})
        copyset(movies,stage/'checks',ASSEMBLY)
        copyset(cache,stage/'checks',{'render-inputs.json'})
        write(stage/'checks/intervals.json',assembly['intervals']['reels'])
        source=dict(base_revision=BASE,revision=revision,files=hashes(stage,private_set(stage)-access(stage)),
                    supplement=hashes(stage,R5_SUPPLEMENT))
        write(stage/'source09.json',source)
        receipt=receipt5(stage)
        write(stage/'checks/receipt.json',receipt)
        freeze(stage)
        sub=temp/'cache'
        sub.mkdir()
        # Exclude partial work, pose images and transient logs from the sealed cache.
        copyset(cache,sub,cache_files(stage,cache))
        freeze(sub)
        verify5(stage,[safe(movies,f['name']) for f in receipt['films']],sub)
        # The relocated copy must resolve all native linked assets and the packed sound.
        run5(stage,'audit')
        receipt['packages']=[archive(stage,packed/'Direction-Unit-09-R5-Blender.zip'),
                             archive(sub,packed/'Direction-Unit-09-R5-Cache.zip')]
        write(packed/'Direction-Unit-09-R5-Manifest.json',receipt)
        need(not out.exists(),'Output appeared during verification')
        packed.rename(out)
    print('Verified and packaged',out,flush=True)

def reuse_evidence(root,base):
    # Accept only the identical native scene, every hashed picture input and
    # the same operators. A different camera, voice or script needs a new test.
    proof=require_proof(base)
    final_pose(root)
    access(root)
    need(canonical(hashes(root,picture_set(root)))==proof['source_set_sha256'] and
         proof['scene_sha256']==sha(root/SCENE),'Rebuild proof belongs to another picture')
    for file in ('inspect09.py','edit_test.py','exit.json',A+'test_pacing09.py'):
        need(sha(safe(root,file))==sha(safe(base,file)),'Check changed file '+file)
    for label in ('motion.json','links.json','rebuild.json'):
        write(root/'checks'/label,read(base,'checks/'+label))
    require_proof(root)
    print('Imported native evidence from the identical production copy',flush=True)

def main5():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--film',action='append',type=Path,default=[],help='Repeat to decode and check multiple movies')
    p.add_argument('--cache',type=Path,help='Private extracted cache, or the live render folder for --seal')
    p.add_argument('--rebuild',action='store_true',help='Rebuild the picture and compare native RGB samples')
    p.add_argument('--prove',action='store_true',help='Produce the independent Blender, link and RGB reports')
    p.add_argument('--use-proof',type=Path,help='Import proof reports from the identical fully tested work copy')
    p.add_argument('--viewer',type=Path,help='Produce a separate picture-only editable ZIP with the final mix')
    p.add_argument('--seal',type=Path,help='Directory of films and assembly reports produced from the render reels')
    p.add_argument('--revision',help='Full production revision for --seal')
    p.add_argument('--out',type=Path,help='Unused output directory for --seal')
    p.add_argument('--legacy-r4',type=Path,help='Check a separate original R4 release with the previous rules')
    a=p.parse_args()
    def absolute(x):return x.resolve() if x else None
    cache=absolute(a.cache)
    viewer=absolute(a.viewer)
    if a.use_proof:
        reuse_evidence(R,a.use_proof.resolve())
        if not a.seal and not viewer:return
    if a.legacy_r4:
        old=a.legacy_r4.resolve()
        verify(old,a.film,cache)
        if a.rebuild:replay(old)
    elif a.seal:
        need(cache and a.revision and a.out,'Supply --cache, --revision and --out with --seal')
        seal(R,a.seal.resolve(),cache,a.revision,a.out.resolve())
    elif a.prove:
        prove(R,viewer)
    else:
        if not viewer or a.film or cache:
            verify5(R,a.film,cache)
        if a.rebuild or viewer:
            proof=require_proof(R)
            with tempfile.TemporaryDirectory() as tmp:
                stage=Path(tmp).resolve()/'clean'
                cold(R,stage,proof['rgb_sha256'])
                if viewer:make_viewer(stage,viewer,proof['rgb_sha256'])

if __name__=='__main__':
    if '--native-links' in sys.argv and '--' in sys.argv:
        native_links(Path(sys.argv[-1]))
    else:main5()
