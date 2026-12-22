"""Check an extracted Direction source snapshot. No network access or writes to the source."""
import argparse, csv, hashlib, json, pathlib, subprocess as sp
from production import load, check_rows
P = pathlib.Path(__file__).resolve().parent
def check(ok, msg):
    if not ok:
        raise SystemExit(msg)
def sha(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()
def verify(film=None):
    entries = {}
    for line in (P/'SHA256SUMS').read_text().splitlines():
        h,key=line.split('  ',1)
        path=(P/key).resolve()
        check(path.is_relative_to(P) and path.is_file(), 'Missing or invalid file '+key)
        check(key not in entries and sha(path)==h, 'Changed or duplicate file '+key)
        entries[key]=h
    spec=load()
    for key in ['production.py','test_join.py','test_extension.py','deliver.py','verify.py',
                'Guide/'+pathlib.Path(spec['timeline']).stem+'.srt','Guide/locate.py']:
        check(key in entries,'Missing delivery file '+key)
    for u in spec['units']:
        if u['script']:
            check(u['script'] in entries,'Missing worker '+u['script'])
    check({f.relative_to(P).as_posix() for f in (P/'Audio').glob('*.flac')}==set(spec['mix']),
          'Audio inventory differs from the declared track')
    for key in ['production.json',spec['timeline'],'Guide/Cues.csv','Guide/Words.csv','Guide/Transcript.md','render.py','assemble_picture.py']:
        check(key in entries,'Untracked file '+key)
    rows=list(csv.DictReader((P/'Guide/Cues.csv').open(encoding='utf-8-sig')))
    check_rows(spec,rows)
    for u in spec['units']:
        lock=(P/u['scene']).parent/'approved.json'
        if lock.exists() or u['number']==6 and 'unit-06/approved.json' in entries:
            expected=list(json.loads(lock.read_text()).items())
            actual=[(r['Cue'],r['Words']) for r in rows if int(r['Unit'])==u['number']]
            check(actual==expected,'Narration differs from approved text in '+u['scene'])
    from render import FRAMES, UNITS, LENGTHS, AUDIO, scene
    check(UNITS==spec["units"] and FRAMES==spec["frames"] and list(AUDIO)==spec["mix_frames"]
          and list(LENGTHS)==[u["frames"] for u in UNITS]
          and all(scene(u["number"])==P/u["scene"] for u in UNITS), "Renderer and production manifest disagree")
    cursor=1
    for i,u in enumerate(spec['units'],1):
        check(u['number']==i and u['scene'] in entries, f'Invalid scene for unit {i}')
        cues=[r for r in rows if int(r['Unit'])==i]
        check(len(cues)>0 and len(cues)==u['cues'],f'Cue count for unit {i}')
        first=cursor
        for r in cues:
            check(r['Picture']==u['scene'] and int(r['Master first'])==cursor and int(r['Local first'])==cursor-first+1, f'Gap at {r["Marker"]}')
            cursor=int(r['Master last'])+1
            check(int(r['Local last'])==cursor-first, f'Frame mismatch {r["Marker"]}')
        check(cursor-first==u['frames'],f'Scene duration mismatch in unit {i}')
    check(cursor-1==spec['frames'] and len(rows)==spec['cues'],'Film length or cue count mismatch')
    mix=hashlib.sha256()
    samples=0
    for file,length in zip(spec['mix'],spec['mix_frames'],strict=True):
        check(file in entries,'Untracked sound '+file)
        pcm=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(P/file),'-f','s24le','-'])
        check(len(pcm)==length*1600*6, 'Incorrect FLAC duration '+file)
        mix.update(pcm)
        samples+=len(pcm)//6
    check(mix.hexdigest()==spec['pcm_sha256'] and samples==spec['frames']*1600,'Wrong stereo mix')
    if film:
        check(sha(film)==spec['film_sha256'], 'This film does not match the source snapshot.')
        probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(film)]))
        video=next(s for s in probe['streams'] if s['codec_type']=='video')
        check(int(video['nb_frames'])==spec['frames'] and video['avg_frame_rate']=='30/1','Film clock mismatch')
        sound=next(s for s in probe['streams'] if s['codec_type']=='audio')
        check(int(sound['sample_rate'])==48000 and sound['channels']==2 and
              int(sound['duration_ts'])==samples and sound['time_base']=='1/48000','Film audio clock differs')
        track=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(film),'-vn','-af',f'atrim=end_sample={samples}','-f','s24le','-'])
        check(hashlib.sha256(track).hexdigest()==mix.hexdigest(),'Film audio differs from source mix')
    sp.run(['blender','--factory-startup','-b','-Y',str(P/spec['timeline']),'--python-exit-code','1','-P',str(P/'assemble_picture.py'),'--','check'],check=True,cwd=P)
    print(f"Verified {len(entries)} files, {len(spec['units'])} scenes, {len(rows)} cues, {cursor-1} frames and {samples} stereo samples.")
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--film',type=pathlib.Path,help='Optional original MP4 for exact edition and soundtrack comparison')
    verify(p.parse_args().film)
