import sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb

def fn(d):
    if not any(j.get('id') == 'REV-U6-FILM-GATE-TABLE' for j in d['jobs']):
        d['jobs'].append({
            'id': 'REV-U6-FILM-GATE-TABLE', 'type': 'review', 'unit': ['U6'],
            'kind': 'video', 'lane': 'video', 'status': 'scheduled',
            'est_min': 10, 'created_at': '2026-12-26T23:01:00-05:00',
            'depends_on': ['U6-FILM-GATE-TABLE'],
            'reviews': ['U6-FILM-GATE-TABLE'],
            'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
                       '~/workspace/custom-skills/section_zero_standards/SKILL.md',
                       '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md'],
            'title': 'Review Unit 6 film-gate table + compare pin preparation',
            'task': ('Fresh review of U6-FILM-GATE-TABLE: draft/u6/chunks.json GEN ranges/beats vs '
                     'work/u6-gen-inputs, draft/u6/compare.json pin shape/SHAs/traced inputs vs u3 pin, '
                     'no PASS recorded, film_gate refusal claims and pending-record commands in '
                     'work/u6-film-gate-table/README.md. Must-fix/archive triage.'),
            'claim_proof': {
                'scope': 'single',
                'boundary': 'draft/u6 table+pin and work/u6-film-gate-table evidence; out of scope redraw, interface fix, recording',
                'reference': 'draft/u3+u4 tables/pins, draft/film_gate.py loaders, work/u6-gen-inputs/chunks.json',
                'known_bad': 'stale pin, invented field, PASS recorded on FAIL compare, unowned pending record',
                'live_shape': 'independent rerun validate.py/probe.py + read_pin refusal; verdict must-fix/archive'}})
    for j in d['jobs']:
        if j.get('id') == 'U6-FILM-GATE-TABLE':
            if 'RECORD PENDING' not in j['task']:
                j['task'] = j['task'] + (' | code-done Dec 26 2026 table+pin preparation ONLY: '
                    'draft/u6/chunks.json (GEN 2323, c01 1-702 c02 703-1319 c03 1320-1835 c04 1836-2323) + '
                    'draft/u6/compare.json pin (compare_u6.py SHA, dump-gen/gen, dump/v5g ref, traced inputs); '
                    'validate_chunks/unit_frames/inputs/seal PASS in work/u6-film-gate-table/validate.log. '
                    'RECORD PENDING redraw: compare on current dump FAILs 3 (houseboat colour x2, Mean head origin), '
                    'no PASS recorded, no film-checks.json. film_gate record REFUSES today (read_pin compare_gen_* name; '
                    'separate ref folder; proof lacks n_fails/frames) - owner needed, proposed U6-FILMGATE-COMPARE-INTERFACE '
                    'for Ravi to register; exact re-pin/record commands in work/u6-film-gate-table/README.md.')
            j['status'] = 'code-done'
            j['code_done'] = {
                'derived': [
                    {'claim': 'frames 2323 c01 1-702 c02 703-1319 c03 1320-1835 c04 1836-2323',
                     'source': 'work/u6-gen-inputs/chunks.json gen ranges+beats',
                     'basis': 'GEN basis whole unit', 'cwd': 'PROJ',
                     'command': 'python3 work/u6-film-gate-table/build_table.py',
                     'log': 'work/u6-film-gate-table/build.log'},
                    {'claim': 'compare verdict FAIL failures 3 frame_range [1, 702]',
                     'source': 'unit6-build/dump-gen/gen.* vs unit6-build/dump/v5g.* via compare_u6.py proof',
                     'basis': 'current pre-redraw GEN dump c01', 'cwd': 'PROJ',
                     'command': 'python3 work/u6-film-gate-table/build_table.py',
                     'log': 'work/u6-film-gate-table/build.log'},
                    {'claim': 'traced inputs 5 ref files 5',
                     'source': 'draft/trace_open.py trace of compare_u6.py run',
                     'basis': 'project files read, pin_compare classification', 'cwd': 'PROJ',
                     'command': 'python3 work/u6-film-gate-table/build_table.py',
                     'log': 'work/u6-film-gate-table/build.log'},
                    {'claim': 'unit_frames 2323 validate bad 0',
                     'source': 'draft/u6/chunks.json + draft/u6/compare.json via draft_core/film_gate loaders',
                     'basis': 'live table+pin on disk', 'cwd': 'PROJ',
                     'command': 'python3 work/u6-film-gate-table/validate.py',
                     'log': 'work/u6-film-gate-table/validate.log'}],
                'hostile': [
                    {'shape': 'chunk gap/overlap in table copy', 'result': 'refused by name: validate_chunks starts-at/expected problems (probe.log)'},
                    {'shape': 'missing last chunk / short frames / bad beat / unknown key', 'result': 'refused by name: validate_chunks problems (probe.log)'},
                    {'shape': 'film_gate record with current pin', 'result': 'refused by name: compare pin script is not compare_gen_*.py (record-attempt.log)'}]}
            j['prose_count_evidence'] = {'files': [{
                'path': 'work/u6-film-gate-table/README.md', 'cwd': 'PROJ',
                'logs': ['work/u6-film-gate-table/build.log',
                         'work/u6-film-gate-table/validate.log',
                         'work/u6-film-gate-table/probe.log',
                         'work/u6-film-gate-table/record-attempt.log',
                         'work/u6-film-gate-table/pin-compare-attempt.log'],
                'exempt': [{'token': 'unit6-build/dump/v5g', 'reason': 'reference dump path prefix, not a count'},
                           {'token': 'unit6-build/dump-gen/gen', 'reason': 'GEN dump path prefix, not a count'},
                           {'token': 'compare_u6', 'reason': 'script name, not a count'}]}]}
            j['census_evidence'] = {'censuses': [{
                'source': 'every project file compare_u6.py read in traced run, pin_compare classification',
                'source_count': 5, 'judged_count': 5, 'named_unjudged_count': 0,
                'unjudged_reasons': [], 'cwd': 'PROJ',
                'command': 'python3 work/u6-film-gate-table/build_table.py',
                'log': 'work/u6-film-gate-table/build.log'}]}
            return
    raise SystemExit('job not found')

jobsdb.update(fn)
print('updated code-done + REV-U6-FILM-GATE-TABLE scheduled')
