import json,copy
# Unit 3 v4 description. Clock = STAGING screen seconds after row 8954 (TX-B015-ARITH, everything after B015 +6.0038 s,
# landed cda80a7 04:17 EST) and row 9221 (TX-B035-BRIDGE: B035.1 5.6 s slot at 256.1738). Pictures unchanged (frames
# identical; only their time stamps move).
D=json.load(open('desc_v3.json')); D=copy.deepcopy(D); D['version']='v4'
O=6.0038
r=lambda x: round(x,2)
for p in D['panels']:
    for k in ('t0','t1','frame_t'): p[k]=r(p[k]+O)
    p['frame']=round(p['frame_t']*30)
    if p.get('clock','').startswith('ASR word time on staging mix'):
        p['clock']='ASR word time on the staging mix (CLOCK_TABLE.md) + 6.0038 s (row 8954 B015 insert, staging cda80a7)'
new={28:dict(t0=243.67,t1=249.07,frame_t=248.82),29:dict(t0=251.57,t1=254.97,frame_t=254.93),
     30:dict(t0=256.42,t1=260.73,frame_t=260.48),31:dict(t0=261.87,t1=262.71,frame_t=262.43)}
for p in D['panels']:
    n=p['panel']
    if n in new:
        p.update(new[n]); p['frame']=round(p['frame_t']*30); p.pop('audio_owed',None)
        p['clock']=('ASR word times (faster-whisper small.en, exact match) of the row-9221 Ravi takes placed at their audio[] start '
                    '(voice-035 243.357 s, voice-035-1 256.374 s); B036 s1 = ASR of the staged Ravi take B036_ravi.wav at 261.872 s')
    if n==28:
        p['note']='Ravi TTS take of the locked line (row 9221); clone swap after Hadi final'
        p['moves']='Hold on the houseboat/speedboat pair while the locked line plays; the JSON pulse cue on \u201cspeedboat\u201d follows the new take (say-speedboat-b035, 245.98 s).'
        p['badge']=None
    if n==29:
        p['note']='Ravi TTS take of the locked line (row 9221); frame at the stamped image (inside the spoken span)'
        p['badge']=None
    if n==30:
        p['note']='NEW BEAT B035.1: Ravi TTS take in staging (row 9221); picture holds B035 end frame; motion PROPOSED'
        p['moves']=('In the film now (staging, row 9221): the B035 end frame holds for the 5.6 s slot 256.17\u2013261.77 s while the line plays. '
                    'PROPOSED (not built, Hadi\u2019s taste call): a faint warm shimmer lifts straight up off the speedboat tag on \u2018its own direction\u2019, '
                    'axis labels glint on \u2018perpendicular to both\u2019, then a ~1 s still hold on \u2018Can you find it?\u2019.')
        p['badge']='NEW MOTION PROPOSED \u00b7 film holds B035 end frame'
        p['new_visual']='In the film (row 9221): the held B035 end frame (P28 frame); the code-drawn shimmer sketch is too faint to read (fresh check v4), so the picture = what the film shows now. Shimmer motion PROPOSED in words only.'
    if n==31:
        p['note']='hinge-out (last line of Unit 3); after the B035.1 insert'
        p['badge']=None
B=D['beats']
for b,v in B.items():
    for k in ('t0','t1'): v[k]=round(v[k]+O,3)
    v['win']=[round(x+O,3) for x in v['win']]
B['B035']['win'][1]=256.174; 
B['B035.1']=dict(t0=256.174,t1=261.774,win=[256.174,261.774],text=B['B035.1']['text'])
B['B036']=dict(t0=261.872,t1=262.71,win=[261.872,262.71],text=B['B036']['text'])
D['clock_note']='v4 clock = staging screen seconds after rows 8954 (+6.0038 s after B015) and 9221 (B035.1 +5.6 s at 256.1738).'
D['merge_credit']='Noema: no Unit 3 description on disk at 2026-12-13 04:40 EST (plans/context/units/unit-03 has no noema file); cross-check owed.'
json.dump(D,open('desc_v4.json','w'),indent=1,ensure_ascii=False)
print([(p['panel'],p['t0'],p['t1'],p['frame']) for p in D['panels'][:2]+D['panels'][27:]]); print({k:v['win'] for k,v in list(B.items())[-4:]})
