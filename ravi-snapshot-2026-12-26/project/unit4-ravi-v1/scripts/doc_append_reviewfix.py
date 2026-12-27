import json, os, subprocess as sp, sys
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit4-ravi-v1/')
DOC = '1k2E1b4BvGkp97dnr2eLNZ9olB00pGZOakunIBdcdc2k'
H1, H2, N = 'HEADING_1', 'HEADING_2', 'NORMAL_TEXT'
log = open(W+'deliver/CHANGES-LOG.md').read()
section = log[log.index('## Review fixes'):]
p = [(H1, 'Ravi v1 review fixes (Dec 23, 2026, not published)')]
for ln in section.splitlines()[1:]:
    if ln.strip(): p.append((N, ln.replace('|', ' · ')))
p.append((H2, 'Your calls (rewritten full-context, not applied)'))
for ln in open(W+'deliver/TASTE-ITEMS.md').read().splitlines()[1:]:
    if ln.strip(): p.append((N, ln.replace('#', '').replace('*', '')))
def get():
    doc = json.loads(sp.run(['/opt/hatch/bin/hatch_gws_cli','docs','documents','get',
        '--params', json.dumps({'documentId': DOC})], stdout=sp.PIPE, check=True).stdout)
    txt = ''.join(e['textRun']['content'] for b in doc['body']['content'] if 'paragraph' in b
                  for e in b['paragraph']['elements'] if 'textRun' in e)
    return doc, txt
doc, txt = get()
if 'Ravi v1 review fixes' in txt:
    print('already present'); sys.exit()
end = doc['body']['content'][-1]['endIndex']-1
u16 = lambda s: len(s.encode('utf-16-le'))//2
reqs = []; idx = end; full = ''; spans = []
for st, t in p:
    t = t+'\n'; spans.append((st, idx, idx+u16(t))); full += t; idx += u16(t)
reqs.append({'insertText': {'location': {'index': end}, 'text': '\n'+full}})
for st, a, b in spans:
    reqs.append({'updateParagraphStyle': {'range': {'startIndex': a+1, 'endIndex': b+1},
                 'paragraphStyle': {'namedStyleType': st}, 'fields': 'namedStyleType'}})
body = {'writeControl': {'requiredRevisionId': doc['revisionId']}, 'requests': reqs}
r = sp.run(['/opt/hatch/bin/hatch_gws_cli','docs','documents','batchUpdate',
            '--params', json.dumps({'documentId': DOC}), '--json', json.dumps(body, ensure_ascii=False)],
           stdout=sp.PIPE, stderr=sp.PIPE)
print('rc', r.returncode, r.stderr.decode()[:300])
doc2, txt2 = get()
print('readback review fixes present:', 'Ravi v1 review fixes' in txt2,
      'peak out 701' in txt2, 'backdrop' in txt2, 'chars', len(txt2))
open(W+'logs/doc_readback_reviewfix.txt','w').write(txt2[-4000:])
