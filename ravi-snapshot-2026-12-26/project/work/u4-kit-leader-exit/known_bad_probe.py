#!/usr/bin/env python3
"""Known-bad probe for U4-KIT-LEADER-EXIT: the pre-change kit (backup_src copies) must FAIL what the new tests
require -- plan refuses `exit` (no route), and leader_rig silently accepts bad exit values (no refusal) and drops
the exit from the fade request. The new kit must pass each. Prints one PASS/FAIL line per probe."""
import importlib.util, os, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
K = os.path.join(PROJ, 'kit'); sys.path.insert(0, K)


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


OLD_LR = load('leader_rig_old', os.path.join(K, 'backup_src', 'leader_rig.pre-leaderexit-20261226.py'))
OLD_AL = load('arrow_layer_old', os.path.join(K, 'backup_src', 'arrow_layer.pre-leaderexit-20261226.py'))
import leader_rig as LR, arrow_layer as AL


class O:
    def __init__(self, n): self.name = n


SPEC = {'id': 'Leader thread | carrack', 'from': {'obj': 'P', 'local': [0, 0, 0]}, 'to': {'obj': 'W', 'local': [0, 0, 0]},
        'shadow': False, 'enter': {'frame': -7 + 7, 'frames': 1, 'mode': 'fade'}, 'material': 'Map | carrack | line'}
OBJS = {'P': O('P'), 'W': O('W')}
res = []


def refuses(fn):
    try:
        fn(); return False
    except (ValueError, getattr(AL, 'LayerError', ValueError), getattr(OLD_AL, 'LayerError', ValueError)):
        return True


def line(name, cond):
    res.append(cond); print(('PASS ' if cond else 'FAIL ') + name)


LEAD = lambda ex: {'items': [dict(SPEC, exit=ex)]}
good = {'frame': 3, 'frames': 14, 'mode': 'fade'}
line('KB old plan_leaders refuses the Unit 4 exit (no build route existed)', refuses(lambda: OLD_AL.plan_leaders(LEAD(good))))
line('new plan_leaders accepts the Unit 4 exit', not refuses(lambda: AL.plan_leaders(LEAD(good))))
for bad in ({'frame': 3, 'frames': 0}, {'frame': 3, 'frames': 'x'}):
    line('KB old validate_leader_spec silently accepts exit %r' % (bad,), not refuses(lambda b=bad: OLD_LR.validate_leader_spec(dict(SPEC, exit=b), OBJS)))
    line('new validate_leader_spec refuses exit %r' % (bad,), refuses(lambda b=bad: LR.validate_leader_spec(dict(SPEC, exit=b), OBJS)))
print('KNOWN-BAD PROBE %s %d/%d' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
sys.exit(0 if all(res) else 1)
