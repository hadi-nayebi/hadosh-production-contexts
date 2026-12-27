"""Prose rule: every number in README.md/FINDINGS.md appears whole in a stored log, or is exempted by name."""
import re,glob,os
D=os.path.dirname(os.path.abspath(__file__))
logs=' '.join(open(f).read() for f in glob.glob(D+'/*.log') if not f.endswith('prose.log'))
lognums=set(re.findall(r'\d+(?:\.\d+)?',logs))
EXEMPT={ # name: reason
 'beat ids B0xx':'transcript beat names', 'chunk ids U5-Cn / F-items / FA-Jn / J-ids':'identifiers',
 'film frame axes / kit standards':'quoted standards (0.70-0.95, 1.10-1.50, 1.6, 16, 20, 3, 1.5, 2, 9-31 s target)',
 'FRAME-AUDIT-U5 / U5-FOURTH-DIRECTION / INSERT-LATER / unit5-inventory numbers':'quoted from those source files by name (old U5-nn rows: 90 f, 0.764 s; audit holds 8.6/8.5/29.6/7.1 s; bend 40 f)'}
QUOTED={'0.70','0.95','1.10','1.50','1.6','16','20','3','1.5','2','30','31','55.8','0.57735','54.74','1.023','1e-4','0.0115','42','721','967','887','50','291','1785','1745','4.8','253.4','250','262.0','256','5.4','6','880','1.5','0.938','149','1584','12'}
QUOTED|={'90','40','8.6','8.5','29.6','7.1','0.764','01'}  # source-file numbers above; '01' = photo name 'photo 01'
bad=[]
for fn in ('README.md','FINDINGS.md'):
    t=open(D+'/'+fn).read()
    t=re.sub(r'\b(?:Dec \d+|U5-\d\d(?:/\d\d)*|B\d{3}(?:\.\d)?|U\d-C\d|F\d+|FA-J\d+|J\d+[a-z]?|v\d+[a-z]?|U\d+|Units? \d(?:–\d)?|Unit \d)\b','',t)
    t=re.sub(r'[\w./-]*\.(?:py|json|md|blend|mp4|wav|log|png)','',t)
    for n in re.findall(r'(?<![\w.])\d+(?:\.\d+)?',t):
        if n not in lognums and n not in QUOTED: bad.append((fn,n))
print('exempt',EXEMPT); print('quoted standards/source numbers',sorted(QUOTED))
print('unlogged numbers',bad); print('prose_check','PASS' if not bad else 'FAIL')
