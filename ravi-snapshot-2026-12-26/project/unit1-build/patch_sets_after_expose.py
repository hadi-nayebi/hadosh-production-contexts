"""Run by run_set_expose_session.sh ONLY after set_expose.py saved and the pure compare passed:
point Unit 1's set link at 'Workshop environment' (the collection now exists in kit/workshop_set.blend)."""
import json, os
p = os.path.expanduser('~/workspace/projects/section-zero-blender/unit1-build/spec/sets.json')
s = json.load(open(p))
s['library'].pop('pending_U1-SET-EXPOSE', None)
s['library']['collection'] = 'Workshop environment'
s['library']['full_collection'] = 'Workshop set'
s['library']['how'] = ("link, never append; no override. Unit 1 links 'Workshop environment' (00 camera & light, 01 atelier, "
                       "02 workbench, 03 brush jar, 05 terminal & keyboard) and brings the sign ('Back bench sign') and tray "
                       "('Ceramic tray') as keyed collection instances and the dictionary from kit/assets/dictionary.blend; "
                       "other units link 'Workshop set' = environment + sign/tray rest instances (+ the dictionary asset) "
                       "(U1-SET-EXPOSE, Dec 25 2026)")
for g, c in (('bench_sign', 'Back bench sign'), ('tray', 'Ceramic tray')):
    s['groups']['rigid_movers'][g]['collection'] = c
s.setdefault('decisions', {})['U1-SET-EXPOSE'] = (
    "set holds rigid-mover collections (instance_offset = root rest) with rest instances in 06/10; dictionary "
    "collection 04 removed (own library); CRT animated inputs exposed as Math ADD(Attribute View Layer "
    "'look|<mat>|<node>|<input>|0', rest); rest unchanged so other units render unchanged")
json.dump(s, open(p, 'w'), indent=1, ensure_ascii=False)
print('SETS.JSON PATCHED collection =', s['library']['collection'])
