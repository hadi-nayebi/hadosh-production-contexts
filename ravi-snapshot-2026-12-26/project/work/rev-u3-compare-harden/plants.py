"""Reviewer own plants beyond builder probes.py. Reuses builder harness definitions
(scene/run_case/entry) by exec'ing probes.py up to its case list; live compare code."""
import os
src = open(os.path.join(os.path.dirname(__file__), '..', 'u3-compare-harden', 'probes.py')).read()
exec(src.split("run_case('honest'")[0])

SIGN = {'differences': [{'id': 'workshop-sign-linked', 'objects': ['Extra'],
        'span': '1-10', 'presence_difference': True}], 'built_names': {}, 'replaced_by': {}}
# sign drawn in neither side: v6 scale-hidden, GEN dropped entirely
run_case('sign-absent-gen', SIGN, gen_kw={'extra': True, 'extra_pres': 0, 'extra_y': 4.0},
         ref_kw={'extra': True, 'extra_pres': 0})
# judge branch + presence_difference contradiction: presence drop under judge
run_case('judge-plus-presence-diff', entry(judge={'kind': 'time-shift', 'shift_frames': 2},
         presence_difference=True, span='3-10'),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1,
                 'box_x': lambda f: (f - 2) * 0.01 if f >= 3 else f * 0.01},
         ref_kw={'box_x': lambda f: f * 0.01})
# hostile declaration shapes
try:
    run_case('removed-v6-int', entry(removed_v6=123))
except Exception as e:
    print('removed-v6-int              CRASH %s %s' % (type(e).__name__, e))
run_case('must-not-draw-string', entry(must_not_draw_gen='Box'))
run_case('duplicate-entry-id', {'differences': [
    {'id': 'probe-entry', 'objects': ['Box'], 'span': '1-10'},
    {'id': 'probe-entry', 'objects': ['Box'], 'span': '1-10'}],
    'built_names': {}, 'replaced_by': {}})
run_case('presence-flag-string', entry(presence_difference='false'),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})
run_case('judge-shift-bool', entry(judge={'kind': 'time-shift', 'shift_frames': True}))
run_case('judge-shift-float', entry(judge={'kind': 'time-shift', 'shift_frames': 1.5}))
run_case('span-reversed', entry(span='10-1'),
         gen_kw={'box_pres': lambda f: 0 if f == 5 else 1})
run_case('differences-dict', {'differences': {}, 'built_names': {}, 'replaced_by': {}})
# one-sided channel whose owner is declared in an entry (not channel-declared)
run_case('channel-one-sided-declared-owner', entry(), ref_kw={'bevel_chan': False})
# look GEN all-NaN vs ref finite
run_case('look-gen-all-nan', EMPTY, gen_kw={'look_chan': GEN_LOOK, 'look_val': float('nan')},
         ref_kw={'look_chan': REF_LOOK, 'look_val': 0.25}, look_params=LOOK_PARAM)
# channel tolerance boundary
run_case('channel-at-tol', EMPTY, gen_kw={'bevel': 0.5001})
run_case('channel-over-tol', EMPTY, gen_kw={'bevel': 0.5002})
# sign span not covering later frames
run_case('sign-span-partial', {'differences': [{'id': 'workshop-sign-linked', 'objects': ['Extra'],
         'span': '1-5', 'presence_difference': True}], 'built_names': {}, 'replaced_by': {}},
         gen_kw={'extra': True, 'extra_y': 4.0}, ref_kw={'extra': True, 'extra_pres': 0})
