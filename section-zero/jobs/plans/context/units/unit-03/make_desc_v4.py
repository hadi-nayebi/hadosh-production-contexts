import json,copy
D=json.load(open('desc_v3.json')); D=copy.deepcopy(D); D['version']='v4'
S=5.6  # B035.1 slot inserted at 250.17 (row 9221)
new={28:dict(t0=237.67,t1=243.07,frame_t=242.82),29:dict(t0=245.57,t1=248.97,frame_t=248.93),
     30:dict(t0=250.42,t1=254.73,frame_t=254.48),31:dict(t0=255.87,t1=256.71,frame_t=256.43)}
for p in D['panels']:
    n=p['panel']
    if n in new:
        p.update(new[n]); p['frame']=round(p['frame_t']*30)
        p.pop('audio_owed',None)
        p['clock']='ASR word times of the row-9221 Ravi takes placed at their audio[] start (voice-035 237.353, voice-035-1 250.37); B036 s1 = ASR of the staged Ravi take B036_ravi.wav (row 9551 TX-U04-LOCK) at 255.868 (frame 256.43 s, within the ±0.1 s ASR tolerance of t1-0.25)'
    if n==28:
        p['note']='Ravi TTS take of the locked line (row 9221); clone swap after Hadi final'
        p['moves']='Hold on the houseboat/speedboat pair while the locked line plays; the JSON pulse cue on \u201cspeedboat\u201d follows the new take (say-speedboat-b035, 239.97 s).'
        p['badge']=None
    if n==29:
        p['note']='Ravi TTS take of the locked line (row 9221); frame kept at 248.93 s (stamped image, inside the spoken span; 248.72 s is mid snap-back)'
        p['badge']=None
    if n==30:
        p['note']='NEW BEAT B035.1: Ravi TTS take in staging (row 9221); picture holds B035 end frame; motion PROPOSED'
        p['moves']=('In the film now (staging, row 9221): the B035 end frame holds for the 5.6 s slot 250.17\u2013255.77 s while the line plays. '
                    'PROPOSED (not built, Hadi\u2019s taste call): a faint warm shimmer lifts straight up off the speedboat tag on \u2018its own direction\u2019, '
                    'axis labels glint on \u2018perpendicular to both\u2019, then a ~1 s still hold on \u2018Can you find it?\u2019.')
        p['badge']='NEW MOTION PROPOSED \u00b7 film holds B035 end frame'
    if n==31:
        p['note']='hinge-out (last line of Unit 3); +5.6 s after the B035.1 insert'
        p['badge']=None
B=D['beats']
B['B035.1']=dict(t0=250.17,t1=255.77,win=[250.17,255.77],text=B['B035.1']['text'])
B['B036']=dict(t0=255.868,t1=256.71,win=[255.868,256.71],text=B['B036']['text'])
json.dump(D,open('desc_v4.json','w'),indent=1,ensure_ascii=False)
print([ (p['panel'],p['t0'],p['t1'],p['frame']) for p in D['panels'][27:]])
