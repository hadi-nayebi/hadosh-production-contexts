import sys, html
sys.path.insert(0, '/home/hatch/workspace/section-zero/polish/plans/ending/build')
from options import OPTIONS, COMMON_BRIDGE

INK = '#1f1a17'; CREAM = '#f4ead6'; PAPER = '#fbf6ec'; WOOD = '#6b4426'; GOLD = '#b8862b'; MUTED = '#5a4d42'

def icon(name, c):
    s = f'stroke="{c}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    f = f'fill="{c}"'
    d = {
     'dict': f'<rect x="18" y="22" width="64" height="56" rx="5" {s}/><line x1="50" y1="24" x2="50" y2="78" {s}/><rect x="26" y="34" width="18" height="8" {f}/><line x1="58" y1="38" x2="74" y2="38" {s}/><line x1="58" y1="52" x2="74" y2="52" {s}/><line x1="26" y1="52" x2="42" y2="52" {s}/>',
     'tokens': f'<rect x="12" y="38" width="38" height="26" rx="6" {s}/><rect x="56" y="38" width="32" height="26" rx="6" {s}/><text x="31" y="57" font-size="15" font-weight="700" text-anchor="middle" {f} font-family="Noto Sans">boat</text><text x="72" y="57" font-size="15" font-weight="700" text-anchor="middle" {f} font-family="Noto Sans">ness</text>',
     'nametag': f'<path d="M22 34 h44 l14 16 l-14 16 h-44 z" {s}/><circle cx="32" cy="50" r="4" {f}/><text x="54" y="57" font-size="20" font-weight="800" text-anchor="middle" {f} font-family="Noto Sans">4</text>',
     'arrows': f'<line x1="20" y1="80" x2="74" y2="26" {s}/><path d="M60 24 L76 24 L76 40" {s}/><line x1="20" y1="80" x2="80" y2="40" {s} opacity=".55"/><circle cx="20" cy="80" r="5" {f}/>',
     'container': f'<path d="M30 30 h40 l-4 50 h-32 z" {s}/><path d="M33 52 q17 -8 34 0" {s}/><line x1="26" y1="30" x2="74" y2="30" {s}/>',
     'calc': f'<rect x="20" y="16" width="60" height="68" rx="8" {s}/><rect x="30" y="26" width="40" height="16" rx="3" {f}/><circle cx="36" cy="58" r="5" {f}/><circle cx="50" cy="58" r="5" {f}/><circle cx="64" cy="58" r="5" {f}/><circle cx="36" cy="72" r="5" {f}/><circle cx="50" cy="72" r="5" {f}/><circle cx="64" cy="72" r="5" {f}/>',
     'ladder': f'<rect x="16" y="64" width="16" height="16" {f}/><rect x="38" y="50" width="16" height="30" {f} opacity=".8"/><rect x="60" y="34" width="16" height="46" {f} opacity=".6"/><path d="M18 48 Q40 18 80 22" {s}/><path d="M70 14 L80 22 L70 30" {s}/>',
     'map': f'<path d="M16 26 l22 -8 l24 8 l22 -8 v56 l-22 8 l-24 -8 l-22 8 z" {s}/><line x1="38" y1="18" x2="38" y2="74" {s} opacity=".5"/><line x1="62" y1="26" x2="62" y2="82" {s} opacity=".5"/><path d="M26 64 L50 40 L74 52" {s}/>',
     'crt': f'<rect x="16" y="18" width="68" height="52" rx="8" {s}/><rect x="26" y="28" width="48" height="32" rx="4" {f} opacity=".25"/><line x1="40" y1="82" x2="60" y2="82" {s}/><line x1="50" y1="70" x2="50" y2="82" {s}/><text x="50" y="50" font-size="13" font-weight="800" text-anchor="middle" {f} font-family="Noto Sans">12,288</text>',
     'river': f'<rect x="18" y="16" width="64" height="64" rx="4" {s}/><line x1="50" y1="16" x2="50" y2="80" {s} opacity=".5"/><path d="M18 58 q16 -8 32 0 t32 0" {s}/><path d="M30 52 h22 l-4 6 h-14 z" {f}/>',
     'tray': f'<path d="M14 40 L86 40 L76 74 L24 74 Z" {s}/><line x1="30" y1="66" x2="56" y2="48" {s}/><line x1="44" y1="66" x2="70" y2="50" {s} opacity=".6"/>',
     'keeper': f'<path d="M14 62 h60 l-8 12 h-44 z" {f}/><line x1="44" y1="62" x2="44" y2="28" {s}/><path d="M44 30 L66 56 L44 56 z" {f} opacity=".7"/><path d="M10 82 q20 -8 40 0 t40 0" {s}/>',
     'lantern': f'<rect x="38" y="34" width="24" height="32" rx="4" {s}/><line x1="50" y1="22" x2="50" y2="34" {s}/><circle cx="50" cy="50" r="7" {f}/><path d="M12 80 q20 -8 40 0 t40 0" {s}/>',
     'attention': f'<circle cx="50" cy="54" r="10" {f}/><line x1="16" y1="24" x2="42" y2="47" {s}/><line x1="84" y1="24" x2="58" y2="47" {s} opacity=".4"/><line x1="14" y1="78" x2="40" y2="60" {s} opacity=".7"/><text x="50" y="92" font-size="13" font-weight="800" text-anchor="middle" {f} font-family="Noto Sans">bank</text>',
     'predict': f'<rect x="10" y="30" width="34" height="18" rx="4" {f}/><rect x="10" y="56" width="22" height="18" rx="4" {f} opacity=".55"/><text x="58" y="45" font-size="14" font-weight="800" {f} font-family="Noto Sans">bank</text><text x="58" y="71" font-size="14" font-weight="800" {f} font-family="Noto Sans" opacity=".7">shore</text>',
    }[name]
    return f'<svg viewBox="0 0 100 100" width="96" height="96">{d}</svg>'

def fmt(t):
    t = int(t); return f'{t//60}:{t%60:02d}'

def page(key):
    o = OPTIONS[key]; A = o['accent']
    rows = []
    n = len(o['scenes'])
    for i, (t, ic, title, line, lands) in enumerate(o['scenes']):
        side = 'l' if i % 2 == 0 else 'r'
        rows.append(f'''
<div class="row {side}">
  <div class="time">{fmt(t)}</div>
  <div class="node"><div class="ic">{icon(ic, A)}</div><div class="num">{i+1}</div></div>
  <div class="card">
    <div class="ttl">{html.escape(title)}</div>
    <div class="line">{html.escape(line)}</div>
    <div class="lands"><b>lands:</b> {html.escape(lands)}</div>
  </div>
</div>''')
    bridge = ''.join(f'''<div class="br"><div class="bic">{icon(ic, A)}</div><div><div class="bt">{html.escape(t)}</div><div class="bl">{html.escape(l)}</div><div class="bn">{html.escape(nn)}</div></div></div>''' for ic, t, l, nn in COMMON_BRIDGE)
    risks = ''.join(f'<li>{html.escape(r)}</li>' for r in o['risks'])
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;background:{PAPER};font-family:"Noto Sans",sans-serif;color:{INK}}}
.top{{background:{WOOD};color:{CREAM};padding:44px 56px 40px;position:relative}}
.tag{{display:inline-block;background:{CREAM};color:{WOOD};font-weight:800;font-size:30px;border-radius:12px;padding:6px 18px;letter-spacing:1px}}
h1{{font-family:"Noto Serif",serif;font-size:66px;line-height:1.08;margin:18px 0 14px}}
.pitch{{font-size:30px;line-height:1.35}}
.len{{margin-top:16px;font-size:26px;font-weight:700;color:#f1d79a}}
.sec{{padding:26px 56px 0;font-size:24px;color:{MUTED};font-weight:700;letter-spacing:2px}}
.path{{position:relative;padding:10px 40px 20px}}
.path:before{{content:"";position:absolute;left:50%;top:0;bottom:0;width:10px;margin-left:-5px;background:repeating-linear-gradient({A} 0 26px,transparent 26px 40px);opacity:.55}}
.row{{position:relative;display:flex;align-items:center;margin:16px 0;min-height:150px}}
.row.l{{flex-direction:row-reverse}}
.node{{position:absolute;left:50%;margin-left:-60px;width:120px;height:120px;border-radius:60px;background:{CREAM};border:6px solid {A};display:flex;align-items:center;justify-content:center;z-index:2}}
.num{{position:absolute;top:-10px;right:-10px;width:42px;height:42px;border-radius:21px;background:{A};color:#fff;font-weight:800;font-size:24px;display:flex;align-items:center;justify-content:center}}
.card{{width:430px;background:#fff;border:3px solid #d9c9ad;border-radius:18px;padding:18px 20px;box-shadow:0 4px 0 #e2d4bb}}
.row.r .card{{margin-left:auto}}
.row.l .card{{margin-right:auto}}
.time{{position:absolute;top:50%;margin-top:60px;left:50%;transform:translateX(-50%);font-size:22px;font-weight:800;color:{A};background:{PAPER};padding:0 8px;z-index:3}}
.ttl{{font-family:"Noto Serif",serif;font-weight:700;font-size:32px;line-height:1.15;margin-bottom:8px}}
.line{{font-style:italic;font-size:24px;line-height:1.35;color:#2b2420;margin-bottom:10px}}
.lands{{font-size:21px;line-height:1.35;color:{MUTED}}}
.lands b{{color:{A}}}
.bridge{{margin:10px 40px 0;background:#2a2320;color:{CREAM};border-radius:24px;padding:26px 30px}}
.bh{{font-size:26px;font-weight:800;letter-spacing:2px;color:#f1d79a;margin-bottom:10px}}
.br{{display:flex;gap:20px;align-items:center;margin:14px 0}}
.bic{{background:{CREAM};border-radius:20px;flex:none}}
.bt{{font-size:30px;font-weight:800}}
.bl{{font-size:23px;font-style:italic;line-height:1.35;margin:4px 0}}
.bn{{font-size:21px;line-height:1.35;color:#e5d6bb}}
.foot{{display:flex;gap:20px;margin:24px 40px 44px}}
.box{{flex:1;border-radius:20px;padding:20px 22px;font-size:22px;line-height:1.4}}
.keep{{background:#e7efe9;border:3px solid #6f9a80}}
.risk{{background:#f7e4dc;border:3px solid #b5654a}}
.box h3{{font-size:24px;letter-spacing:1px;margin-bottom:8px}}
.risk li{{margin:0 0 8px 24px}}
.note{{margin:-24px 40px 30px;font-size:19px;color:{MUTED}}}
</style></head><body>
<div class="top"><span class="tag">OPTION {key} \u00b7 ENDING B087\u2192</span>
<h1>{html.escape(o['title'])}</h1><div class="pitch">{html.escape(o['pitch'])}</div><div class="len">{html.escape(o['length'])} \u00b7 then Attention \u2192 Prediction</div></div>
<div class="sec">HOW THE VIDEO PROGRESSES (scene-clock targets, m:ss)</div>
<div class="path">{''.join(rows)}</div>
<div class="bridge"><div class="bh">AFTER WE EXIT THE COMPUTER</div>{bridge}</div>
<div class="foot"><div class="box keep"><h3>KEEPS / CHANGES</h3>{html.escape(o['keeps'])}</div><div class="box risk"><h3>RISKS</h3><ul>{risks}</ul></div></div>
<div class="note">Planning proposal for Hadi \u2014 not approved. Times are targets, not measurements. Arrows are teaching symbols, not measured embeddings.</div>
</body></html>'''

if __name__ == '__main__':
    for k in OPTIONS:
        open(f'/home/hatch/workspace/section-zero/polish/plans/ending/build/option_{k}.html', 'w').write(page(k))
    print('ok')
