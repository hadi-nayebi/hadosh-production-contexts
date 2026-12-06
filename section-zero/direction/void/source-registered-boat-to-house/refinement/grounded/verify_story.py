"""Verify picture identity, bounded audio replacement, and export continuity."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp

import cv2 as cv
import numpy as np

from render_revision import ALL, BASE_FRAMES, BASE_SOUND_FRAMES, FPS, make_plan

WORKSHOP_FRAMES=9137

def probe(path,*args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(path)]))

def packets(path,selector):
    return probe(path,'-select_streams',selector,'-show_packets','-show_data_hash','sha256',
                 '-show_entries','packet=pts,dts,duration,data_hash')['packets']

def normalized(value):
    return re.sub(r"[^a-z0-9]","",value.lower())

def read(path):
    return json.loads(path.read_text())

def inspect_narration(path,plan):
    text=path.read_text().strip()
    prose=text.split('\n\n')
    assert prose[-len(plan):]==[r["line"] for r in plan.values()]
    assert text.lower().count("text calculator")==1
    assert not re.search(r'\b(queen|king|prediction)\b|[\[\](){}]',text.lower())
    assert not re.search(r'\b(fade in|cue the|pan to|on the glass|under each word goes|turn the card back over)\b',text.lower())
    assert 'crossed the lake' in plan['82']['line'].lower()
    assert 'before dawn' in plan['83']['line'].lower()
    assert 'lantern' in plan['84']['line'].lower()
    assert 'first chapter' in plan['85']['line'].lower()
    assert 'find the way home' in plan['86']['line'].lower()
    return len(prose)

def inspect_spoken(path):
    transcripts={k:' '.join(w['word'] for w in item) for k,item in read(path).items()}
    required={
       '57':('houseboat','live'), '64':('cutter','point'), '65':('starting','patrol','difference'),
       '68':('nature','speed'), '167':('patterns','training','text'),
       '74':('barco','description'), '75':('vessel','water'), '76':('boat','direction'),
       '77':('tokens','twoparts','ending'), '78':('vessel','boatness'), '79':('direction','close'),
       '80':('store','container'), '81':('textcalculator',), '82':('crossed','lake'),
       '83':('beforedawn','keeper'), '84':('lantern','shore'), '85':('chapter','river'),
       '86':('wayhome',), '87':('houseboat','home'), '88':('fast','room'),
       '89':('neighborhood',), '90':('12288','dimensions','coordinates'),
       '91':('sameword','direction'), '92':('bank','money'), '93':('bank','river')}
    return {k:[w for w in words if w not in normalized(transcripts.get(k,""))] for k,words in required.items()}

def review(prior,render,narration,speech):
    plan=read(render.with_suffix(".timing.json"))
    assert list(map(int,plan))==ALL and plan==make_plan()
    paragraphs=inspect_narration(narration,plan)
    frames=BASE_FRAMES+sum(round(q["seconds"]*FPS) for q in plan.values())
    streams=probe(render,'-show_streams')['streams']
    assert [p['codec_type'] for p in streams]==['video','audio']
    assert int(streams[0]['nb_frames'])==round(float(streams[0]['duration'])*FPS)==frames
    assert abs(float(streams[0]['duration'])-float(streams[1]['duration']))<.003
    vp=packets(prior,'v:0')
    vr=packets(render,'v:0')
    assert [r['data_hash'] for r in vp[:BASE_FRAMES]]==[r['data_hash'] for r in vr[:BASE_FRAMES]]
    assert sorted(int(r['pts']) for r in vr)==list(range(0,frames*512,512))
    ap=packets(prior,'a:0')
    ar=packets(render,'a:0')
    tracks=read(render.with_suffix(".prefix-audio.json"))
    changed={i for r in tracks for i in range(r['first_packet'],r['last_packet_exclusive'])}
    expected_prefix=(BASE_SOUND_FRAMES*1600+1023)//1024+1
    retained=[i for i in range(expected_prefix) if i not in changed]
    assert all(ap[i]['data_hash']==ar[i]['data_hash'] for i in retained)
    assert all(ap[i]['data_hash']!=ar[i]['data_hash'] for i in changed)
    assert len(tracks)==3 and sum(len(p['beats']) for p in tracks)==5
    v=cv.VideoCapture(str(render))
    joins={}
    for k,r in plan.items():
        at=BASE_FRAMES+round(r['offset']*FPS)
        v.set(cv.CAP_PROP_POS_FRAMES,at-1)
        a,left=v.read()
        b,right=v.read()
        assert a and b,k
        joins[k]={'computer':at/FPS,'full_film':(at+WORKSHOP_FRAMES)/FPS,
                  'mean_pixel_change':round(float(np.mean(cv.absdiff(left,right))),5)}
    assert max(q['mean_pixel_change'] for q in joins.values())<3.5, joins
    result={'frames':frames,'seconds':frames/FPS,'full_film_end':(frames+WORKSHOP_FRAMES)/FPS,
            'sha256':hashlib.sha256(render.read_bytes()).hexdigest(),
            'existing_picture_packets':BASE_FRAMES,'existing_sound_packets':len(retained),
            'changed_earlier_audio_packets':len(changed),'narration_paragraphs':paragraphs,
            'new_sequences':len(plan),'audio_corrections':tracks,'joins':joins}
    if speech:
        result['unconfirmed_spoken_checks']={k:v for k,v in inspect_spoken(speech).items() if v}
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('prefix',type=Path)
    parser.add_argument('render',type=Path)
    parser.add_argument('narration',type=Path)
    parser.add_argument('--speech',type=Path)
    a=parser.parse_args()
    print(json.dumps(review(a.prefix,a.render,a.narration,a.speech),indent=2))
