import json, subprocess as sp, sys
DOC='1ypbxVs3zEJXfmlUQ57d2WShgp6kas9xApQZqMM0d7hg'
T='Shimmer update (Dec 23, 2026, ~06:47 EST): the faint red-orange shimmer was still invisible to the eye, so a small travelling glint bead now runs along the speedboat arrow on "perpendicular" — a dark rim (8.4:1 against the cream) with a bright gold core, tail to tip in about 0.4 s, mid-arrow on the word. Only 8 frames changed; sound unchanged.'
g=lambda: json.loads(sp.run(['/opt/hatch/bin/hatch_gws_cli','docs','documents','get','--params',json.dumps({'documentId':DOC})],stdout=sp.PIPE,check=True).stdout)
txt=lambda d:''.join(e['textRun']['content'] for b in d['body']['content'] if 'paragraph' in b for e in b['paragraph']['elements'] if 'textRun' in e)
doc=g()
if 'Shimmer update (Dec 23' in txt(doc): print('already present'); sys.exit()
end=doc['body']['content'][-1]['endIndex']-1
reqs=[{'insertText':{'location':{'index':end},'text':'\n'+T}}]
r=sp.run(['/opt/hatch/bin/hatch_gws_cli','docs','documents','batchUpdate','--params',json.dumps({'documentId':DOC}),'--json',json.dumps({'writeControl':{'requiredRevisionId':doc['revisionId']},'requests':reqs},ensure_ascii=False)],stdout=sp.PIPE,stderr=sp.PIPE)
print('rc',r.returncode,r.stderr.decode()[:200])
t=txt(g()); i=t.find('Shimmer update (Dec 23'); print('READBACK',i>0,t.count('Shimmer update (Dec 23'),t[i:i+90])
