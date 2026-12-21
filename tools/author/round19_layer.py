# Authoring aid (round 19, plan/CHOREOGRAPHY-r19.md): the round 19 layer over the acts. Run after round3_act4.py, before round3_soft.py.
# It adds what the plan adds to the one world: the cloud's soft body (act 1 onward), the rain from it (act 2), the electron stream on its
# wires (act 2), and the one continuous camera (no cuts). The JSON it writes is the decision layer; this script does the arithmetic.
import json, math, sys
sys.path.insert(0, '/home/claude/q4/wt/tools/author')
import camsim
ROOT = '/home/claude/q4/wt/'
world = json.load(open(ROOT + 'units/world.json'))
def add(a, b): return [a[i] + b[i] for i in range(3)]
def r1(v): return [round(x, 2) for x in v]
R = [880, 330, -90]; CREAM = [680, 320, -80]; PAST = [740, 340, -100]
CW, CH = 260.0, 130.0          # the cloud body: tools/blender/token_cloud.py renders 12.4 x 6.2 units; at 21 m a unit (round3_act1.py CLOUD_S)
k_c = round((562/6000)**(1/3), 3); k_p = round((18/6000)**(1/3), 3)
plates = world.setdefault('plates', [])
plates[:] = [p for p in plates if p['id'] not in ('cloud', 'cloud_past', 'cloud_cream')]
# a slow breath on the body's size (+-1.5%, 7 s a cycle): a cloud is never still; keyed every 1.75 s with sine eases, one continuous swell
breath = []; t = 0.0
while t < 200:
    k = 1 + 0.015*math.sin(2*math.pi*t/7.0); breath.append([round(t, 2), [round(CW*k, 1), round(CH*k, 1)], "sine"]); t += 1.75
plates.append({"id": "cloud", "asset": "cloud_amber", "at": r1(R), "size": [CW, CH], "billboard": True, "depthWrite": False, "alphaTest": 0.0, "gain": 1.05, "fog": False, "order": -2,
  "tracks": {"size": breath},
  "opacity": [[0, 0.5], ["@hook.three", 0.5], ["@hook.quadrillion", 1.0, "inout"], ["@growth.Its", 1.0], ["@growth.monthly:end", 0.12, "inout"], ["@growth.grew+1.7", 0.12],
              ["@growth.times:end", 1.0, "inout"], ["@tenth", 1.0], ["@tenth.tenth+0.6", 0.18, "inout"], ["@where.And", 0.18], ["@where.And+1.2", 1.0, "inout"]],
  "why": "round 19 (Hadi, Dec 21: the source of tokens is a literal cloud in the sky): the month's tokens are a cloud over the east district; this is its soft body (a volumetric cumulus rendered in Blender, tools/blender/token_cloud.py), 260 m wide, its flat base 55 m under its centre; it always faces the camera (a cloud has no sides) and breathes slowly",
  "opacity_why": "dim before it is named; lights on 'quadrillion' as its motes do; on 'Its monthly processing' it fades to where it stood two years before (May 2024's cloud then grows into it); while the month is a cube it is a faint haze; it fills again as the cube loosens back into it, before it rains"})
past = []
for j in range(13):   # 'grew by more than three hundred times in two years': one eased move, position and size together
    u = j/12; e = 0.5 - 0.5*math.cos(math.pi*u); kk = k_p + (1 - k_p)*e
    past.append([("@growth.grew+%.3f" % (1.7*u)), r1([PAST[i] + (R[i] - PAST[i])*e for i in range(3)]), "linear"])
plates.append({"id": "cloud_past", "asset": "cloud_amber", "at": r1(PAST), "size": [round(CW*k_p, 1), round(CH*k_p, 1)], "billboard": True, "depthWrite": False, "alphaTest": 0.0, "gain": 1.05, "fog": False, "order": -2,
  "tracks": {"at": [[0, r1(PAST)]] + past, "size": [[0, [round(CW*k_p, 1), round(CH*k_p, 1)]]] + [[p[0], [round(CW*(k_p + (1 - k_p)*(0.5 - 0.5*math.cos(math.pi*j/12))), 1), round(CH*(k_p + (1 - k_p)*(0.5 - 0.5*math.cos(math.pi*j/12))), 1)], "linear"] for j, p in enumerate(past)]},
  "opacity": [[0, 0], ["@growth.Its", 0], ["@growth.Its+0.5", 1.0, "inout"], ["@growth.grew+1.7", 1.0], ["@growth.times:end", 0.0, "inout"]],
  "why": "May 2024: the same cloud two years earlier, its volume 1/330 of today's (so its size is 1/6.9); on 'grew' it travels right (later is right) and grows into today's cloud in one eased move (13 keys on one cosine curve, so it never stops on the way), and hands over to it"})
plates.append({"id": "cloud_cream", "asset": "cloud_cream", "at": r1(CREAM), "size": [round(CW*k_c, 1), round(CH*k_c, 1)], "billboard": True, "depthWrite": False, "alphaTest": 0.0, "gain": 1.0, "fog": False, "order": -2,
  "opacity": [[0, 0], ["@howmuch.people", 0], ["@howmuch.three", 0.9, "inout"], ["@tenth", 0.9], ["@tenth.tenth+0.6", 0.15, "inout"], ["@where.And", 0.15], ["@where.And+0.6", 0, "inout"]],
  "why": "people's text, counted: a small cream cloud beside the month, its volume a tenth of it (size to the cube root); it forms as the rising writing reaches the sky"})
world['plates'] = plates
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)
print('round 19 layer: plates', len(plates))
