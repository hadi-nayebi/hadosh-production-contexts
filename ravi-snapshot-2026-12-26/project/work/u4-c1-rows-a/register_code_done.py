"""One jobsdb batch: U4-C1-ROWS-A code-done with evidence, fresh REV-U4-C1-ROWS-A, rule-13 owner task updates."""
import os, sys, subprocess
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS)
import jobsdb

now = subprocess.check_output(['date', '-Iseconds'], env={'TZ': 'America/New_York'}).decode().strip()
W = 'work/u4-c1-rows-a'
CHK = 'python3 work/u4-c1-rows-a/check_rows_a.py'
derived = [
    dict(claim='ROWS-A LIVE PASS 6/6 rows fail-v3-pass-fill', source='check_rows_a.py live: current spec vs spec+spec-rows-A-fill.json',
         basis='rows OG-4 OG-6 NE-7 BC-1 BC-2 NE-2, C1', cwd='PROJ', command=CHK, log=W + '/check-live.log'),
    dict(claim='ROWS-A PROBES PASS 18/18 caught', source='check_rows_a.py --probes mutants + hostile fills',
         basis='10 mutants + 8 hostile inputs', cwd='PROJ', command=CHK + ' --probes', log=W + '/check-probes.log'),
    dict(claim='OG6 k 0.459 worst safe-margin px 0.21', source='build_rows_a.py OG-6 bisection on v3 dump poses of Suspended XY',
         basis='38 speed-grid lines, every v3 plane pose f76-680, 5% graphics-safe, held camera', cwd='PROJ',
         command='python3 work/u4-c1-rows-a/build_rows_a.py', log=W + '/build.log'),
    dict(claim='OG6 v3 k=1 worst safe-margin px -408.1', source='build_rows_a.py OG-6 margin at v3 size',
         basis='same population', cwd='PROJ', command='python3 work/u4-c1-rows-a/build_rows_a.py', log=W + '/build.log'),
    dict(claim='glow peak f228 -> f189 (word f185 + 4), shift -39; f470 -> f447 (word f443 + 4), shift -23',
         source='build_rows_a.py OG-4 from spec look.json Passing light 153/452 + word_frames', basis='pulse 1 B037 speed, pulse 2 B038 Speed',
         cwd='PROJ', command='python3 work/u4-c1-rows-a/build_rows_a.py', log=W + '/build.log'),
    dict(claim='WORDFRAMES speedboat 216 houseboat 277 B038_onset 338 B039_onset 535 speed1 185 speed2 443',
         source='rows_a_lib.word_frames: u4.json words mapped by take onsets of unit1-final/work/snd/04 takes + audio/u4-gen.json starts',
         basis='B036-B039', cwd='PROJ', command='python3 work/u4-c1-rows-a/build_rows_a.py', log=W + '/build.log'),
    dict(claim='TRANSITION frames 20 PEAK_AFTER_WORD 4', source='build_rows_a.py constants (Unit 3 GEN ramps; kit origin_grid)',
         basis='constants', cwd='PROJ', command='python3 work/u4-c1-rows-a/build_rows_a.py', log=W + '/build.log'),
    dict(claim='NE2 pin z static 0.03500000014901161', source='unit3-build/spec/anim.json static pin z == v3 f1 key',
         basis='Map pin | speedboat location[2]', cwd='PROJ', command='python3 work/u4-c1-rows-a/build_rows_a.py', log=W + '/build.log'),
    dict(claim='ROWS 512', source='spec-rows-A-fill.json rows', basis='all rows', cwd='PROJ',
         command='python3 work/u4-c1-rows-a/build_rows_a.py', log=W + '/build.log'),
    dict(claim='CONSUMER PROOF PASS', source='merge_spec_u4.apply_rows_a in memory == check applier; rows pass on merged dicts',
         basis='look/anim/hide/layout', cwd='PROJ', command='python3 work/u4-c1-rows-a/consumer_proof.py', log=W + '/consumer-proof.log'),
    dict(claim='IDENTICAL-GAP-LIST', source='kit/dryrun_build.py on work/u4-c1-rows-a/dryspec (spec + fill overlay) vs unit4-build/spec',
         basis='full layer gap list', cwd='PROJ', command='python3 kit/dryrun_build.py work/u4-c1-rows-a/dryspec', log=W + '/gap-diff.log'),
]
hostile = [dict(shape=s, result='refused by name: ' + r, log=W + '/check-probes.log') for s, r in (
    ('missing input', 'missing input'), ('empty file', 'malformed JSON'), ('malformed JSON', 'malformed JSON'),
    ('rows not a list', 'fill container: "rows" missing or not a list'), ('empty rows', 'fill rows empty'),
    ('row group missing', 'fill has no rows for'), ('duplicate row', 'duplicate fill row'),
    ('unhashable match', 'match values must be scalars'))]
code_done = dict(derived=derived, hostile=hostile,
                 open_items={'OG-6 dissolve': 'owner U4-KIT-GRID-AXES', 'OG-6 factor in C2 (B045 heads/depth cues, C2 camera)': 'owner U4-C2-ROWS',
                             'BC-1/BC-2 keys after f680': 'owner U4-C2-ROWS', 'sheen arrow materials absent from u4_props.blend': 'owner U4-SPEC-MERGE',
                             'B039 all-tablets brighten dropped': 'taste, Hadi on draft'},
                 dryrun='gap list identical with and without the fill (full and --range 1-680); pre-existing gaps L2c arrow materials, L4 camera, L4b hide carrier, L5 cutter glow C6')
prose = {'files': [{'path': W + '/README.md', 'cwd': 'PROJ',
                    'logs': [W + '/build.log', W + '/check-live.log', W + '/check-probes.log', W + '/consumer-proof.log', W + '/census.log', W + '/gap-diff.log'],
                    'exempt': []}]}
census = {'censuses': [{'name': 'OG-6 speed grid lines', 'source': 'every object under B037 | Suspended XY (recursive) in unit4-build/dump/dump-v3.json',
                        'source_count': 73, 'judged_count': 38, 'named_unjudged_count': 35,
                        'unjudged_reasons': ['empty (no geometry drawn)', 'not a grid line (MESH)', 'pulse ring: OG-4 (radius follows grid size factor)', 'not a grid line (CURVE)', 'later-beat label/mark (B045/B047, outside C1 rows; C2/C3 owners)'],
                        'cwd': 'PROJ', 'command': 'python3 work/u4-c1-rows-a/census.py', 'log': W + '/census.log'}]}

REV = {
    'id': 'REV-U4-C1-ROWS-A', 'type': 'review', 'unit': 'U4', 'kind': 'video', 'est_min': 6, 'status': 'scheduled', 'created': now,
    'reviews': ['U4-C1-ROWS-A'], 'depends_on': ['U4-C1-ROWS-A'],
    'skills': ['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
    'task': ('Review unit4-build/spec-rows-A-fill.json + work/u4-c1-rows-a (README, build/check/probe/consumer/census/gap-diff logs): '
             'rerun check_rows_a.py (live + --probes) and consumer_proof.py; confirm v3 FAIL / fill PASS per row; judge right-way: BC-1/NE-7 '
             'focus on the word with Unit 3 ramp length, BC-2 tablets mirror focus, OG-4 peaks word+4 kit grammar, OG-6 one grid size factor from '
             'dump poses (graphics-safe margin) incl. principal axes, NE-2 pin z static at the Unit 3 value; confirm open items are owned (OG-6 dissolve '
             'U4-KIT-GRID-AXES, C2 keys/factor U4-C2-ROWS, sheen materials U4-SPEC-MERGE) and not claimed.'),
    'claim_proof': {'scope': 'single', 'boundary': 'spec-rows-A-fill.json and work/u4-c1-rows-a only; no spec/ writes, no Blender',
                    'reference': 'GEN-INPUTS-DECISIONS rows OG-4 OG-6 NE-7 BC-1 BC-2 NE-2 + v3 dump unit4-build/dump + unit3-build/spec + take WAV onsets',
                    'known_bad': 'check_rows_a --probes: 10 mutants FAIL their row, 8 hostile fills refused by name',
                    'live_shape': 'check_rows_a.py ROWS-A LIVE PASS rc 0; consumer_proof PASS; dry-run gap list unchanged by the fill'},
}
ADD = {
    'U4-KIT-GRID-AXES': ' | Added by U4-C1-ROWS-A %s (rule 13, owner): OG-6 end-dissolve for the speed-grid prop lines (B037 | Parallel to * + Principal measure/.001, '
                        'Emission-only Speed grid | Grid.0xx materials, hard ends): kit grid fade (origin_grid fade_of_rho/width taper or shader) so lines dissolve inside '
                        'the frame; size factor 0.459 is in spec-rows-A-fill.json.' % now,
    'U4-C2-ROWS': ' | Added by U4-C1-ROWS-A %s (rule 13, owner): (a) BC-1/BC-2 boat edge/line/sheen + tablet keys after f680 are v3 keys carried unchanged '
                  'in spec-rows-A-fill.json; remap C2 focus/tablet keys to C2 word frames from the C1 end state (all context/dim). (b) OG-6 grid size factor 0.459 '
                  'is a static delta on the speed-grid lines for the whole unit: B045 axis heads/depth cues and the C2 camera must use it (or own keys).' % now,
    'U4-SPEC-MERGE': ' | Added by U4-C1-ROWS-A %s (rule 13, owner): BC-1 adds look params for the speedboat arrow sheen materials (Map | speedboat | line | sheen shaft 01..24 '
                     '+ sheen head) per arrows.json; these materials are in the existing L2c gap (arrow materials not in u4_props.blend) and must exist for L5_look.' % now,
}


def edit(d):
    jobs = d['jobs']
    J = {j['id']: j for j in jobs}
    assert 'REV-U4-C1-ROWS-A' not in J, 'review already registered'
    j = J['U4-C1-ROWS-A']
    assert j['status'] == 'running', j['status']
    j['status'] = 'code-done'; j['code_done_at'] = now; j['code_done'] = code_done
    j['prose_count_evidence'] = prose; j['census_evidence'] = census
    j['task'] = j['task'] + (' | Code-done %s: fill spec-rows-A-fill.json (512 rows) for all six rows; open items owned: OG-6 dissolve U4-KIT-GRID-AXES, '
                             'C2 keys/factor U4-C2-ROWS, sheen materials U4-SPEC-MERGE.' % now)
    for k, add in ADD.items():
        assert J[k]['status'] not in ('done', 'superseded'), (k, J[k]['status'])
        J[k]['task'] = J[k]['task'] + add
    jobs.append(REV)
    return d


jobsdb.update(edit)
print('BATCH OK', now)
