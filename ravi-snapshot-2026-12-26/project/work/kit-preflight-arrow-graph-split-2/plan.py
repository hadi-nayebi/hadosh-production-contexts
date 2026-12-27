"""Split plan for KIT-PREFLIGHT-ARROW-GRAPH + checker (redo -2).

Known-bad first: a sub-job over the atomic limit, a module unassigned or
assigned twice, a missing claim_proof field, a missing PROBES row, or an
owned preflight FAIL case with no owning sub-job must refuse by name.
Coverage is read from the live enum_consumption() census, never from the
plan's own numbers. The four FAIL cases the original job owned are named
in OWNED_CASES, each with its owning sub-job(s); check() refuses a case
dropped, ownerless, or owned by a job outside the plan.
"""
import copy
import sys

sys.path.insert(0, 'kit')

SKILLS = ['~/workspace/custom-skills/worker_build/SKILL.md',
          '~/workspace/custom-skills/worker_ops/SKILL.md']
ATOMIC_MAX = 25  # register long-job rule: est over 25 needs split/justification


def _cp(reference, known_bad, live_shape, boundary):
    return {'scope': 'single', 'reference': reference, 'known_bad': known_bad,
            'live_shape': live_shape, 'boundary': boundary}


_COMMON = (' Classify in kit/preflight_build.py enum tables only '
           '(ENUM_ATTRS/ENUM_SITES/NON_ENUM_ATTRS/DISPATCH_FIELDS/'
           'ATTRIBUTE_DISPATCH/NEW_TYPE_RECEIVERS/NEW_NAME_RECEIVERS/'
           'COMPUTED_ATTR_SITES/GETATTR_ATTRS/KW_ENUM_ARGS); vocabularies '
           'from kit/bpy_api_4_3.json + each module validator, never copied '
           'from observed literals alone. Done when enum_consumption() '
           'reports no problem naming these modules and a planted typo '
           'literal in a classified vocabulary is still refused by name. '
           'Fresh review in the code-done batch; prose_count_evidence and '
           'census_evidence recorded. Between units (pipeline freeze): '
           'depends on LOCK-U3 chain. No Blender/film/pins/delivery; '
           'no builder/spec behaviour change.')

PLAN = [
    {'id': 'KIT-PREFLIGHT-GRID-ASSET-ENUM', 'est_min': 20,
     'modules': ['grid_asset.py'], 'depends_on': ['LOCK-U3'],
     'task': 'Classify grid_asset.py in the preflight enum tables: its '
             'assigned attrs, enum sites (incl. data_type RGBA vocabulary), '
             '.new() receivers (meshes/materials), dispatch fields, '
             'getattr/setattr sites.' + _COMMON,
     'claim_proof': _cp(
         'enum_consumption() problems naming grid_asset.py at split time',
         'typo literal in a classified grid_asset vocabulary passes',
         'kit/grid_asset.py as imported by build_unit',
         'grid_asset.py classification only; out of scope: grid logic, '
         'other modules, builder/spec behaviour')},
    {'id': 'KIT-PREFLIGHT-ORIGIN-GRID-ENUM', 'est_min': 20,
     'modules': ['origin_grid.py'],
     'depends_on': ['KIT-PREFLIGHT-GRID-ASSET-ENUM'],
     'task': 'Classify origin_grid.py in the preflight enum tables: its '
             'assigned attrs, enum sites, .new() receivers, dispatch '
             'fields, getattr/setattr sites. Serial after grid_asset: '
             'same table file.' + _COMMON,
     'claim_proof': _cp(
         'enum_consumption() problems naming origin_grid.py at split time',
         'typo literal in a classified origin_grid vocabulary passes',
         'kit/origin_grid.py as imported by build_unit',
         'origin_grid.py classification only; out of scope: grid logic, '
         'other modules, builder/spec behaviour')},
    {'id': 'KIT-PREFLIGHT-ARROWS-LABELS-ENUM', 'est_min': 20,
     'modules': ['arrows.py', 'labels.py', 'arrow_seat.py'],
     'depends_on': ['KIT-PREFLIGHT-ORIGIN-GRID-ENUM'],
     'task': 'Classify arrows.py, labels.py and arrow_seat.py in the '
             'preflight enum tables, incl. arrow_seat dispatch fields '
             '(mode/source/head/sizing, timing static|episode vocabulary '
             'from its validator). Serial: same table file.' + _COMMON,
     'claim_proof': _cp(
         'enum_consumption() problems naming arrows/labels/arrow_seat '
         'at split time',
         'typo literal in a classified arrow/label vocabulary passes',
         'kit/arrows.py, kit/labels.py, kit/arrow_seat.py',
         'arrows/labels/arrow_seat classification only; out of scope: '
         'arrow/label logic, other modules, builder/spec behaviour')},
    {'id': 'KIT-PREFLIGHT-LEADER-WORLD-ENUM', 'est_min': 15,
     'modules': ['leader_rig.py', 'world_sizing.py', 'film_frame.py'],
     'depends_on': ['KIT-PREFLIGHT-ARROWS-LABELS-ENUM'],
     'task': 'Classify leader_rig.py, world_sizing.py and film_frame.py '
             'in the preflight enum tables, incl. leader constraint '
             'vocabulary COPY_LOCATION/STRETCH_TO from bpy_api_4_3.json '
             'and world_sizing entrance dispatch vocabulary from its '
             'validator. Serial: same table file.' + _COMMON,
     'claim_proof': _cp(
         'enum_consumption() problems naming leader_rig/world_sizing/'
         'film_frame at split time',
         'typo constraint type literal passes constraints.new vocabulary',
         'kit/leader_rig.py, kit/world_sizing.py, kit/film_frame.py',
         'leader/world/film-frame classification only; out of scope: '
         'rig/sizing logic, other modules, builder/spec behaviour')},
    {'id': 'KIT-PREFLIGHT-GRAPH-TAIL-ENUM', 'est_min': 15,
     'modules': ['arrow_layer.py', 'build_unit.py', 'chunk_scope.py',
                 'ci.py', 'cpulock.py', 'blend_census.py'],
     'depends_on': ['KIT-PREFLIGHT-LEADER-WORLD-ENUM'],
     'task': 'Classify the tail modules arrow_layer.py, build_unit.py, '
             'chunk_scope.py, ci.py, cpulock.py, blend_census.py in the '
             'preflight enum tables. blend_census dict kwargs '
             'socket_type/in_out are false positives (dict keys, not '
             'new_socket): fix classifier scope or rename with reason, '
             'never widen KW_ENUM_ARGS to accept computed values. '
             'Serial: same table file.' + _COMMON,
     'claim_proof': _cp(
         'enum_consumption() problems naming the six tail modules at '
         'split time',
         'computed socket_type value accepted as classified',
         'kit/arrow_layer.py, kit/build_unit.py, kit/chunk_scope.py, '
         'kit/ci.py, kit/cpulock.py, kit/blend_census.py',
         'tail-module classification + blend_census classifier scope '
         'only; out of scope: builder/CI behaviour, other modules')},
    {'id': 'KIT-PREFLIGHT-PROBES-ROWS', 'est_min': 15,
     'modules': [], 'probes': ['L2c_arrows', 'L6c_grid',
                               'L6d_camera_children'],
     'depends_on': ['KIT-PREFLIGHT-GRAPH-TAIL-ENUM'],
     'task': 'Add the missing PROBES rows L2c_arrows, L6c_grid, '
             'L6d_camera_children in kit/preflight_build.py so '
             'set(PROBES) == set(FAILURE_MODES): each probe runs its '
             'layer validator in plain Python (arrow_layer.plan_layer '
             'refusals, grid_asset.check_occurrences, camera/arrow '
             'child editable check) over the spec, fail closed by name '
             'on malformed/missing spec sections. Known-bad first: '
             'planted malformed arrows/grid spec section named on its '
             'row; live Unit 3 spec rows pass. Also owns the '
             'layer-enumeration selftest FAIL case: selftest hard-codes '
             'len(layers) == 12 while live layers == FAILURE_MODES rows '
             '(15 at split time); derive the expected count from '
             'FAILURE_MODES (len(layers) == len(FAILURE_MODES), set '
             'equality already proven by layer_enumeration problems '
             'empty), never a hard-coded count, so adding PROBES rows '
             'or a future layer cannot re-break it. Known-bad first: '
             'planted extra layer row named by layer_enumeration, and '
             'the count check passes only when layers match '
             'FAILURE_MODES exactly. Fresh review in the '
             'code-done batch; prose_count_evidence and census_evidence '
             'recorded. Between units (pipeline freeze). No '
             'Blender/film/pins/delivery; no builder behaviour change.',
     'claim_proof': _cp(
         'FAILURE_MODES rows L2c_arrows/L6c_grid/L6d_camera_children '
         'with no PROBES row at split time, plus layer-enumeration '
         'selftest case (hard-coded len(layers) == 12 vs live 15)',
         'malformed arrows spec section passes preflight unnamed',
         'kit/preflight_build.py PROBES/FAILURE_MODES + live spec',
         'three PROBES rows + layer-enumeration count case only; '
         'out of scope: enum tables, builder behaviour, other '
         'layers')},
]

REMAINDER = {'id': 'KIT-PREFLIGHT-ARROW-GRAPH', 'est_min': 15,
             'depends_on': [p['id'] for p in PLAN]}

_ENUM_JOBS = ['KIT-PREFLIGHT-GRID-ASSET-ENUM',
              'KIT-PREFLIGHT-ORIGIN-GRID-ENUM',
              'KIT-PREFLIGHT-ARROWS-LABELS-ENUM',
              'KIT-PREFLIGHT-LEADER-WORLD-ENUM',
              'KIT-PREFLIGHT-GRAPH-TAIL-ENUM']
# The four preflight FAIL cases the original est-60 job owned, each with
# its owning sub-job(s). unit1/unit2 live-spec global problems are enum
# consumption + PROBES mismatch, so both classes own them.
OWNED_CASES = [
    {'case': 'unit1-live-spec-global-problems',
     'owners': _ENUM_JOBS + ['KIT-PREFLIGHT-PROBES-ROWS']},
    {'case': 'unit2-live-spec-global-problems',
     'owners': _ENUM_JOBS + ['KIT-PREFLIGHT-PROBES-ROWS']},
    {'case': 'enum-consumption-problems', 'owners': list(_ENUM_JOBS)},
    {'case': 'layer-enumeration-selftest-count',
     'owners': ['KIT-PREFLIGHT-PROBES-ROWS']},
]
REQUIRED_CASES = [c['case'] for c in OWNED_CASES]


def check(plan, remainder, live_modules, live_probes_missing,
          cases=None):
    probs = []
    seen = {}
    for job in plan:
        if not isinstance(job.get('est_min'), int) \
                or isinstance(job.get('est_min'), bool) \
                or not 0 < job['est_min'] <= ATOMIC_MAX:
            probs.append('%s est_min %r over atomic max %d without named '
                         'steps' % (job['id'], job.get('est_min'),
                                    ATOMIC_MAX))
        cp = job.get('claim_proof') or {}
        for field in ('scope', 'reference', 'known_bad', 'live_shape',
                      'boundary'):
            if not cp.get(field):
                probs.append('%s claim_proof missing %s'
                             % (job['id'], field))
        if not isinstance(cp.get('boundary'), str) \
                or 'out of scope' not in cp['boundary']:
            probs.append('%s claim_proof boundary states no out of scope'
                         % job['id'])
        for mod in job.get('modules', []):
            if mod in seen:
                probs.append('module %s assigned twice (%s, %s)'
                             % (mod, seen[mod], job['id']))
            seen[mod] = job['id']
    for mod in sorted(set(live_modules) - set(seen)):
        probs.append('module %s with live problems unassigned' % mod)
    for mod in sorted(set(seen) - set(live_modules)):
        probs.append('module %s assigned but has no live problems' % mod)
    probes = [p for job in plan for p in job.get('probes', [])]
    if sorted(probes) != sorted(live_probes_missing):
        probs.append('PROBES rows assigned %s != live missing %s'
                     % (sorted(probes), sorted(live_probes_missing)))
    ids = [job['id'] for job in plan]
    if len(ids) != len(set(ids)):
        probs.append('duplicate sub-job ids')
    for job in plan:
        for dep in job.get('depends_on', []):
            if dep != 'LOCK-U3' and dep not in ids:
                probs.append('%s depends on unknown %s' % (job['id'], dep))
    if remainder['est_min'] > ATOMIC_MAX:
        probs.append('remainder est_min over atomic max')
    if sorted(remainder['depends_on']) != sorted(ids):
        probs.append('remainder does not depend on every sub-job')
    cases = OWNED_CASES if cases is None else cases
    if not isinstance(cases, list):
        probs.append('owned cases %r is not a list' % (cases,))
        cases = []
    names = []
    for entry in cases:
        if not isinstance(entry, dict) \
                or not isinstance(entry.get('case'), str) \
                or not entry['case']:
            probs.append('owned case entry %r has no case name' % (entry,))
            continue
        name = entry['case']
        names.append(name)
        owners = entry.get('owners')
        if not isinstance(owners, list) or not owners:
            probs.append('owned FAIL case %s unassigned: no owning '
                         'sub-job' % name)
            continue
        for owner in owners:
            if owner not in ids:
                probs.append('owned FAIL case %s owner %r is not a '
                             'sub-job in the plan' % (name, owner))
    for name in REQUIRED_CASES:
        if name not in names:
            probs.append('owned FAIL case %s unassigned: missing from '
                         'the plan census' % name)
    if len(names) != len(set(names)):
        probs.append('owned FAIL case named twice')
    return probs


def live_census():
    import collections
    import preflight_build as P
    _sites, probs = P.enum_consumption()
    per_module = collections.Counter(p.split(':')[0] for p in probs)
    probes_missing = sorted(set(P.FAILURE_MODES) - set(P.PROBES))
    return probs, per_module, probes_missing


if __name__ == '__main__':
    probs, per_module, probes_missing = live_census()
    print('live enum problems', len(probs))
    for mod in sorted(per_module):
        print('module', mod, per_module[mod])
    print('live modules', len(per_module))
    print('probes missing', len(probes_missing), probes_missing)
    assigned = sum(per_module[m] for job in PLAN for m in job['modules'])
    print('problems assigned', assigned)
    print('sub-jobs', len(PLAN))
    for job in PLAN:
        print('sub-job', job['id'], 'est', job['est_min'],
              'modules', len(job['modules']),
              'problems', sum(per_module[m] for m in job['modules']))
    print('remainder', REMAINDER['id'], 'est', REMAINDER['est_min'])
    print('owned FAIL cases', len(OWNED_CASES))
    for entry in OWNED_CASES:
        print('owned case', entry['case'], 'owners', len(entry['owners']),
              entry['owners'])
    print('owned cases assigned',
          sum(1 for e in OWNED_CASES if e['owners']))
    import preflight_build as P
    layers, layer_probs = P.layer_enumeration()
    print('live layers', len(layers), 'layer problems', len(layer_probs))
    print('live FAILURE_MODES rows', len(P.FAILURE_MODES),
          'live PROBES rows', len(P.PROBES))
    print('selftest hard-coded layer count', 12)
    print('original est', 60)
    bad = check(PLAN, REMAINDER, per_module, probes_missing)
    print('plan check', 'PASS' if not bad else 'FAIL %s' % bad)
    # Known-bad plants: each must refuse by name.
    plants = []
    p = copy.deepcopy(PLAN); p[0]['est_min'] = 45
    plants.append(('over-atomic sub-job', p, REMAINDER))
    p = copy.deepcopy(PLAN); p[0]['modules'] = []
    plants.append(('unassigned module', p, REMAINDER))
    p = copy.deepcopy(PLAN); p[1]['modules'].append('grid_asset.py')
    plants.append(('module assigned twice', p, REMAINDER))
    p = copy.deepcopy(PLAN); del p[2]['claim_proof']['boundary']
    plants.append(('missing claim_proof boundary', p, REMAINDER))
    p = copy.deepcopy(PLAN); p[-1]['probes'] = ['L2c_arrows']
    plants.append(('missing PROBES row', p, REMAINDER))
    r = copy.deepcopy(REMAINDER); r['depends_on'] = r['depends_on'][:-1]
    plants.append(('remainder missing a dependency', PLAN, r))
    case_plants = []
    c = copy.deepcopy(OWNED_CASES); c[-1]['owners'] = []
    case_plants.append(('layer case unassigned', c))
    c = copy.deepcopy(OWNED_CASES)[:-1]
    case_plants.append(('layer case dropped from census', c))
    c = copy.deepcopy(OWNED_CASES); c[-1]['owners'] = ['NO-SUCH-JOB']
    case_plants.append(('layer case owner outside plan', c))
    c = copy.deepcopy(OWNED_CASES); c.append(dict(c[-1]))
    case_plants.append(('owned case named twice', c))
    p = copy.deepcopy(PLAN); p[0]['est_min'] = True
    plants.append(('bool est_min', p, REMAINDER))
    p = copy.deepcopy(PLAN); p[0]['est_min'] = -5
    plants.append(('negative est_min', p, REMAINDER))
    p = copy.deepcopy(PLAN); p[0]['claim_proof']['boundary'] = 12
    plants.append(('non-string boundary', p, REMAINDER))
    for name, plan, rem in plants:
        got = check(plan, rem, per_module, probes_missing)
        print('known-bad', name, 'refused' if got else 'ACCEPTED', got)
    for name, cases in case_plants:
        got = check(PLAN, REMAINDER, per_module, probes_missing, cases)
        print('known-bad', name, 'refused' if got else 'ACCEPTED', got)
    ok = not bad and all(check(pl, rm, per_module, probes_missing)
                         for _n, pl, rm in plants) and all(
        check(PLAN, REMAINDER, per_module, probes_missing, cs)
        for _n, cs in case_plants)
    print('overall', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)
