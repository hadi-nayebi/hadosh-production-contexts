#!/usr/bin/env python3
"""Reviewer census + unseen plants for U4-RENDER-SETTINGS-AUDIT.
Claimed enumeration: audit.CONTRACT paths (judged) + audit.NEAR substrings
(near-miss); every other flattened dump leaf named unjudged."""
import importlib.util, json, sys
from collections import Counter
spec = importlib.util.spec_from_file_location(
    'audit', 'work/u4-render-settings-audit/audit.py')
a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
sys.path.insert(0, 'kit'); import render_preset as rp

dump = json.load(open(a.U4))
rows, cam = a.audit(dump)
live = [r for r in rows if r['class'] != 'absent-contract']
outside = [r for r in live if r['path'] not in a.CONTRACT]
print(f"live leaves {len(live)} judged {sum(r['class']=='judged' for r in live)} "
      f"count_outside {len(outside)}")
print('outside classes', dict(Counter(r['class'] for r in outside)))
print('outside paths', [r['path'] for r in outside])
print('camera data keys', sorted(cam['data'].keys()))
print('camera keys not in census rows',
      [k for k in sorted(cam['data'].keys())
       if f'camera/{k}' not in {r['path'] for r in rows}])
# contract vs live preset
print('PRESET', rp.PRESET)
for name, p in list(a.REFS.items()) + [('U4', a.U4)]:
    r2, _ = a.audit(json.load(open(p)))
    print(name, dict(Counter(r['verdict'] for r in r2)),
          'judged', sum(r['class'] == 'judged' for r in r2),
          'NAMED', [(r['path'], r['value']) for r in r2 if r['verdict'] == 'NAMED'])
# unseen synonym / hostile plants through classify+judge together
for path, val in [('scene/render/engine', 'BLENDER_EEVEE_NEXT'),
                  ('camera/lens_mm', 50.0),
                  ('scene/view_settings/view_transform', 'Filmic'),
                  ('scene/cycles/use_denoising', True),
                  ('scene/colour_management/view_transform', 'AgX'),
                  ('camera/dof', 0), ('scene/cycles/persistent', 1),
                  ('scene/cycles/samples', 3.0), ('scene/engine', 'CYCLES '),
                  ('scene/cycles/filter', float('inf'))]:
    cls = a.classify(path)
    print(f"plant {path}={val!r} -> {cls} "
          f"{a.judge(path, val) if cls == 'judged' else 'NAMED-UNJUDGED'}")
# render_preset.check coverage vs audit contract
print('preset apply sets lens/look/exposure/gamma/film_transparent/sequencer/light_tree: '
      'no (read kit/render_preset.py apply); check rows: engine samples resolution '
      'percent fps filter-type filter-width view motion-blur denoise dof')
