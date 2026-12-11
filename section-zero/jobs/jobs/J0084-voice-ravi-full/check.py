import json,glob,sys
out=[]
for f in sorted(glob.glob('tmp/*.res.json')):
    r=json.load(open(f)); bad=[]
    if r['mode']=='match':
        if r['clone_duration']:
            te=r['duration']/r['clone_duration']-1
            if abs(te)>0.03: bad.append(f"total {te:+.3f}")
        if r['length_err']>0.03: bad.append(f"speech {r['length_err']:+.3f}")
    elif not 4.8<=r['pace_syl_s']<=5.4: bad.append(f"pace {r['pace_syl_s']}")
    if abs(r['lufs']+20.1)>0.3: bad.append(f"lufs {r['lufs']}")
    if r['peak_dbfs']>-2.0: bad.append(f"peak {r['peak_dbfs']}")
    if bad: out.append(r['id']); print(r['id'],r['mode'],r['speed'],bad)
open('bad.txt','w').write('\n'.join(out))
