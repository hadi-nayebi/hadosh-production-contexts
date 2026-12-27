import csv, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, '/tmp/rev-drawn')
from audit import classify, judge, family, TYPES
rows = list(csv.DictReader(open('/tmp/rev-drawn/orig.csv')))
for r in rows:
    for k in ('family_size','drawn','pres','first','last','episodes','nonfinite'):
        r[k] = int(r[k])
print('rows', len(rows))
print('types', dict(sorted(Counter(r['type'] for r in rows).items())))
print('verdicts', dict(sorted(Counter(r['verdict'] for r in rows).items())))
print('classes', dict(sorted(Counter(r['class'] for r in rows).items())))
carry=[r for r in rows if r['verdict']=='PASS-CARRY']
print('carry', len(carry), dict(sorted(Counter(r['class'] for r in carry).items())))
never=[r for r in rows if r['verdict']=='NEVER-DRAWN']
print('never', len(never), 'pres_never', sum(r['pres']==0 for r in never),
      'tiny_absent', sum(r['pres']>0 for r in never),
      'families', len({r['family'] for r in never}))
print('drawn_zero', sum(r['drawn']==0 for r in rows),
      'min_drawn_positive', min(r['drawn'] for r in rows if r['drawn']>0))
print('nonfinite_rows', [(r['object'],r['drawn'],r['pres'],r['nonfinite'])
      for r in rows if r['verdict']=='NONFINITE'])
fam=defaultdict(list)
for r in rows: fam[r['family']].append(r)
dup={f:v for f,v in fam.items() if len(v)>1}
mixed=[f for f,v in fam.items() if 0<sum(r['drawn']>0 for r in v)<len(v)]
print('families', len(fam), 'dup_families', len(dup),
      'dup_members', sum(len(v) for v in dup.values()),
      'max_family', max(len(v) for v in fam.values()), 'mixed', len(mixed))
print('episodes', dict(sorted(Counter(r['episodes'] for r in rows).items())))
# every row re-judged from its own counts; class re-derived
bad=[r['object'] for r in rows if judge({**r,'n_frames':1962})!=r['verdict']
     or classify(r['object'],r['type'])!=r['class']
     or family(r['object'])!=r['family']
     or r['family_size']!=len(fam[r['family']])]
print('row_rederive_mismatch', len(bad), bad[:5])
# unseen-spelling census: types outside TYPES; suffix shapes family() does not strip
print('types_outside count_outside', sum(r['type'] not in TYPES for r in rows))
suf=[r['object'] for r in rows if re.search(r'(\.\d{1,2}|\.\d{4,}|_\d{3}|-\d{3})$', r['object'])]
print('unstripped_suffix_names', len(suf), suf[:10])
hashnames=[r['object'] for r in rows if '#' in r['object']]
print('hash_names', len(hashnames), hashnames[:10])
dotnames=[r['object'] for r in rows if re.search(r'\.\d{3}$', r['object'])]
print('dot3_names', len(dotnames))
# reviewer plants the builder did not contain
plants=[
 ('Boundary5 | x','MESH',5,5,0),      # BRIEF boundary: drawn==5 passes
 ('Boundary4 | x','MESH',4,4,0),
 ('NeverNonfin | x','MESH',0,0,7),    # precedence NONFINITE over NEVER
 ('BriefNonfin | x','MESH',2,2,1),
 ('LowerType | x','mesh',100,100,0),  # near-miss class, verdict?
 ('EmptyType | x','',0,0,0),
 ('FloatCount | x','MESH',10.0,10,0),
 ('NoneCount | x','MESH',None,10,0),
 ('PresOver | x','MESH',10,2000,0),
 ('NonfinOver | x','MESH',10,10,2000),
]
for name,typ,d,p,nf in plants:
    print('plant',name,'type',repr(typ),'class',classify(name,typ),
          'verdict',judge({'drawn':d,'pres':p,'nonfinite':nf,'n_frames':1962}))
for name in ('Dup | a.0001','Dup | a.01','Dup | a_001','Dup | a#01',
             'Dup | a.001#2','Dup | a#2.001','Dup | a '):
    print('family_plant',repr(name),'->',repr(family(name)))
