"""REV-U3-COMPARE-HARDEN-2 own plants beyond builder probes. Live compare code,
round-1 harness. Prints verdicts; no assert on the exploratory shapes."""
import os
src = open(os.path.join(os.path.dirname(__file__), '..', 'u3-compare-harden', 'probes.py')).read()
exec(src.split("run_case('honest'")[0])

_scene = scene
def scene(**kw):
    ep = kw.get('extra_pres', 1)
    if callable(ep):
        kw['extra_pres'] = 1
        keys, types, mw, col, pres, channels, ch = _scene(**kw)
        for f in range(NF): pres[f, 2] = ep(f + 1)
        return keys, types, mw, col, pres, channels, ch
    return _scene(**kw)
SIGN = lambda **kw: {'differences': [dict({'id': 'workshop-sign-linked', 'objects': ['Extra'],
        'span': '1-10', 'presence_difference': True}, **kw)], 'built_names': {}, 'replaced_by': {}}
# sign declaration emptied / shortened: absent both sides
run_case('sign-objects-empty', SIGN(objects=[]),
         gen_kw={'extra': True, 'extra_pres': 0}, ref_kw={'extra': True, 'extra_pres': 0})
run_case('sign-span-short-absent-after', SIGN(span='1-5'),
         gen_kw={'extra': True, 'extra_pres': lambda f: 1 if f <= 5 else 0, 'extra_y': 4.0},
         ref_kw={'extra': True, 'extra_pres': 0})
run_case('sign-y-nan', SIGN(),
         gen_kw={'extra': True, 'extra_y': float('nan')}, ref_kw={'extra': True, 'extra_pres': 0})
run_case('sign-duplicate-objects', SIGN(objects=['Extra', 'Extra']),
         gen_kw={'extra': True, 'extra_pres': 0}, ref_kw={'extra': True, 'extra_pres': 0})
run_case('sign-no-presence-diff-absent', SIGN(presence_difference=False),
         gen_kw={'extra': True, 'extra_pres': 0}, ref_kw={'extra': True, 'extra_pres': 0})
# judge flag combinations
run_case('judge-presence-judged-drop', entry(span='3-10', presence_judged=True,
         judge={'kind': 'time-shift', 'shift_frames': 2}),
         gen_kw={'box_x': lambda f: (f - 2) * 0.01 if f >= 3 else f * 0.01,
                 'box_pres': lambda f: 0 if f == 5 else 1},
         ref_kw={'box_x': lambda f: f * 0.01})
run_case('judge-pd-int', entry(judge={'kind': 'time-shift', 'shift_frames': 2},
         presence_difference=1))
run_case('judge-empty-pd', entry(judge={}, presence_difference=True))
run_case('judge-none-pd-ok', entry(presence_difference=True, judge=None),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})
# removed fields: duplicates, span independence, both fields same name
run_case('removed-duplicate-drawn', entry(removed_v6=['Box', 'Box']))
run_case('must-not-draw-outside-span', entry(span='1-3', must_not_draw_gen=['Box']))
run_case('removed-and-forbid-same', entry(removed_v6=['Box'], must_not_draw_gen=['Box']))
run_case('removed-name-not-object', entry(objects=['Extra'], removed_v6=['Box'],
         ), gen_kw={'extra': True}, ref_kw={'extra': True})
