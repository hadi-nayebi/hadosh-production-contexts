# Authoring aid (not part of the film), run after round3_soft.py: the soft city (round 14, plan/STYLE.md).
# Two shots of the film show the city up close: the lift-out over the avenue and the climb over the lit city (55.0 to 77.0 s, including
# the count back to 2017 down the old-town street), and the climb out of the 2017 room over the river of tokens (126.0 to 141.7 s).
# Four reviews (r10-r13) found the code-drawn box city dated there, and Hadi scored those cuts under 20. Those shots now show the city
# rendered in Blender (tools/blender/soft_city.py) from the film's own camera, at the film's own dusk, with the same lots, the same
# fog and the same lit rooms (driven by the same JSON tracks), as a world backdrop (engine/world.js "backdrops"); the engine's own
# city keeps only its depth there, so tokens and plates still pass behind buildings.
import json
ROOT = '/home/claude/q4/wt/'
SHOTS = [("city_a", "assets/world/city/A/f{n}.webp", 55.0, 77.0,
          "the lift-out over the avenue, the climb over the lit city ('hands', 'minds') and the count back down the old-town street to the 2017 room"),
         ("city_b", "assets/world/city/B/f{n}.webp", 126.0, 141.7,
          "out of the 2017 room's window and up over the river of tokens, as the series' stages are named")]
for vf in ['scratch.video.json', 'video.json']:
    v = json.load(open(ROOT + vf))
    for aid, src, t0, t1, why in SHOTS:
        v['assets'][aid] = {"kind": "sequence", "src": src, "first": 0, "pad": 5, "count": 5000, "fps": 30,
                            "why": "the soft city rendered in Blender (tools/blender/soft_city.py) from the film camera, 1280x720, one frame per film frame, named by round(t x 30): " + why}
    v['assets']['facade_2017_warm'] = {"src": "assets/world/facade_2017_warm.png", "why": "the 2017 building's street face regraded to the soft city's plaster (tools/author/round14_facade.py)"}
    json.dump(v, open(ROOT + vf, 'w'), indent=1, ensure_ascii=False)
W = json.load(open(ROOT + 'units/world.json'))
for pl in W['plates']:
    if pl['id'] == 'facade17':
        pl['asset'] = 'facade_2017_warm'; pl['asset_why'] = "round 14: it is only seen inside the soft city's two shots (74-77 s, 126-129 s), so it takes that city's plaster instead of the night-blue stone (r14 stills: a cold box among warm ones)"
W['backdrops'] = [{"asset": aid, "time": [t0, t1], "start": 0, "why": why} for aid, src, t0, t1, why in SHOTS]
W['backdrops_why'] = ("round 14 (r13 review B3: the box city read as dated CG): in these two shots the city is the Blender render, at the film's dusk, "
                      "with the same lots, fog and lit rooms as the engine's own; each starts while the frame is covered (the shop facade at 55 s, the room "
                      "at 126 s) and ends on a cut or inside the room, so no frame shows one city change into the other")
json.dump(W, open(ROOT + 'units/world.json', 'w'), indent=1)
print('soft city backdrops:', ', '.join('%s %.1f-%.1f s' % (a, t0, t1) for a, s, t0, t1, w in SHOTS))
