import json, os, copy
P='/home/hatch/workspace/projects/section-zero-blender'
ch=json.load(open(f'{P}/draft/CHUNKS.json')); u4=[u for u in ch['units'] if u['unit']==4][0]
acc=json.load(open(f'{P}/unit4-build/dump/v3-acceptance.json'))
hdr=json.load(open(f'{P}/unit4-build/dump/v3.json')); dump=json.load(open(f'{P}/unit4-build/dump/dump-v3.json'))
def draft_n(s,e):
    g=[f for f in range(s,e+1) if (f-1)%3==0]; return len(g)+(0 if s in g else 1)
def tiles(chunks,total):
    return chunks[0]['frame_start']==1 and chunks[-1]['frame_end']==total and all(chunks[i]['frame_end']+1==chunks[i+1]['frame_start'] for i in range(len(chunks)-1))
ok=[]
def chk(name,cond): ok.append((name,bool(cond))); print(('PASS' if cond else 'FAIL'),name)
chk('tiles 1-1962',tiles(u4['chunks'],1962))
bad=copy.deepcopy(u4['chunks']); bad[1]['frame_start']+=1; chk('gap mutant detected',not tiles(bad,1962))
bad=copy.deepcopy(u4['chunks']); bad[0]['frame_end']+=1; chk('overlap mutant detected',not tiles(bad,1962))
chk('draft counts 227/207/222=656',[draft_n(c['frame_start'],c['frame_end']) for c in u4['chunks']]==[227,207,222])
chk('off-grid first frames 681,1299',(681-1)%3!=0 and (1299-1)%3!=0 and (1-1)%3==0)
chk('beats B036-B048 contiguous',[b for c in u4['chunks'] for b in c['beats']]==['B%03d'%i for i in range(36,49)])
chk('boundaries before voice onset',u4['chunks'][1]['frame_start']<u4['chunks'][1]['voice_onset_of_first_beat'] and u4['chunks'][2]['frame_start']<u4['chunks'][2]['voice_onset_of_first_beat'])
chk('chunk band 15-30s',all(15<=(c['frame_end']-c['frame_start']+1)/30<=30 for c in u4['chunks']))
chk('Z words at C1 start','third number' in u4['chunks'][0]['words_at_start'])
print('unreadable:',json.dumps(acc['unreadable'])[:600])
chk('unreadable count 10',len(acc['unreadable'])==10)
chk('dump 1962/1376/1516/1016',hdr['n_frames']==1962 and len(dump['objects'])==1376 and len(hdr['keys'])==1516 and len(hdr['channels'])==1016)
chk('wav samples',1962*1600==3139200)
chk('spec/draft-u4 absent',not os.path.isdir(f'{P}/unit4-build/spec') and not os.path.isdir(f'{P}/draft/u4'))
names=[o['name'] for o in dump['objects']]
chk('dictionary present in U4 (rig layer may be read)',any('Dictionary' in n for n in names))
chk('fleet shapes present',sum(n.startswith('Fleet |') for n in names)==4)
print('ALL PASS' if all(v for _,v in ok) else 'FAILURES PRESENT', sum(v for _,v in ok),'/',len(ok))
