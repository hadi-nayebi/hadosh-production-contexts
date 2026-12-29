#!/usr/bin/env python3
"""Export the private, incoming Unit 9 state. Does not read or write a later production.

python3 -B export_r5.py --films /path/to/assembled --out /new/directory
python3 -B export_r5.py --films /path/to/assembled --out /new/directory --verify

Use the untouched output directory from assemble_r5.py and the matching, fully
audited Unit 9 Blender folder. The preview repeats the master’s last 150 frames.
The camera.json file is the original design rail. The measured camera path and
the one predicted next pose are separate. All frame ranges are one-based and
inclusive. All sample ranges are zero-based and exclude their end.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
SPEC = ROOT/'filmwork/unit9-build/spec'
AUDIO = ROOT/'filmwork/audio'
SCENE = ROOT/'filmwork/unit9-final/Picture-09-GEN.blend'
UNIT = 'Direction-Unit-09-R5.mp4'
MASTER = 'Direction-Units-01-09-R5.mp4'
REVIEW = 'Direction-Units-01-09-R5-Review.mp4'
LEAD = 'Direction-Unit-09-R5-Lead.mp4'
N, BEFORE, PREVIEW = 2394, 22106, 150
SPF, RATE, FIRST = 1600, 48000, 22107462
END = FIRST+N*SPF
RAIL4 = '6669bfaf71182c62707532ac76029d7cfd085c23263aab5a73678a5b2d58b30a'
OPTICS4 = '1d1c2f22a636de39f1e11c726de567081448061021c6e2becd3cb4344b5a8aec'

def need(ok, why):
    if not ok:
        raise ValueError(why)

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def save(p,data):
    with p.open('x',encoding='utf-8') as f:
        json.dump(data,f,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)
        f.write('\n')

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def canonical(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def capture(dst):
    """Executed inside Blender without saving any changes to the original scene."""
    import bpy
    scene = bpy.context.scene
    cam = scene.camera
    need(scene.frame_end==N and scene.render.fps==30 and scene['read_type']=='measured','Wrong scene clock')
    need(len(bpy.data.libraries)==3 and all(not lib.is_missing for lib in bpy.data.libraries),'Missing linked inputs')
    samples = []
    for f in range(N-PREVIEW+1,N+2):
        scene.frame_set(f)
        y = scene.objects['Yacht | traveller']
        samples.append(dict(frame=f,joined_frame=BEFORE+f,
            predicted=f>N,optical_world=[list(r) for r in cam.matrix_world],lens=cam.data.lens,
            shift=[cam.data.shift_x,cam.data.shift_y],
            yacht_world=[list(r) for r in y.matrix_world],
            yacht_visible=any(not c.hide_render and c.color[3]>.01 for c in y.children)))
    scene.frame_set(N)
    tips={o.name[6:]:list(o.matrix_world.translation) for o in scene.objects if o.name.startswith('Tip | ')}
    save(dst,dict(schema='direction.camera-samples.v1',fps=30,staging_clock=json.loads(scene['staging_clock']),
        endpoint_positions=tips,observed=samples[:-1],next_sample=samples[-1]))

def clock():
    exit9 = read(ROOT/'exit.json')
    t = read(SPEC/'timing.json')
    meta = read(AUDIO/'mix09.json')
    music = meta['music']
    need((exit9['frames'],exit9['fps'],exit9['audio_rate'],exit9['score_sample_next'])==(N,30,RATE,END)
         and exit9['state'].startswith('R5') and (exit9['from_beat'],exit9['to_beat'])==('B086.6','B087'),
         'Regenerate the R5 exit with continuity.py')
    need((t['frames'],t['samples'],t['fps'],t['sample_rate'],t['performance'])==(N,N*SPF,30,RATE,'measured')
         and t['cues'][-1]['id']==exit9['from_beat'],'Stale performance')
    need(sha(SPEC/'timing.json')==sha(AUDIO/'timing.json')==meta['timing_sha256'] and
         meta['mix_sha256']==sha(AUDIO/'Unit-09.wav') and meta['dialogue_sha256']==sha(AUDIO/'Dialogue.wav')
         and music['excerpt_sha256']==sha(AUDIO/'music09.flac'),'Mismatched sound')
    need((music['first_sample'],music['last_sample_exclusive'],music['playback_rate'])==(FIRST,END,1)
         and meta['samples']==N*SPF and meta['frames']==N,'Score clock')
    need(canonical(read(SPEC/'camera.json')['rail'][-4:])==RAIL4,'Final design controls changed')
    e=read(SPEC/'entrance.json')['shared_scene']
    need(exit9['active'].keys()==e['active'].keys() and len(e['active'])==13,'Inherited rays')
    for k,v in exit9['active'].items():
        need(math.dist(v['tip'],e['active'][k]['tip'])<.00005,'Moved endpoint '+k)
    need(exit9['labels']==['boat'] and len([o for o in exit9['visible'] if o['name'].startswith('Yacht | ')])==4,
         'Wrong label or missing yacht')
    poses=exit9['camera']['last_three']+[exit9['camera']['next_sample']]
    need([p['frame'] for p in poses]==list(range(N-2,N+2)),'Optical sample indexes')
    measured=[b-a for a,b in zip(poses[-2]['position'],poses[-1]['position'])]
    need(math.dist(measured,exit9['camera']['next_velocity'])<.00001 and math.dist(measured,[0,0,0])>.001,
         'Stopped or discontinuous approach')
    normalized=json.loads(json.dumps(exit9['camera']))
    for pose in normalized['last_three']+[normalized['next_sample']]:
        pose.pop('frame')
    need(canonical(normalized)==OPTICS4,'Last optics differ from the inherited approach')
    return exit9,meta

def trace(stage,exit9):
    path=stage/'camera-samples.json'
    subprocess.run(['blender','-t','2','-b','--factory-startup','--disable-autoexec',str(SCENE),
                    '--python-exit-code','1','-P',str(Path(__file__).resolve()),'--','--capture',str(path)],
                   check=True,stdout=sys.stderr)
    data=read(path)
    need(len(data['observed'])==PREVIEW and data['observed'][-1]['yacht_visible'],'Incomplete lead')
    camera=exit9['camera']
    for observed,boundary in zip(data['observed'][-3:]+[data['next_sample']],camera['last_three']+[camera['next_sample']],strict=True):
        need(observed['frame']==boundary['frame'] and observed['lens']==boundary['lens'] and
             max(math.dist(x,y) for x,y in zip(observed['optical_world'],boundary['optical_world']))<.000025,
             'Blender camera and exit disagree')
    for k,v in exit9['active'].items():
        need(math.dist(data['endpoint_positions'][k],v['tip'])<.000025,'Exit is stale for '+k)
    return data

def sound_tail(stage,meta):
    """Preserve the last five seconds of source audio before standalone fades."""
    start=(N-PREVIEW)*SPF
    count=PREVIEW*SPF
    music=meta['music']
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(AUDIO/'music09.flac'),
                                 '-map','0:a:0','-f','s16le','-'])
    need(len(raw)==4*N*SPF and hashlib.sha256(raw).hexdigest()==music['pcm_s16le_sha256'],'Score PCM')
    with wave.open(str(stage/'Score-source.wav'),'wb') as w:
        w.setparams((2,2,RATE,0,'NONE','not compressed'))
        w.writeframes(raw[start*4:])
    with wave.open(str(AUDIO/'Dialogue.wav'),'rb') as f:
        need(f.getparams()[:4]==(2,3,RATE,N*SPF),'Dialogue clock')
        f.setpos(start)
        voice=f.readframes(count)
    fade=round(music['fade_seconds'][-1]*RATE)
    need(len(voice)==count*6 and not any(voice[-fade*6:]),'Speech under the standalone fade')
    with wave.open(str(stage/'Dialogue-tail.wav'),'wb') as w:
        w.setparams((2,3,RATE,0,'NONE','not compressed'))
        w.writeframes(voice)
    return dict(schema='direction.prior-score.v1',sample_rate=RATE,channels=2,playback_rate=1,
        source_sha256=music['source_sha256'],prior_timing_sha256=meta['timing_sha256'],
        prior_exit_sha256=sha(stage/'exit.json'),prior_camera_sha256=sha(stage/'camera.json'),
        prior_mix_sha256=meta['mix_sha256'],prior_mix_record_sha256=sha(stage/'mix09.json'),
        gain_reference='Use mix09.json gain_db at local sample indexes before the outgoing amplitude fade.',
        local_samples_half_open=[start,N*SPF],source_samples_half_open=[FIRST+start,END],
        next_score_sample_48khz=END,outgoing_fade_samples=fade,
        outgoing_fade_local_range_half_open=[N*SPF-fade,N*SPF],
        speech_in_outgoing_fade=False,source_tail='Score-source.wav',dialogue_tail='Dialogue-tail.wav',
        purpose='Reference for a continuous score bridge. Never append the five-second lead to the cumulative film.')

def movies(folder,stage):
    from assemble09 import movie
    from assemble_r4 import decode_hash
    a=read(folder/'assembly.json')
    verified=read(folder/'standalone-sound.json')
    meta=read(AUDIO/'mix09.json')
    for key in ('frames','samples','dialogue_sha256','mix_sha256','timing_sha256'):
        need(verified[key]==meta[key],'Different film audio source at '+key)
    total=BEFORE+N
    need((a['frames'],a['joined_frames'],a['next_joined_frame_1based'],a['next_score_sample_48khz'])==
         (N,total,total+1,END),'Assembly has the wrong clock')
    need(a['master']['verified_decoded_tail']==N and a['master']['protected_picture_packets']==BEFORE,
         'Missing master verification')
    need(a['lead']['local_frames_1based']==[N-PREVIEW+1,N] and not a['lead']['insert_in_master'],'Lead bounds')
    for name,length in [(UNIT,N),(MASTER,total),(REVIEW,total),(LEAD,PREVIEW)]:
        p=folder/name
        need(a['films'][name]==dict(sha256=sha(p),bytes=p.stat().st_size,frames=length),'Unmatched film '+name)
        movie(p,length)
    shutil.copyfile(folder/LEAD,stage/LEAD)
    need(sha(stage/LEAD)==a['films'][LEAD]['sha256'],'Lead copy')
    matches=[decode_hash(folder/p,k-PREVIEW,PREVIEW) for p,k in [(UNIT,N),(MASTER,total),(LEAD,PREVIEW)]]
    need(len(set(matches))==1,'Lead and finishing source differ')
    # An independent comparison to the uncompressed Unit 9 mix checks the
    # preview AAC alignment even when the preview video is pixel-identical.
    import numpy as np
    def decode(p,start):
        data=subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-ss',str(start/30),
            '-i',str(p),'-map','0:a:0','-vn','-f','f32le','-'])
        raw=np.frombuffer(data,dtype='<f4').reshape(-1,2)
        need(PREVIEW*SPF<=len(raw)<PREVIEW*SPF+1024,'Lead sound sample count')
        return raw[:PREVIEW*SPF].astype(float)
    x=decode(AUDIO/'Unit-09.wav',N-PREVIEW)
    y=decode(stage/LEAD,0)
    corr=float(np.sum(x*y)/np.sqrt(np.sum(x*x)*np.sum(y*y)))
    need(corr>.99,'Check preview sound or sample placement')
    return a['films'],matches[0].split('=')[-1],corr

def export(folder,stage):
    exit9,meta=clock()
    for src in (ROOT/'exit.json',SPEC/'camera.json',SPEC/'timing.json',SPEC/'staging.json',AUDIO/'mix09.json'):
        shutil.copyfile(src,stage/src.name)
    data=trace(stage,exit9)
    score=sound_tail(stage,meta)
    films,pixels,corr=movies(folder,stage)
    unit_hash=films[UNIT]['sha256']
    score.update(prior_sha256=unit_hash,next_joined_frame_1based=BEFORE+N+1,
                 lead_audio_correlation_to_pcm=round(corr,7))
    save(stage/'score.json',score)
    opts=['--prior-timing','timing.json','--prior-exit','exit.json']
    manifest=dict(schema='direction.unit09.private.r5',fps=30,frames=N,joined_frames=BEFORE+N,
        films=films,scene_sha256=sha(SCENE),assembly_sha256=sha(folder/'assembly.json'),
        unit_9_start_joined_frame_1based=BEFORE+1,unit_10_start_joined_frame_1based=BEFORE+N+1,
        next_score_sample=END,exit_sha256=sha(stage/'exit.json'),timing_sha256=sha(stage/'timing.json'),
        camera_sha256=sha(stage/'camera.json'),mix_sha256=meta['mix_sha256'],
        prior_exit='exit.json',prior_camera='camera.json',prior_timing='timing.json',
        observed_optics='camera-samples.json',score='score.json',active_endpoints=len(exit9['active']),
        rail_note='camera.json contains design seconds. Use measured camera-samples.json for the moving approach.',
        last_three_and_next_match_r4_except_frame_index=True,
        lead_in_preview_only_frames=PREVIEW,lead_in_decoded_yuv420p_sha256=pixels,
        lead_in_joined_frames_inclusive=[BEFORE+N-PREVIEW+1,BEFORE+N],
        unit10_intake=dict(relative_to='export directory for sidecars, assembled film folder for the standalone',
            standalone=UNIT,review_args=['--prior-sha256',unit_hash,'--prior-camera','camera.json',*opts],
            score_args=opts,lead_in_local_frames_inclusive=[N-PREVIEW+1,N],
            next_score_sample_48khz=END,unit10_first_joined_frame=BEFORE+N+1,
            predicted_frame=data['next_sample']['frame'],predicted_frame_is_footage=False,
            join_status='Incoming state only. Test the actual moving and scored join with the next production.'))
    save(stage/'manifest.json',manifest)
    (stage/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(stage.iterdir())))
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--films',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    out=args.out.absolute()
    folder=args.films.resolve()
    need(not out.is_symlink() and (out.is_dir() if args.verify else not out.exists()),'Use an existing export for --verify or a fresh directory to write')
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage=Path(tmp)/'private'
        stage.mkdir()
        manifest=export(folder,stage)
        if args.verify:
            for file in stage.iterdir():
                need(sha(file)==sha(out/file.name),'Different export file '+file.name)
        else:
            need(not out.exists(),'Output appeared during export')
            stage.rename(out)
    print(json.dumps(manifest,indent=2))

if __name__=='__main__':
    if '--' in sys.argv and sys.argv[sys.argv.index('--')+1:][:1]==['--capture']:
        capture(Path(sys.argv[-1]))
    else:
        main()
