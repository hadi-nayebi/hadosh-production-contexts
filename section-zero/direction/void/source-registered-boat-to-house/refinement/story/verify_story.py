"""Check the reviewed text, packet continuity, scene joins and encoded speech."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp

import cv2 as cv
import numpy as np

from render_revision import ALL, BASE_FRAMES, BASE_SOUND_FRAMES, FPS, make_plan

ROOT=Path(__file__).parent
WORKSHOP_FRAMES=9137

def read_json(path):
    return json.loads(path.read_text())

def probe(path,*args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(path)]))

def packets(path,selector):
    result=probe(path,'-select_streams',selector,'-show_packets','-show_data_hash','sha256',
                 '-show_entries','packet=pts,dts,duration,data_hash')
    return result['packets']

def compare_prefix(before,after,selector,count):
    orig=packets(before,selector)
    new=packets(after,selector)
    assert len(orig)>=count and len(new)>=count
    assert [p['data_hash'] for p in orig[:count]]==[p['data_hash'] for p in new[:count]]
    return new

def check_transcript(path,plan):
    paragraphs=path.read_text().strip().split('\n\n')
    assert paragraphs==[x['line'] for x in plan.values()]
    assert set(map(int,plan))==set(ALL)
    words=' '.join(paragraphs).lower()
    assert words.count('text calculator')==1 and 'call this picture a text calculator' in words
    assert not re.search(r'\b(queen|king|prediction)\b|[\[\](){}]',words)
    assert words.index('headword covered')<words.index('a vessel made to travel on water')<words.index('following their arrows')
    assert words.index('a vessel for storing water')<words.index('text calculator')
    assert words.index('carried us across the lake')<words.index('whole trip')<words.index('our chapter')<words.index('journeys by boat')
    assert words.index('twelve thousand')<words.index('learns directions from patterns it finds in text')<words.index('word bank')
    return len(paragraphs)

def pair(frame_reader,boundary):
    frame_reader.set(cv.CAP_PROP_POS_FRAMES,boundary-1)
    ok1,a=frame_reader.read()
    ok2,b=frame_reader.read()
    assert ok1 and ok2, boundary
    return float(np.mean(cv.absdiff(a,b)))

def normalize(s):
    return re.sub(r'[^a-z0-9]','',s.lower())

def check_encoded(path,plan):
    data=read_json(path)
    seen={k:' '.join(q['word'] for q in rows) for k,rows in data.items()}
    assert set(seen)==set(plan)
    checks={'74':('barco',), '75':('dictionary', 'headword'), '76':('vessel','travel','water'),
            '77':('boat','arrows'), '84':('beside',), '85':('storing','container'),
            '86':('text','calculator'), '87':('across','lake'), '89':('chapter',),
            '90':('coast','river'), '91':('journeys','boat'), '93':('12288','dimensions'),
            '94':('different','surroundings'), '95':('bank',), '96':('river','point')}
    results={}
    for k,must_include in checks.items():
        actual=normalize(seen[k])
        missing=[word for word in must_include if word not in actual]
        results[k]={'speech':seen[k], 'unconfirmed':missing}
    return results

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prefix',type=Path)
    parser.add_argument('render',type=Path)
    parser.add_argument('narration',type=Path)
    parser.add_argument('--speech',type=Path)
    args=parser.parse_args()
    plan=read_json(args.render.with_suffix('.timing.json'))
    assert plan==make_plan()
    spoken_beats=check_transcript(args.narration,plan)
    frames=BASE_FRAMES+sum(round(q['seconds']*FPS) for q in plan.values())
    streams=probe(args.render,'-show_streams')['streams']
    assert [s['codec_type'] for s in streams]==['video','audio']
    assert round(float(streams[0]['duration'])*FPS)==int(streams[0]['nb_frames'])==frames
    assert abs(float(streams[0]['duration'])-float(streams[1]['duration']))<.003
    video=compare_prefix(args.prefix,args.render,'v:0',BASE_FRAMES)
    expected=list(range(0,frames*512,512))
    assert sorted(int(p['pts']) for p in video)==expected
    audio_count=(BASE_SOUND_FRAMES*1600+1023)//1024+1
    compare_prefix(args.prefix,args.render,'a:0',audio_count)
    boundary_map={k:BASE_FRAMES+round(q['offset']*FPS) for k,q in plan.items()}
    frame_reader=cv.VideoCapture(str(args.render))
    measured={k:round(pair(frame_reader,n),5) for k,n in boundary_map.items()}
    assert max(measured.values())<3.5,measured
    boundary_clock={k:{'computer':n/FPS,'full_film':(n+WORKSHOP_FRAMES)/FPS}
                    for k,n in boundary_map.items()}
    report={'seconds':frames/FPS, 'frames':frames, 'sha256':hashlib.sha256(args.render.read_bytes()).hexdigest(),
            'unchanged_prefix':{'video_packets':BASE_FRAMES,'audio_packets':audio_count,
                                'sound_handoff':BASE_SOUND_FRAMES/FPS},
            'new_spoken_beats':spoken_beats,'timing':boundary_clock,'join_mean_pixel_difference':measured}
    if args.speech:
        report['speech']=check_encoded(args.speech,plan)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
