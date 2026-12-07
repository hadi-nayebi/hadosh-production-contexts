"""Unit 4 - INVITATION. Place: the far right of the bench. The Transformer stack stays on the paper; ChatGPT's letters
gather beside it; the ability chain and the years 2017-today are laid out along a steel rule on the bench edge; past it,
a row of empty plinths waits for the episodes to come. The first one lights on 'Let's start at the beginning.'"""
from common import at, start, end, k, pcard
from d3 import PX, PZ

def d4():
    o = []
    t_t = at('N32', 'T'); t_tf = at('N32', 'Transformer')
    o.append({"type": "tiles", "p": [PX + 0.27, 0.03, PZ + 0.02], "height": 0.05, "gap": 0.006, "enter": "drop", "dur": 0.5, "dropH": 1.6, "glow": 0.15,
              "words": [{"w": "Chat", "at": at('N32', 'ChatGPT') - 0.25}, {"w": "G", "at": at('N32', 'ChatGPT') - 0.15}, {"w": "P", "at": at('N32', 'ChatGPT') - 0.05}, {"w": "T", "at": at('N32', 'ChatGPT') + 0.05, "hiAt": t_tf, "hiDur": 1.4}],
              "outAt": end('N32') + 0.6, "outDur": 0.5, "outDy": 1.2})
    # steel rule along the bench edge with the chain of abilities and the years
    RX0 = 2.55
    o.append({"type": "mesh", "geo": {"type": "box", "args": [1.0, 0.002, 0.035]}, "p": [RX0 + 0.5, 0.001, 0.36], "receiveShadow": True, "castShadow": True, "mat": {"map": "rule", "roughness": 0.3, "metalness": 0.85}})
    t_one = at('N33', 'one'); t_grew = at('N33', 'grew'); t_ag = at('N33', 'agentic')
    chain = [("next word", t_one - 0.1), ("answers", t_grew), ("translation", t_grew + 0.3), ("summaries", t_grew + 0.6), ("agents doing jobs", t_ag - 0.1)]
    o.append({"type": "tiles", "p": [RX0 + 0.5, 0.012, 0.3], "r": [-60, 0, 0], "height": 0.042, "gap": 0.012, "enter": "rise", "dur": 0.5, "glow": 0.15,
              "words": [{"w": w, "at": t, "glow": 0.45 if w.startswith("agents") else 0.15} for w, t in chain], "outAt": start('N34') + 0.3, "outDur": 0.5, "outDy": 0.6})
    years = list(range(2017, 2027)); t0 = at('N34', 'twenty'); t1 = at('N34', 'today')
    o.append({"type": "tiles", "p": [RX0 + 0.5, 0.008, 0.37], "r": [-75, 0, 0], "height": 0.026, "gap": 0.01, "enter": "drop", "dur": 0.4, "dropH": 1.4, "glow": 0.15,
              "words": [{"w": str(y), "at": t0 - 0.2 + (t1 - t0 + 0.3) * i / 9, "glow": 0.45 if y in (2017, 2026) else 0.15} for i, y in enumerate(years)]})
    # plinths for the episodes to come
    for i in range(5):
        x = 3.2 + i * 0.2
        o.append({"type": "mesh", "geo": {"type": "box", "args": [0.13, 0.06 + 0.01 * i, 0.13]}, "p": [x, (0.06 + 0.01 * i) / 2, -0.12], "castShadow": True, "receiveShadow": True, "mat": {"color": "#efe8dc", "roughness": 0.8}})
    t_beg = at('N35', 'beginning')
    o.append({"id": "plinthLight", "type": "mesh", "geo": {"type": "circle", "args": [0.07, 48]}, "r": [-90, 0, 0], "p": [3.2, 0.0605, -0.12], "mat": {"type": "basic", "color": "#ffd9a0", "transparent": True, "opacity": 0.0, "blending": "add", "depthWrite": False},
              "tracks": {"opacity": [k(0, 0), k(t_beg - 0.2, 0), k(t_beg + 0.5, 0.9, 'out')]}})
    o.append({"type": "tiles", "p": [3.2, 0.09, -0.12], "height": 0.03, "enter": "drop", "dur": 0.6, "dropH": 2.5, "glow": 0.4, "words": [{"w": "next word", "at": t_beg - 0.1}]})
    pos = [k(start('N32') - 0.2, [PX + 0.22, 0.24, 0.6], 'inOutSine'), k(end('N32'), [PX + 0.26, 0.22, 0.56], 'linear'),
           k(start('N33') + 0.2, [RX0 + 0.5, 0.42, 1.2], 'inOutSine'), k(end('N33') + 0.2, [RX0 + 0.5, 0.4, 1.15], 'linear'),
           k(t0 - 0.3, [RX0 + 0.25, 0.22, 0.85], 'inOutSine'), k(t1 + 0.4, [RX0 + 0.75, 0.22, 0.85], 'inOutSine'),
           k(at('N34', 'use') - 0.3, [2.4, 0.6, 1.8], 'inOutSine'), k(start('N35') - 0.2, [3.0, 0.42, 1.0], 'inOutSine'), k(end('N35') + 3.2, [3.15, 0.3, 0.6], 'inOutSine')]
    tgt = [k(start('N32') - 0.2, [PX + 0.2, 0.08, PZ - 0.04], 'inOutSine'), k(end('N32'), [PX + 0.22, 0.07, PZ - 0.02], 'linear'),
           k(start('N33') + 0.2, [RX0 + 0.5, 0.03, 0.28], 'inOutSine'), k(end('N33') + 0.2, [RX0 + 0.5, 0.03, 0.28], 'linear'),
           k(t0 - 0.3, [RX0 + 0.3, 0.01, 0.36], 'inOutSine'), k(t1 + 0.4, [RX0 + 0.7, 0.01, 0.36], 'inOutSine'),
           k(at('N34', 'use') - 0.3, [1.2, 0.2, -0.1], 'inOutSine'), k(start('N35') - 0.2, [3.4, 0.08, -0.12], 'inOutSine'), k(end('N35') + 3.2, [3.25, 0.08, -0.12], 'inOutSine')]
    C = lambda *a, **kw: o.append(pcard(a[0], a[1], pos, tgt, *a[2:], **kw))
    C("c_gpt", "Generative Pre-trained Transformer", t_tf - 0.1, end('N32') + 0.4, sy=0.42, d=0.35, rel=0.038)
    C("c_series", "in this series", start('N33'), at('N33', 'how') - 0.1, sy=0.42, d=0.45, rel=0.045, ink="#8a3f06")
    C("c_use", "how to use it", at('N34', 'use') - 0.1, end('N34') + 1.0, sx=-0.2, sy=0.35, d=0.9, rel=0.045, at_t=at('N34', 'use') + 0.6)
    C("c_live", "how to live through it", at('N34', 'live') - 0.1, end('N34') + 1.0, sx=0.2, sy=0.12, d=0.9, rel=0.045, at_t=at('N34', 'use') + 0.6, ink="#8a3f06")
    C("c_ep1", "episode 1", t_beg, None, sy=0.38, d=0.5, rel=0.045, at_t=end('N35') + 1.0)
    return o, pos, tgt, []
