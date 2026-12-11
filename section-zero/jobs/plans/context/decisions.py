#!/usr/bin/env python3
"""Section Zero — DECISION readiness per beat (read-only on the film). Hadi 2026-12-11 17:01:
"what context do you need to gather and decide for every decision — animation choices, the number of
assets, what type of assets — so that when we want to create we don't need to make any more decisions."

Separate from completeness.py (the strict CONTEXT scorer stays untouched). Same beat files, same
units. One DECISION row is MET only when the beat file holds >=1 SOURCED row (a table row or '- '
bullet that carries 'src:') naming the actual choice. A heading alone never counts; TODO/TBD rows
never count; rows in SOURCES/PASSES/GAPS/HADI/CLOCK and the global hadi_direction boilerplate copied into every
beat never count (they are pointers, not this beat's choice); rows that only say something is MISSING / absent / not in live do not count.

  camera      a camera choice: move/static, tilt, pan, dolly, spline keys, yaw/pitch, framing
  motion      an animation choice WITH timing: ease/fade/slide/rise/rotate/pulse/spline + a time (x.x s / ddd.dd)
  asset_n     how many: an explicit count of things on screen (13 arrows, 2 boats, 12 pins...) OR an
              ASSETS inventory with >=3 rows
  asset_type  what kind: sticker / die-cut / 3D object / glass / ceramic / wireframe / glow / photo / .png/.blend/.glb
  text        on-screen text: label / tag / chip / caption / plaque / quoted on-screen word
  transition  how it enters/leaves: dissolve / crossfade / cut to / wipe / transition / fades out ... fades in
  audio       = completeness 'audio' row, OR a sourced pulse / shutter / music / duck / onset row
  handoff     = completeness 'handoff' row (HANDOFF >=2 rows)
  style       = completeness 'style' row (collection style sheet cited)
  arc         the beat names its ARC step (ARC-<n> / ARC-13ARROW, Hadi skeleton 2026-12-11 16:35)

API:  from decisions import score_decisions
      score_decisions(path) -> {'rows': {key: True|False}, 'score': 0-1, 'arc_steps': [n, ...]}
CLI:  decisions.py [--json] [--out FILE]   (default writes context/DECISIONS.json)
"""
import os, re, sys, glob, json, datetime, statistics
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import completeness as C  # noqa: E402

DKEYS = ['camera', 'motion', 'asset_n', 'asset_type', 'text', 'transition', 'audio', 'handoff', 'style', 'arc']
DLABEL = {'camera': 'Camera', 'motion': 'Motion', 'asset_n': 'Asset count', 'asset_type': 'Asset type',
          'text': 'On-screen text', 'transition': 'Transition', 'audio': 'Audio/pulse', 'handoff': 'Hand-off',
          'style': 'Style', 'arc': 'ARC step'}
NEG = re.compile(r'\bMISSING\b|\babsent\b|not in (the )?live|nothing stable|\bTODO\b|\bTBD\b|pending CPT', re.I)
TIME = re.compile(r'\d+(\.\d+)?\s*s\b|\b\d{2,3}\.\d+')
RX = {
    'camera': re.compile(r'camera|dolly|\btilt|\bpan\b|zoom|\byaw\b|\bpitch\b|\bfov\b|framing|spline keys|low 3/4|top-down|overhead', re.I),
    'motion': re.compile(r'\bease|fade|slide|\brise|\brises|lift|rotat|pulse|spline|crossfade|stagger|settle|sweep|grow|drop', re.I),
    'count': re.compile(r'\b\d{1,3}\s+(new\s+)?(boats?|arrows?|chips?|rays?|pins?|vessels?|cards?|photos?|icons?|objects?|'
                        r'assets?|spheres?|labels?|tags?|dots?|axes|lines?|prims?|nodes?|layers?|images?|bricks?|houses?|tokens?)\b', re.I),
    'asset_type': re.compile(r'sticker|die-cut|\b3D\b|glass|ceramic|wire-?frame|\bglow|photo|\.png|\.jpg|\.blend|\.glb|\.webm|\.mp4|'
                             r'flat image|material|neon|plaque', re.I),
    'text': re.compile(r'on-screen|\blabel|\btag\b|\btags\b|\bchip\b|caption|plaque|coordinate strip|title card|"[^"]{1,30}" (label|text|word)', re.I),
    'transition': re.compile(r'dissolve|crossfade|cross-fade|\bcut to\b|\bwipe\b|transition|match cut|fades? out.*fades? in|hand-?over', re.I),
    'audio': re.compile(r'pulse|shutter|music|\bduck|onset|syll|voice take|score', re.I),
    'arc': re.compile(r'\bARC-(\d+|13ARROW)\b'),
}


SKIP_SEC = {'SOURCES', 'PASSES', 'GAPS', 'HADI', 'CLOCK'}  # pointers, logs, open questions, quotes: not decisions
GLOBAL = re.compile(r'\*\*hadi_direction\[|id:\s*(ARC-LOCK|LOOK|CUT-FLOOR)\b|^-\s*\*\*gaps\[|^-\s*OPEN\b|^-\s*\?', re.I)


def _rows(text):
    out, cur = [], ''
    for ln in text.splitlines():
        if ln.startswith('## '):
            cur = re.sub(r'[^A-Z]', '', (ln[3:].split() or [''])[0].upper())
            continue
        if cur in SKIP_SEC:
            continue
        t = ln.strip()
        if GLOBAL.search(t):
            continue
        if t.startswith('- ') or (t.startswith('|') and not re.match(r'^\|[\s\-:|]+\|?$', t)):
            out.append(t)
    return out


def score_decisions(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    sec = C.sections(text)
    base = C.detail(path)['met']
    rows = _rows(text)
    # the ARC tag line counts only for the ARC row, never as camera/text/motion evidence
    src = [r for r in rows if 'src:' in r and not NEG.search(r) and not r.startswith('- **arc**:')]
    has = lambda rx, pool=src: any(rx.search(r) for r in pool)
    d = {}
    d['camera'] = has(RX['camera'])
    d['motion'] = any(RX['motion'].search(r) and TIME.search(r) for r in src)
    d['asset_n'] = has(RX['count']) or len(C._rowlines(sec.get('ASSETS', []))) >= 3
    d['asset_type'] = has(RX['asset_type'])
    d['text'] = has(RX['text'])
    d['transition'] = has(RX['transition'])
    d['audio'] = bool(base.get('audio')) or has(RX['audio'])
    d['handoff'] = bool(base.get('handoff'))
    d['style'] = bool(base.get('style'))
    steps = sorted({m for r in rows for m in RX['arc'].findall(r)}, key=lambda s: (not s.isdigit(), int(s) if s.isdigit() else 99))
    d['arc'] = bool(steps)
    return {'rows': d, 'score': round(sum(d.values()) / len(DKEYS), 3), 'arc_steps': steps}


# ARC beat ranges: ONLY those the ARC file states (v1.1, "approx, verify"); open ends stay None.
ARC_FILE = 'HADI_ARC_20261211-1635.md'


def arc_ranges():
    """Parse the ARC table's last column -> {arc: (first, last)} only where both ends are numeric."""
    out, txt = {}, open(os.path.join(HERE, ARC_FILE), encoding='utf-8').read()
    for m in re.finditer(r'^\|\s*(\d+)\s*\|\s*([^|]+)\|[^|]*\|[^|]*\|\s*([^|]*)\|\s*$', txt, re.M):
        n, name, rng = int(m.group(1)), m.group(2).strip(), m.group(3)
        nums = [int(x) for x in re.findall(r'B(\d{3})', rng)]
        out[n] = {'name': name, 'text': rng.strip(), 'first': nums[0] if nums else None,
                  'last': nums[-1] if len(nums) > 1 else None}
    return out


def main():
    now = datetime.datetime.now(ZoneInfo('America/New_York'))
    files = sorted((f for f in glob.glob(os.path.join(HERE, 'B*.md')) if re.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f),
                   key=lambda f: (C.num(os.path.basename(f)), os.path.basename(f)))
    import sys as _s; _s.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dashboard'))
    import arc as A   # shared beat->ARC mapping (Dashboard tree uses the same); six old groups retired (Hadi 17:15)
    steps = A.parse_table(open(A.ARC_FILE, encoding='utf-8').read())
    tags = {}
    per = []
    for f in files:
        b = os.path.basename(f)[:-3]
        s = score_decisions(f)
        txt = open(f, encoding='utf-8', errors='replace').read()
        fm = C.frontmatter(txt)
        m = re.match(r'"?ARC-?(\d+)', str(fm.get('arc', '')))
        # beat's own ARC tag line (CTX-ARC-TAG-1716, raw) wins over the ARC file range; first step if "a|b"
        t = re.search(r'^- \*\*arc\*\*: ARC-(\d+)', txt, re.M)
        if m: tags[b] = int(m.group(1))
        elif t: tags[b] = int(t.group(1))
        per.append({'beat': b, 'n': C.num(b), 'collection': fm.get('collection', ''), **s})
    asg = A.assign(steps, [p['beat'] for p in per], tags)
    for p in per:
        ns, firm = asg[p['beat']]; p['arc'] = ns; p['arc_firm'] = firm
    arc_steps = []
    for st in steps:
        bs = [p for p in per if st['n'] in p['arc']]
        arc_steps.append({'arc': st['n'], 'name': st['unit'], 'first': bs[0]['beat'] if bs else None, 'last': bs[-1]['beat'] if bs else None,
                          'beats': len(bs), 'shared_with': sorted({n for p in bs for n in p['arc']} - {st['n']}),
                          'score_pct': round(100 * statistics.mean(p['score'] for p in bs), 1) if bs else 0,
                          'rows_pct': {k: round(100.0 * sum(p['rows'][k] for p in bs) / len(bs)) if bs else 0 for k in DKEYS}})
    summary = {'generated': now.strftime('%Y-%m-%d %H:%M EST'), 'schema': 'decisions-v2-10rows-arc17', 'keys': DKEYS, 'labels': DLABEL,
               'beats': len(per), 'overall_pct': round(100 * statistics.mean(p['score'] for p in per), 1),
               'decision_ready': sum(1 for p in per if p['score'] == 1),
               'row_met': {k: sum(p['rows'][k] for p in per) for k in DKEYS},
               'arc_ranges': arc_ranges(), 'arc_map_note': 'Beats map to ARC steps by front-matter arc: tag, else the ARC file range; shared_with = split not decided (Hadi v2)',
               'arc_steps': arc_steps, 'per_beat': per}
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(HERE, 'DECISIONS.json')
    json.dump(summary, open(out, 'w'), indent=1)
    if '--json' in sys.argv:
        print(json.dumps({k: v for k, v in summary.items() if k != 'per_beat'}, indent=1))
    return summary


if __name__ == '__main__':
    main()
