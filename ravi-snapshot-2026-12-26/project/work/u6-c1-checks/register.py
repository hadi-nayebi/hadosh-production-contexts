"""Mark U6-SCREEN-FLOORS-CLASSIFY + U6-STORY-CHECK-FIX code-done (H205).
Run from OPS: python3 /home/hatch/workspace/projects/section-zero-blender/work/u6-c1-checks/register.py"""
import sys

sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb  # noqa: E402

LOGS = ['work/u6-c1-checks/census.log', 'work/u6-c1-checks/summary.log',
        'work/u6-c1-checks/story.log', 'work/u6-c1-checks/story-plant.log',
        'work/u6-c1-checks/test-screen-floors.log', 'work/u6-c1-checks/minutes.log']
PROSE = {'files': [{'path': 'work/u6-c1-checks/README.md', 'cwd': 'PROJ', 'logs': LOGS,
                    'exempt': [{'token': '6', 'reason': 'unit/must-fix number, not a derived count'},
                               {'token': 'work/u6-c1-checks/screen-floors',
                                'reason': 'path identifier, not a count'},
                               {'token': 'unit6-build/dump-gen',
                                'reason': 'path identifier, not a count'},
                               {'token': '1e-3', 'reason': 'drawn-scale standard constant'},
                               {'token': 'compare_u6', 'reason': 'module identifier, not a count'}]}]}

FLOORS = {
    'status': 'code-done',
    'evidence': 'work/u6-c1-checks/README.md census.log summary.log test-screen-floors.log '
                'screen-floors/report-gate-gen-0001-0702.json; census FAIL judged rc1 '
                '(10 real violations), no longer rc2 cannot-judge; 4 min',
    'code_done': {
        'derived': [
            {'claim': '65 elements 29 judged 143 excluded 10 problems',
             'source': 'work/u6-c1-checks/screen-floors/report-gate-gen-0001-0702.json stats+excluded',
             'basis': 'every-frame census GEN dump 1-702, gate mode',
             'cwd': 'PROJ', 'command': 'python3 work/u6-c1-checks/summary.py',
             'log': 'work/u6-c1-checks/summary.log'},
            {'claim': '28 heads in table 14 heads judged 15 lines judged',
             'source': 'same report stats by kind and frames_judged',
             'basis': 'GEN dump 1-702 every frame',
             'cwd': 'PROJ', 'command': 'python3 work/u6-c1-checks/summary.py',
             'log': 'work/u6-c1-checks/summary.log'},
        ],
        'hostile': [
            {'shape': 'planted unclassified candidate name Headline | x',
             'result': 'refused by name: scope FloorError naming Headline | x (test-screen-floors.log)'},
            {'shape': 'near-miss names Arc | other, galleon | line, Mean tip edge',
             'result': 'refused by name: classify None, unclassified in scope (test-screen-floors.log)'},
            {'shape': 'GN screen-dash geometry with no position layer (Axis dash)',
             'result': 'refused by name: GeomError naming the object, gate rc2 (census-axisdash-crash.log)'},
        ],
    },
    'prose_count_evidence': PROSE,
    'census_evidence': {'censuses': [{
        'source': 'every MESH/CURVE candidate scope() finds in GEN dump unit6-build/dump-gen/gen '
                  '(broad scan or curve type); keyword patterns only classify',
        'source_count': 208, 'judged_count': 65, 'named_unjudged_count': 143,
        'unjudged_reasons': ['excluded with stated reason per candidate in report excluded map: '
                             'house/boat drawing line-art, GN screen-dash axis/z-ruler lines '
                             'width driver-floored, camera rig rail'],
        'command': 'python3 work/u6-c1-checks/summary.py', 'cwd': 'PROJ',
        'log': 'work/u6-c1-checks/summary.log'}]},
}

STORY = {
    'status': 'code-done',
    'evidence': 'work/u6-c1-checks/README.md story.log story-plant.log; STORY PASS, '
                'removed declarations 175, violations none; 1 min incremental',
    'code_done': {
        'derived': [
            {'claim': 'removed declarations found 175 violations [] keys 562 drawn-in-C1 keys 199',
             'source': 'unit6-build/spec/intended-differences.json entries + GEN dump gen.json keys',
             'basis': 'C1 GEN dump frames 1-702, drawn = presence and scale above threshold',
             'cwd': 'PROJ', 'command': 'python3 work/u6-gen-c1/story_check.py',
             'log': 'work/u6-c1-checks/story.log'},
        ],
        'hostile': [
            {'shape': 'removed object drawn in GEN, all three kind spellings',
             'result': 'refused by name: STORY FAIL naming Head | canoe rc1 (story-plant.log)'},
            {'shape': 'unknown kind spelling removed',
             'result': 'refused by name: kind not in vocabulary rc2 (story-plant.log)'},
            {'shape': 'malformed span_gen string',
             'result': 'refused by name: entry malformed rc2 (story-plant.log)'},
        ],
    },
    'prose_count_evidence': PROSE,
    'census_evidence': {'censuses': [{
        'source': 'every key in GEN dump unit6-build/dump-gen/gen judged for story absence '
                  'and removed-drawn',
        'source_count': 562, 'judged_count': 562, 'named_unjudged_count': 0,
        'unjudged_reasons': [],
        'command': 'python3 work/u6-gen-c1/story_check.py', 'cwd': 'PROJ',
        'log': 'work/u6-c1-checks/story.log'}]},
}


def fn(d):
    by = {j['id']: j for j in d['jobs']}
    by['U6-SCREEN-FLOORS-CLASSIFY'].update(FLOORS)
    by['U6-STORY-CHECK-FIX'].update(STORY)


jobsdb.update(fn)
print('registered code-done: U6-SCREEN-FLOORS-CLASSIFY U6-STORY-CHECK-FIX')
