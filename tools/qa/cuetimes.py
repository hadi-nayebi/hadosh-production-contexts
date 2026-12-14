"""Print the placed timeline of cues.json (same chain rule as the compiler): line, start, end, gap, text."""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def place(c):
    out = {}
    for L in c['lines']:
        w = L['words']; s0, s1 = w[0]['s'], w[-1]['e']
        start = L['place']['at'] if 'at' in L['place'] else out[L['place']['after']]['end'] + L['place']['gap']
        c0 = start - s0; out[L['id']] = {'start': start, 'end': c0+s1, 'clip0': c0, 'words': [(x['w'], c0+x['s'], c0+x['e']) for x in w]}
    return out
if __name__ == '__main__':
    c = json.load(open(os.path.join(ROOT, 'cues.json'))); P = place(c)
    for L in c['lines']:
        p = P[L['id']]; print(f"{L['id']} {p['start']:7.2f} {p['end']:7.2f}  {L['text'][:70]}")
    if len(sys.argv) > 1:
        for L in c['lines']:
            print(L['id'], ' '.join(f"{w}@{s:.2f}" for w, s, e in P[L['id']]['words']))
