"""Check the intended render host. Add --inputs after staging the recording and mix."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import wave

from render_stamp09 import digest

ROOT=Path(__file__).resolve().parent
WORK=ROOT/'filmwork'
SPEC=WORK/'unit9-build/spec'

def check(ok,message):
    if not ok:
        raise ValueError(message)

def read(path):
    return json.loads(path.read_text())

def resources(destination):
    location=destination.resolve()
    while not location.exists():
        location=location.parent
    gib=1024**3
    print('Render filesystem free GiB',round(shutil.disk_usage(location).free/gib,2))
    mem=Path('/proc/meminfo')
    if mem.exists():
        for line in mem.read_text().splitlines():
            if line.startswith('MemAvailable:'):
                print('Host available memory GiB',round(int(line.split()[1])/1024**2,2))
    group=Path('/sys/fs/cgroup')
    if (group/'memory.max').is_file() and (group/'memory.current').is_file():
        cap=(group/'memory.max').read_text().strip()
        if cap.isdigit():
            used=int((group/'memory.current').read_text())
            print('Container memory headroom GiB',round((int(cap)-used)/gib,2))
    print('Python',sys.version.split()[0])
    check(__debug__ and sys.version_info>=(3,11),'Use Python 3.11+ with assertions enabled')
    for cmd in ([os.getenv('BLENDER','blender'),'--version'],['ffmpeg','-version'],['ffprobe','-version']):
        first=subprocess.check_output(cmd,text=True,timeout=30).splitlines()[0]
        print(first)
        if cmd[1]=='--version':
            check(first.split()[:2]==['Blender','4.3.2'],'Expected Blender 4.3.2')
    for module in ('numpy','scipy','PIL'):
        print(module,__import__(module).__version__)

def check_take(work,approved,session,private):
    """Bind the edit and staged dialogue to one combined take, before picture build."""
    spec=work/'unit9-build/spec'
    audio=work/'audio'
    native=read(private/'native-samples.json')
    original=read(session/'session.json')
    raw=list(session.glob('Original.*'))
    check(len(raw)==1 and digest(raw[0])==original['original']['master_sha256'],
          'Different combined recording')
    check(native['playback_rate']==original['playback_rate']==1,'Speed change')
    check(native['lock_sha256']==digest(approved)==digest(spec/'approved.json'),'Different wording')
    check(native['master_sha256']==digest(session/'Unit09.wav')==digest(private/'Master.wav'),
          'Different Unit 9 take')
    check(native['marks_sha256']==digest(session/'Unit09.json')==digest(private/'marks.json'),
          'Different word alignment')
    marks=read(private/'marks.json')
    check(marks['master_sha256']==native['master_sha256'],'Word marks belong to another take')
    check(marks['words']==original['original']['words'][:len(marks['words'])],
          'Source and split word times disagree')
    pickup=read(session/'Pickup07.json')
    check(pickup['sha256']==digest(session/'Pickup07.wav'),'Different pickup')
    check(len(original['original']['words'])==len(marks['words'])+len(pickup['words_10ms']),
          'Unexpected combined word count')
    check(native['dialogue_sha256']==digest(audio/'Dialogue.wav'),'Different dialogue edit')
    check(digest(spec/'timing.json')==digest(audio/'timing.json'),'Different sound and picture clocks')
    t=read(spec/'timing.json')
    check(t.get('performance')=='measured' and not t.get('study_only'),'Replace the guide before production')
    return t

def pinned_inputs(work):
    # This is the Git identity of the approved manifest. A study can substitute
    # test resources, so testing files against a mutable list alone is insufficient.
    source=work/'unit9-build/dependencies.json'
    check(source.resolve()==source.absolute(),'Use a local, unlinked manifest')
    raw=source.read_bytes()
    blob=hashlib.sha1(b'blob %d\0' % len(raw)+raw,usedforsecurity=False).hexdigest()
    check(blob=='9e85eab4478bd0e71fb6aaed1a12b519829ea712','Restore the approved Unit 9 asset manifest')
    pins=json.loads(raw)
    check(len(pins)==41,'Missing approved dependencies')
    return pins

def assets(work):
    pins=pinned_inputs(work)
    bad=[]
    for name,h in pins.items():
        p=work/name
        if p.resolve()!=p.absolute() or not p.is_file() or digest(p)!=h:
            bad.append(name)
    check(not bad,'Restore missing, linked or changed shared files: '+', '.join(bad))
    return pins

def production(approved,session,private):
    pins=assets(WORK)
    t=check_take(WORK,approved,session,private)
    sys.path.insert(0,str(WORK/'kit'))
    import clock09
    knots=clock09.points()
    audio=WORK/'audio'
    with wave.open(str(audio/'Unit-09.wav'),'rb') as w:
        check(w.getparams()[:4]==(2,3,48000,t['frames']*1600),'Wrong mix format or length')
    for args in (['remix.py'],['mix09.py','--verify']):
        subprocess.run([sys.executable,*args],cwd=audio,check=True)
    print('Verified shared inputs',len(pins),'clock anchors',len(knots),'frames',t['frames'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination',type=Path,default=ROOT)
    parser.add_argument('--assets',type=Path,nargs='?',const=WORK,help='Original filmwork directory before staging')
    parser.add_argument('--inputs',nargs=3,type=Path,metavar=('APPROVED','SESSION','PRIVATE'))
    args=parser.parse_args()
    resources(args.destination)
    if args.inputs:
        production(*args.inputs)
    elif args.assets:
        check(pinned_inputs(WORK)==pinned_inputs(args.assets),'Original manifest mismatch')
        print('Verified production files',len(assets(args.assets)),'Voice and pictures still require inspection.')
    else:
        print('Host checks only. Production inputs have not been checked.')
