"""Map the build-changing v7 moments onto the GEN basis with the retime.json edits (voice-exact).
Run from PROJ: python3 work/u5-gen-inputs/moments.py > work/u5-gen-inputs/moments.log"""
import json
P='/home/hatch/workspace/projects/section-zero-blender/'
E=json.load(open(P+'work/u5-gen-inputs/retime.json'))['edits']
W=json.load(open(P+'origin-grid/grammar/ab/words-u5-v7.json'))
new=lambda f: f+sum(d for a,d in E if a<f)
def word(i): return W[i]['w'],W[i]['f0'],new(W[i]['f0'])
M=[('speed (B050 axis named)',27),('axis. (B050)',30),('lifted',34),('below',43),('Size, (photo 02)',55),('boats? (rhetorical)',71),
   ('tips (keep the tips)',100),('farther',118),('distant',142),('bend',145),('local origin.',149),('fourth',152),('magnify',158),
   ('straight (stay with)',169),('average.',210),('Boatness.',231),('arrow (look back)',270),('local origin. (end)',273)]
print('moment | v7_word | v7_f0 | gen_f0')
rows=[]
for name,i in M:
    w,a,b=word(i); rows.append(dict(moment=name,word=w,v7=a,gen=b)); print(f'{name} | {w} | {a} | {b}')
print('grid windows (v8 INSERT-LATER, v7 basis -> GEN)')
for g,wins in [('local @ Hub|local',[(186,879),(1744,2224),(2972,3236)]),('distant @ Hub|distant',[(880,1743),(2225,2971)])]:
    for s,e in wins: print(f'{g} | {s}–{e} | {new(s)}–{new(e)}'); rows.append(dict(moment='grid '+g,v7=[s,e],gen=[new(s),new(e)]))
for n,s,e in [('straight dash sets',1644,1871),('landed dashed axes',3075,3236),('B040 photo 02 on screen',538,706),('camera still A',1354,1612),('camera still B',1724,1978),('camera still C',2085,2972),('look-back O travel',3051,3231)]:
    print(f'{n} | {s}–{e} | {new(s)}–{new(e)} | v7 {(e-s+1)/30:.1f} s'); rows.append(dict(moment=n,v7=[s,e],gen=[new(s),new(e)]))
json.dump(rows,open(P+'work/u5-gen-inputs/moments.json','w'),indent=1)

# music knock-on (numbers from unit5-ravi-v2/work/audio/U5-V7-AUDIO.md: U5 out 170.372 s, U6 run end 248.572 s)
ext=(new(3236)-3236)/30
print(f'music end extends +{ext:.1f} s; Unit 6 run end ≈{248.572+ext:.1f} s (plan target 250 s, recording 262.032 s)')
print('bend picture 1785 (FRAME-AUDIT-U5) vs word', W[145]['f0'], 'late', 1785-W[145]['f0'], 'f; GEN bend word', new(W[145]['f0']), 'origin word', new(W[149]['f0']))
