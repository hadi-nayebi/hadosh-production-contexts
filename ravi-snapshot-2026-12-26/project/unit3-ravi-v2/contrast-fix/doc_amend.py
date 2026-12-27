"""Append 'Ravi v2 amendment: accents made readable on the cream tray' to the Unit 3 Doc (one batchUpdate, end of body)."""
import json, subprocess as sp, sys
DOC = '1ypbxVs3zEJXfmlUQ57d2WShgp6kas9xApQZqMM0d7hg'; H2, N = 'HEADING_2', 'NORMAL_TEXT'
p = [(H2, 'Ravi v2 amendment (Dec 23, 2026, ~06:25 EST): accents made readable on the cream tray'),
 (N, 'An independent review found three of the four accents above made their object lighter, toward the cream tray, so at their peak the object nearly vanished: galleon arrow 1.28:1 against the cream, arrowheads 2.0:1, shimmer band 0.99:1 (it read as a gap). Same mechanism, same frames and timing; only the colour changed so each stays at least 3:1 against the cream (measured in the delivered video):'),
 (N, 'Galleon arrow glow on "direction": warm amber replaced by a deep ember amber; the dark arrow lights up burnt-orange, 3.55:1 at peak (at rest 9.7:1).'),
 (N, 'Arrowheads on "both": kit honey #E69F37 replaced by a deeper honey #B16D19, same hue; both heads one colour, 3.6:1 at peak (teal at rest 5.9:1). Please confirm this colour.'),
 (N, 'Shimmer on "perpendicular": the cream band replaced by a hotter red-orange glint travelling tail to head, 3.9:1 (at rest 3.9:1). It is now faint: the tray is so light that a brighter glint would again wash out. Your call whether faint is right, or drop it.'),
 (N, 'Only these three short stretches were re-rendered (about 4 s of picture); sound is byte-identical to before; every other frame unchanged apart from compression noise.')]
if '--send' not in sys.argv: print(len(p), 'paragraphs (dry run)'); sys.exit()
g = lambda: json.loads(sp.run(['/opt/hatch/bin/hatch_gws_cli', 'docs', 'documents', 'get', '--params', json.dumps({'documentId': DOC})], stdout=sp.PIPE, check=True).stdout)
doc = g()
txt = lambda d: ''.join(e['textRun']['content'] for b in d['body']['content'] if 'paragraph' in b for e in b['paragraph']['elements'] if 'textRun' in e)
if 'Ravi v2 amendment (Dec 23' in txt(doc): print('already present'); sys.exit()
end = doc['body']['content'][-1]['endIndex'] - 1; u16 = lambda s: len(s.encode('utf-16-le')) // 2
full, idx, spans = '', end, []
for st, t in p:
    t += '\n'; spans.append((st, idx + 1, idx + 1 + u16(t))); full += t; idx += u16(t)
reqs = [{'insertText': {'location': {'index': end}, 'text': '\n' + full}}] + [{'updateParagraphStyle': {'range': {'startIndex': a, 'endIndex': b}, 'paragraphStyle': {'namedStyleType': st}, 'fields': 'namedStyleType'}} for st, a, b in spans]
r = sp.run(['/opt/hatch/bin/hatch_gws_cli', 'docs', 'documents', 'batchUpdate', '--params', json.dumps({'documentId': DOC}), '--json', json.dumps({'writeControl': {'requiredRevisionId': doc['revisionId']}, 'requests': reqs}, ensure_ascii=False)], stdout=sp.PIPE, stderr=sp.PIPE)
print('rc', r.returncode, r.stderr.decode()[:300])
t = txt(g()); i = t.find('Ravi v2 amendment (Dec 23'); print('READBACK', i > 0, t[i:i+120].replace('\n', ' | '), '...', t[-160:].replace('\n', ' | '))
