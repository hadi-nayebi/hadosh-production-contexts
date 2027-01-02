from pathlib import Path as P
import json,sys,hashlib
frames={r[0]:r[1] for r in json.load(open('r2/proof/exposures.json'))['frames']}
frames.update(dict(json.load(open('r3/review/renders.json'))))
rows=json.load(open(sys.argv[1]))
assert all(x['rgb']==frames[x['frame']] for x in rows),[x['frame'] for x in rows if x['rgb']!=frames[x['frame']]]
print('Matched all',len(rows),'RGB frame digests')
