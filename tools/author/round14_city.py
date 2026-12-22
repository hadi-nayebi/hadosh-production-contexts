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
# round 16 (script v6): the street now holds the four jobs and the facade of jobs until the fly-back leaves the last shop, so the
# rendered city starts there (it is re-rendered from that time on the v6 camera; frames are named by film time, round(t x 30))
import sys as _sys; _sys.path.insert(0, ROOT + "tools/author"); import camsim as _cs
BD0 = round(_cs.resolve("@lang:end+0.45"), 3)
# round 19: one camera with no cuts, so the render runs from the lift-out to the last frame (the closing turn to the cloud included);
# re-rendered for the round 19 camera into a new folder (G), named by round(t x 30) as before
_END = json.load(open(ROOT + 'video.json'))['duration']
SHOTS = [("city_g", "assets/world/city/G/f{n}.webp", BD0, _END,
          "from the lift-out over the avenue to the last frame: the city and its grid, the cloud's rain on the roofs, the old-town street, the 2017 study, the river of years and the turn back to the cloud")]
for vf in ['scratch.video.json', 'video.json']:
    v = json.load(open(ROOT + vf))
    v['assets'].pop('city_e', None)   # round 19: replaced by city_g (the round 18 camera's frames are not used)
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
    fw['opacity'] = [[0, 0], ["@power.electron", 0], ["@power.energy:end", 1, "inout"]]
    fw['why'] = ("round 15 (r14 review B3 fix 4: the blue-grey shop facade stood beside the rendered plaster city at 56.5-58.5 s): the same facade in "
                 "the rendered street's plaster tone, 2 cm in front, fading in over 'Electricity became a general kind of energy' as the street's light changes, "
                 "so from 55 s the shop building is one more block of the same street")
    W['plates'].append(fw)
for pl in W['plates']:
    if pl['id'] in ('roof17', 'side17_w', 'side17_e'):
        pl['opacity'] = [[0, 1], [BD0, 0, "hold"]]
        pl['opacity_why'] = "round 15: from 55 s the 2017 building is in the rendered backdrop, its walls and roof in the street's plaster (built around the study), so the engine's navy roof and side plates step aside (r15 still at 74.5 s: a navy box above the facade)"
    if pl['id'] in ('room17', 'room17_wl', 'room17_wr', 'room17_c'):
        pl['opacity'] = [[0, 1], [BD0, 0, "hold"]]
        pl['opacity_why'] = "round 15: from 55 s the 2017 study is part of the rendered backdrop (tools/blender/room2017.py), so the engine's own room plates step aside; the page plates stay, drawn over it"
# round 15 (Hadi, Dec 19: "your background, where the scene is being developed, and the visual assets that are the characters of the scene
# ... should not be competing"): the figure-ground rule, one grade for the whole place (engine/world.js STAGE), none for the characters
# round 19 second review (craft: heavy blur over the eras wide, 1:08-1:22, and B8: the pylons were lost in it): the city is the subject of the
# eras wide (the two districts light), so the stage sharpens to 1.6 as the flight west lands and softens again after the turn to 2017
W['stage'] = {"saturation": 0.38, "contrast": 0.45, "mid": "#4a4258", "knee": 0.30, "kneeSlope": 0.15, "soften": [[0, 2.6], ["@stream.token", 2.6], ["@stream.token+1.2", 3.0, "sine"], ["@humanity.machines", 3.0], ["@humanity.machines+1.5", 1.6, "sine"], ["@minds:end+0.85", 1.6], ["@minds:end+2.05", 2.6, "sine"], ["@hope.By", 2.6], ["@hope.long", 3.6, "sine"], ["@named.The", 3.6], ["@named.learn", 2.8, "sine"]],
  "soften_why": "round 15 (stills at 63-68 s: over the wide city the lit window grid was the busiest texture in frame, under the two captions and the stream): 3.0 from 'Tokens' to the cut (3.4 turned the windows into visible blocks), so the city reads as light, not specks, while the act's last captions are read, and back to 2.6 on the cut into the study; a mip bias on the rendered backdrop (2.6: about a sixth of its detail, so window grids read as light on walls, not as specks); 3.6 while the page is read in the study, so the room falls out of focus behind the page the way a lens would, and 2.8 when the room itself is shown whole",
  "why": ("figure and ground: everything that is the place (sky, ground, city, the rendered city and study, every plate not marked figure) "
          "keeps 38% of its saturation, its values pulled to 45% of their distance from one dusk mid tone, and highlights above 0.30 linear rise at 15% "
          "(no lit window or lamp in the place reaches a character's brightness), with the rendered backdrop softened (soften); the characters (motes and streams, captions, the pages being written, the four shop rooms "
          "the camera visits) are never graded, so they alone carry the accent colour, the brightest values, the sharpest edges and nearly all motion"),
  "rule": "ground: saturation (HSV S) under 0.30 and values between about 15% and 60%; figure: the only things above 0.45 saturation or 70% value"}
for pl in W['plates']:
    if pl['id'] in ('page17_title', 'page17_p1', 'page17_p3', 'page17_p4', 'room1', 'room2', 'room3', 'room4'):
        pl['figure'] = True
        pl['figure_why'] = "round 15: a character of its shot (the page being written; the shop room whose job is shown), so it is never graded with the place"
LG = W['city']['lights']
LG['gain'] = [[0, 0.12], ["@power.electron", 0.12], ["@power.energy:end", 0.45, "inout"], ["@power.energy:end", 0.45], ["@stream.stream:end", 0.12, "sine"]]
LG['gain_why'] = ("round 15 (figure and ground): the street lights are a character only while electricity is the subject, so they rise to 0.45 over "
                  "'Electricity became a general kind of energy' and hold while it lights rooms and runs factories; the rest of the film they are part of "
                  "the place at 0.12 (was 0.25 and 0.3), a quiet row of lamps instead of blue dots across every street")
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
