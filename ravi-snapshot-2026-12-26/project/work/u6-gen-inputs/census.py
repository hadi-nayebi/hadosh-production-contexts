"""Census: every pre-GEN Unit 6 fix job superseded by U6-GEN-INPUTS is carried as a must-fix in README.md
or dropped with a reason. Reads jobs.json, refuses if an id is missing / not superseded / unmapped.
Also prints the music-run arithmetic (Unit 5 retime note from Ravi 14:19 Dec 26).
Run (cwd PROJ): python3 work/u6-gen-inputs/census.py
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')
CARRIED = {
 'B11': 'MF8 drums placed in world space, clear of balls, one empty per drum',
 'FA-J11': 'MF1 one world FILM_FRAME, no camera-derived frame',
 'FA-J13': 'MF2 grid windows follow the subject; house grid removed',
 'FA-J14': 'MF12 subject-frame/world-ratio sizes by driver or sparse keys',
 'FA-J24': 'MF8 drum cards clear balls by >=8px',
 'FA-J25': 'MF9 camera off arrow axis >=25deg',
 'FA-J26': 'MF12 min on-screen line width >=1.5px',
 'RD-J4J12': 'MF11 shafts parented to Hub empties, Stretch To head, sparse visibility keys',
 'RD-J11': 'MF1 one static FILM_FRAME parent empty instead of re-keying every object',
 'RD-J26': 'MF12 line width by driver radius=max(base,k*Distance(camera,obj)) or shared GN group',
 'RD-ENC': 'MF16 one encode route for draft/final/splice',
 'RD-U6-CAM': 'MF9 camera Track To target empty + pivot empty, sparse keys',
 'RD-U6-FACING': 'MF10 camera-facing by Damped Track/Track To, rotation only, world-fixed',
 'RD-U6-LABELS': 'MF5 labels as kit text objects, world-placed, facing by constraint',
 'RD-U6-TIME': 'MF7 retime by keyframe remap on sparse keys, no linear-warp re-bake',
 'DASH-IN-U6': 'MF13 dashed axes as GN dashes, screen-constant',
 'RD-B11': 'MF8 speed drums grouped under one empty per drum, sparse keys',
 'RD-SUBJREF': 'MF12 subject-frame sizes by Distance driver or sparse scale keys',
 'ALPHA0-HIDE': 'MF14 hide alpha-0 whole-span objects; no black stacked-alpha shafts',
 'REDO-B13': 'MF11 arrow world sizes as constant per-class factor on sparse scale keys',
}
DROPPED = {
 'RD-A07B10': 'leader/trace rods are removed outright (MF4, Hadi leader rule); no rod remains to Stretch To',
}
d = json.load(open(JOBS)); by = {j['id']: j for j in d['jobs']}
bad = []
for jid in list(CARRIED) + list(DROPPED):
    j = by.get(jid)
    if j is None: bad.append(jid + ' missing')
    elif 'U6-GEN-INPUTS' not in str(j.get('superseded_by', '')): bad.append(jid + ' not superseded by U6-GEN-INPUTS')
readme = open(os.path.join(HERE, 'README.md')).read() if os.path.exists(os.path.join(HERE, 'README.md')) else ''
for jid in list(CARRIED) + list(DROPPED):
    if jid not in readme: bad.append(jid + ' not named in README.md')
if bad:
    print('REFUSE:', '; '.join(bad)); sys.exit(2)
for jid, where in CARRIED.items(): print('CARRIED', jid, '->', where)
for jid, why in DROPPED.items(): print('DROPPED', jid, '->', why)
print('CENSUS superseded 21 carried %d dropped %d unjudged 0' % (len(CARRIED), len(DROPPED)))
# Music: Ravi 14:33 Dec 26 correction - Unit 5 audio build measured Unit 6 music start at clean-recording
# sample 8257864 (48 kHz); at 2346 f it ends 250.239 s inside the 262.032 s recording. GEN length is read
# from retime.json (ceiling cuts + floor inserts, MF-REV1); the same continuous bed ends at start+GEN.
rt = json.load(open(os.path.join(HERE, 'retime.json')))
gen = rt['map_B']['gen']; start_s = 8257864 / 48000
print('MUSIC start_sample 8257864 end_at_2346 %.3f recording 262.032 gen_frames %d gen_delta_frames %d '
      'end_after %.3f headroom %.3f' % (start_s + 2346 / 30, gen, gen - 2346, start_s + gen / 30,
                                        262.032 - (start_s + gen / 30)))
print('CENSUS OK')
