"""REV-RD-SET-U2 probe: whole class of spec mutations vs check_set_link.problems."""
import copy, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import check_set_link as c

spec = json.load(open(c.SPEC))
cases = []
def add(name, mut):
    cases.append((name, mut))

m = copy.deepcopy(spec); add('reference (live spec)', m)
m = copy.deepcopy(spec); m['groups']['rigid_movers'] = {'bench_sign': {}, 'tray': {}}
add('Workshop set + sign/tray movers (double sign/tray)', m)
m = copy.deepcopy(spec); m['library']['path'] = 'kit/assets/workshop_set.blend'
add('same basename, wrong dir (missing file)', m)
m = copy.deepcopy(spec); m['library']['collection'] = 'Workshop environment'
m['groups']['rigid_movers'] = {'bench_sign': {}, 'tray': {}}
add('Unit 1 form env+movers (decision says whole set for U2)', m)
m = copy.deepcopy(spec); m['library']['how'] += ' Actually append it and override the sun.'
add('prose contradicts itself after required phrases', m)
m = copy.deepcopy(spec); m['library']['never_override'] = ['Window wash', 'LANGUAGE MODELS']
add('never_override names only, values dropped', m)
m = copy.deepcopy(spec); del m['library']['collection']
add('collection missing', m)
m = copy.deepcopy(spec); m['library'] = {}
add('library empty', m)
m = copy.deepcopy(spec); m['library']['path'] = '/etc/hostname'
add('absolute non-blend path', m)

for name, mut in cases:
    print('%-58s -> %s' % (name, c.problems(mut) or 'PASS'))
print('check() live:', c.check() or 'PASS')
