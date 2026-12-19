# Authoring aid (not part of the film), run after round3_soft.py: the soft city (round 14, plan/STYLE.md).
# Two shots of the film show the city up close: the lift-out over the avenue and the climb over the lit city (55.0 to 77.0 s, including
# the count back to 2017 down the old-town street), and the climb out of the 2017 room over the river of tokens (126.0 to 141.7 s).
# Four reviews (r10-r13) found the code-drawn box city dated there, and Hadi scored those cuts under 20. Those shots now show the city
# rendered in Blender (tools/blender/soft_city.py) from the film's own camera, at the film's own dusk, with the same lots, the same
# fog and the same lit rooms (driven by the same JSON tracks), as a world backdrop (engine/world.js "backdrops"); the engine's own
# city keeps only its depth there, so tokens and plates still pass behind buildings.
import json
ROOT = '/home/claude/q4/wt/'
# round 15: one continuous render from 55.0 s to the closing cut, with the 2017 study built in (SC_ROOM=1, tools/blender/room2017.py):
# the lift-out and the climb over the city, the count back to 2017, the whole of act 3 in the study (r13/r14 review B4: the room was
# never established), and the climb out over the river. One sequence means no switch between two renders anywhere inside it.
SHOTS = [("city_d", "assets/world/city/D/f{n}.webp", 55.0, "@along:end+0.75",
          "from the lift-out over the avenue to the closing cut: the city, the old-town street, the 2017 study and the river of years")]
for vf in ['scratch.video.json', 'video.json']:
    v = json.load(open(ROOT + vf))
    for aid, src, t0, t1, why in SHOTS:
        v['assets'][aid] = {"kind": "sequence", "src": src, "first": 0, "pad": 5, "count": 5000, "fps": 30,
                            "why": "the soft city rendered in Blender (tools/blender/soft_city.py) from the film camera, 1280x720, one frame per film frame, named by round(t x 30): " + why}
    v['assets']['hero_facade_warm'] = {"src": "assets/world/hero_facade_warm.png", "why": "the hero shop facade regraded to the soft city's plaster (tools/author/round14_facade.py)"}
    v['assets']['facade_2017_warm'] = {"src": "assets/world/facade_2017_warm.png", "why": "the 2017 building's street face regraded to the soft city's plaster (tools/author/round14_facade.py)"}
    json.dump(v, open(ROOT + vf, 'w'), indent=1, ensure_ascii=False)
W = json.load(open(ROOT + 'units/world.json'))
for pl in W['plates']:
    if pl['id'] == 'facade17':
        pl['asset'] = 'facade_2017_warm'; pl['asset_why'] = "round 14: it is only seen inside the soft city's two shots (74-77 s, 126-129 s), so it takes that city's plaster instead of the night-blue stone (r14 stills: a cold box among warm ones)"
if not any(pl['id'] == 'facade_w' for pl in W['plates']):
    base = next(pl for pl in W['plates'] if pl['id'] == 'facade')
    fw = dict(base); fw['id'] = 'facade_w'; fw['asset'] = 'hero_facade_warm'; fw['at'] = [base['at'][0], base['at'][1], base['at'][2] + 0.02]
    fw['opacity'] = [[0, 0], ["@power.Electricity", 0], ["@power.energy:end", 1, "inout"]]
    fw['why'] = ("round 15 (r14 review B3 fix 4: the blue-grey shop facade stood beside the rendered plaster city at 56.5-58.5 s): the same facade in "
                 "the rendered street's plaster tone, 2 cm in front, fading in over 'Electricity became a general kind of energy' as the street's light changes, "
                 "so from 55 s the shop building is one more block of the same street")
    W['plates'].append(fw)
for pl in W['plates']:
    if pl['id'] in ('roof17', 'side17_w', 'side17_e'):
        pl['opacity'] = [[0, 1], [55.0, 0, "hold"]]
        pl['opacity_why'] = "round 15: from 55 s the 2017 building is in the rendered backdrop, its walls and roof in the street's plaster (built around the study), so the engine's navy roof and side plates step aside (r15 still at 74.5 s: a navy box above the facade)"
    if pl['id'] in ('room17', 'room17_wl', 'room17_wr', 'room17_c'):
        pl['opacity'] = [[0, 1], [55.0, 0, "hold"]]
        pl['opacity_why'] = "round 15: from 55 s the 2017 study is part of the rendered backdrop (tools/blender/room2017.py), so the engine's own room plates step aside; the page plates stay, drawn over it"
W['city']['windows']['litScale'] = 0.45
W['city']['windows']['litScale_why'] = ("round 15 (r14 review B3: the rendered city read as a black-and-gold checker, every other window lit at random): in the "
    "rendered city and in the engine's own city (act 1) rooms are lit in blocks of 3 bays by 2 floors, and the JSON's lit fraction is scaled by 0.45, so about 14% of rooms are lit at rest "
    "and 27% where the electric wave has passed; every change the story makes to the lit fraction still plays, in proportion")
W['backdrops'] = [{"asset": aid, "time": [t0, t1], "start": 0, "why": why} for aid, src, t0, t1, why in SHOTS]
W['backdrops_why'] = ("round 14 (r13 review B3: the box city read as dated CG): in these two shots the city is the Blender render, at the film's dusk, "
                      "with the same lots, fog and lit rooms as the engine's own; each starts while the frame is covered (the shop facade at 55 s, the room "
                      "at 126 s) and ends on a cut or inside the room, so no frame shows one city change into the other")
W['backdrops_why'] += "; round 15: one render, 55 s to the closing cut, the study included"
json.dump(W, open(ROOT + 'units/world.json', 'w'), indent=1)
print('soft city backdrops:', ', '.join('%s %s-%s s' % (a, t0, t1) for a, s, t0, t1, w in SHOTS))
