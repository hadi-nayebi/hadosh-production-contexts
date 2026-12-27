"""Keep the editable measurement table and the independent scene specification in sync."""
from pathlib import Path
import math, json, argparse
from properties06 import derive
p=Path(__file__).resolve().parent/'unit6-build/spec'
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('--write',action='store_true',help='update map.json after editing the example properties')
opt=a.parse_args()
file=p/'map.json'
m=json.loads(file.read_text())
table=json.loads((p/'boat-examples.json').read_text())
assert set(m['fleet'])==set(table['boats'])
assert set(k for group in m['groups'].values() for k in group)==set(m['fleet'])
assert len(table['columns'])==len(table['scale_knots'])==len(table['display_units'])==3
assert all(x>0 for x in table['display_units'])
for j,r in enumerate(table['scale_knots']):
    assert all(x>0 and x<y and a<b for (x,a),(y,b) in zip(r,r[1:]))
    assert all(len(row)==3 and r[0][0]<=row[j]<=r[-1][0] for row in table['boats'].values())
tips=derive(table,m['origin'])
same=lambda a,b:math.dist(a,b)<1.e-7
for axis in range(3):
    assert abs(sum(v[axis] for v in tips.values())/len(tips)-m['origin'][axis])<1.e-8
    for key,row in table['boats'].items():
        for other,values in table['boats'].items():
            if row[axis]>values[axis]:
                assert tips[key][axis]>tips[other][axis]
offset=[x-y for x,y in zip(tips['houseboat'],m['origin'])]
step=math.hypot(*offset)
direction=[v/step for v in offset]
rows=[[f,d,0,step+(m['distance']-step)*d/m['distance']] for f,d,h,r in m['copy']]
if opt.write:
    m.update(chosen_tips=tips,house_direction=direction,step=step,copy=rows)
    file.write_text(json.dumps(m,indent=2)+'\n')
else:
    assert all(same(v,m['chosen_tips'][k]) for k,v in tips.items())
    assert abs(step-m['step'])<1.e-7 and same(direction,m['house_direction'])
    assert all(same(x,y) for x,y in zip(m['copy'],rows))
print('13 boats, 3 independent properties, centered mean and house offset verified.')

houses=json.loads((p/'house-examples.json').read_text())
rows=houses['rows']
assert len(rows)==len(m['home_spread'])==len(houses['xy'])==len(houses['xyz'])==12
columns=['era','size','defense']
seats=json.loads((p/'word-seats.json').read_text())
assert len(seats)==len(set(d['word'] for d in seats))==12
assert [r['word']for r in rows]==[s['word']for s in seats]
assert rows[0]['word']=='castle' and rows[2]['word']=='palace'
assert all(0<=r[k]<=10 for r in rows for k in columns)
assert all(2150<=s['start']<s['end']<=2246 for s in seats)
assert all(s['size']>0 for s in seats)

means=[sum(r[k] for r in rows)/len(rows) for k in columns]
assert same(means,houses['mean'])
for i,row in enumerate(rows):
    point=[(row[k]-avg)*scale for k,avg,scale in zip(columns,means,houses['scale'])]
    assert same(point,houses['xyz'][i]) and same(point[:2],houses['xy'][i]) and same(point[:2],m['home_spread'][i])
assert same(houses['xy'][0],houses['xy'][2]) and houses['xyz'][0][2]!=houses['xyz'][2][2]
print('Twelve illustrated words match the Unit 7 map. Castle and palace share the same era and size scores.')
