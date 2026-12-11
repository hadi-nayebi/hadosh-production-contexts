#!/usr/bin/env python3
"""json2md.py [BEAT ...] — convert plans/context/<BEAT>.json (machine copy) into the
working-memory file plans/context/<BEAT>.md (Hadi 12:00): STABLE = what the LIVE video has
(read from live branch fragments on GitHub), PROPOSED = everything else, each item tagged
pass / src / maturity. Never overwrites an existing .md (passes own it after conversion).
Read-only on GitHub; never writes JSON anywhere."""
import sys, os, json, base64, re, glob
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
D = os.path.expanduser('~/workspace/section-zero/polish/plans/context')
R = '/repos/hadi-nayebi/hadosh-production-contexts'
P = 'section-zero/muse-polish/system/scenes/section-zero/'
_live = {}

def live_frag(name):
    if name not in _live:
        st, f = gh.call('GET', R + '/contents/' + P + name + '?ref=muse/section-zero-polish')
        _live[name] = json.loads(base64.b64decode(f['content'])) if st == 200 else None
    return _live[name]

def frag_name(beat):
    n = int(re.match(r'B(\d+)', beat).group(1)); a = (n - 1) // 5 * 5 + 1
    return 'b%03d-%03d.json' % (a, a + 4)

def stable(beat):
    d = live_frag(frag_name(beat))
    hit = [b for b in (d or {}).get('beats', []) if b.get('id') == beat]
    if not hit:
        return ['- Not in the live video (live head muse/section-zero-polish). Nothing stable yet.']
    b = hit[0]; t0, t1 = b.get('start'), b.get('end')
    out = ['- Live: `%s` beat %s, film %s–%s s (src: live %s beats[%s])' % (frag_name(beat), beat, t0, t1, frag_name(beat), beat)]
    nar = (b.get('written') or {}).get('narration')
    if nar: out.append('- Narration live: "%s"' % nar)
    nodes = []
    for lst in (d.get('nodes') or {}).values():
        for nd in lst if isinstance(lst, list) else []:
            tm = nd.get('time')
            if isinstance(tm, list) and len(tm) == 2 and t0 is not None and tm[0] < t1 and tm[1] > t0 - 2.2:
                nodes.append('`%s` %s %s' % (nd.get('id'), nd.get('type'), tm))
    out.append('- Live nodes overlapping this beat (node-clock may be film−2.1333; L pass must describe each): ' + ('; '.join(nodes[:25]) or 'none found'))
    out.append('- Detail of what each node shows: TO SYNC (L pass).')
    return out

def items(x, path=''):
    if isinstance(x, dict):
        if 'src' in x or 'v' in x:
            yield path, x; return
        for k, v in x.items():
            if k in ('passes',): continue
            yield from items(v, path + '.' + k if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from items(v, '%s[%d]' % (path, i))
    elif x not in (None, '', [], {}):
        yield path, {'v': x}

def bullet(path, it):
    v = it.get('v', {k: w for k, w in it.items() if k not in ('src', 'pass')})
    v = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return '- **%s**: %s — src: %s — pass: %s — maturity: raw' % (path, v[:400], it.get('src', 'MISSING'), it.get('pass', '?'))

def main(beats):
    for j in beats or sorted(glob.glob(os.path.join(D, 'B*.json'))):
        beat = os.path.basename(j)[:-5] if j.endswith('.json') else j
        md = os.path.join(D, beat + '.md')
        if os.path.exists(md): print('keep', md); continue
        js = os.path.join(D, beat + '.json')
        ctx = json.load(open(js)) if os.path.exists(js) else {}
        L = ['# %s — working memory (OBSERVE only; never the scene JSON)' % beat, '',
             'Converted from %s.json (machine copy) by json2md.py. Passes append; maturity raw → checked (reviewer verified src) → ready (PLAN may use).' % beat,
             '', '## STABLE — in the live video now', ''] + stable(beat) + ['', '## PROPOSED — may be introduced (not in the video)', '']
        L += [bullet(p, it) for p, it in items({k: v for k, v in ctx.items() if k not in ('beat', 'passes')})]
        L += ['', '## PASSES', ''] + ['- %s' % json.dumps(p, ensure_ascii=False) for p in ctx.get('passes', [])]
        open(md, 'w').write('\n'.join(L) + '\n'); print('wrote', md)

if __name__ == '__main__':
    main(sys.argv[1:])
