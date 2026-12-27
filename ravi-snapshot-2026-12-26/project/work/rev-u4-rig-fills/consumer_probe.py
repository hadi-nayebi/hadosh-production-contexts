import json,sys,os,copy,math
sys.path.insert(0,'kit'); sys.path.insert(0,'unit4-build')
import boats_map_u4 as B, arrow_layer
fill=json.load(open('unit4-build/spec-boats-map-fill.json'))
boats=fill['boats'] if 'boats' in fill else fill['boats_map']['boats']
print('fill rows',len(boats))
print('consumer map arrows', B.consumer_check(boats))
arrows,hub=B.probe_arrows(boats)
def row(b,n): return next(r for r in b if r['boat']==n)
plants=[('case variant Canoe',lambda b: row(b,'canoe').update(boat='Canoe')),
 ('angle as string',lambda b: row(b,'canoe').update(angle_deg='149.5')),
 ('length NaN',lambda b: row(b,'yacht').update(length=float('nan'))),
 ('length 0',lambda b: row(b,'yacht').update(length=0.0)),
 ('length negative',lambda b: row(b,'yacht').update(length=-1.410694)),
 ('angle +360 (same dir)',lambda b: row(b,'canoe').update(angle_deg=row(b,'canoe')['angle_deg']+360))]
for lab,fn in plants:
  b=copy.deepcopy(boats); fn(b)
  for who,f in (('validate',lambda x:B.validate(x,B.measure()[1])),('plan_arrows',lambda x:arrow_layer.plan_arrows(arrows,{'boats':x},hub))):
    try: f(b); print(lab,who,'ACCEPTED')
    except Exception as e: print(lab,who,'refused:',str(e)[:100])
# census: names in dump matching boat arrows / map pins
v=json.load(open('unit4-build/dump/v3.json'))
pins=[k for k in v['keys'] if k.lower().startswith('map pin')]
names={b['boat'] for b in boats}
out=[p for p in pins if p.split('| ',1)[-1] not in names]
print('census map pins',len(pins),'outside claimed 13:',len(out),out)
