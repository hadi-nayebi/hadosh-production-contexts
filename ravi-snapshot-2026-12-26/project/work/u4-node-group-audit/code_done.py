import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {'id': 'REV-U4-NODE-GROUP-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'title': 'Review Unit 4 node-group audit',
 'status': 'scheduled', 'est_min': 6, 'created': now,
 'depends_on': ['U4-NODE-GROUP-AUDIT'], 'reviews': ['U4-NODE-GROUP-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-NODE-GROUP-AUDIT against its task/claim_proof and evidence "
  "work/u4-node-group-audit/ (README, audit.py, known-bad.log, run.log, "
  "rerun.log, node-group.csv): known-bad duplicate/blank/NaN-users/unknown-tree/"
  "unknown-family/malformed-lib plants through classify+judge, census source "
  "3222 judged 3222 named_unjudged 0 difference 0, PASS-LOCAL 3222 LINKED 0 "
  "OVERRIDE 0 libraries 0 node_groups 0, group refs 0 nodes_modifiers 0, "
  "Unit 3 reference source 3711 PASS-LOCAL 3711, decisions landed in "
  "U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record "
  "spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source through same judge, PASS-LOCAL 3711 of 3711',
  'known_bad': 'planted duplicate, blank, NaN-users, unknown-tree, unknown-family and malformed-lib records refused by name',
  'live_shape': 'census source 3222 judged 3222 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-NODE-GROUP-AUDIT (Dec 26, evidence "
 "work/u4-node-group-audit/README.md + node-group.csv 3222 rows, known-bad "
 "plants 45 bad 0, Unit 3 reference source 3711 PASS-LOCAL 3711): census "
 "source 3222 judged 3222 named_unjudged 0 difference 0, PASS-LOCAL 3222 "
 "LINKED 0 OVERRIDE 0 UNRECORDED 0, libraries 0 node_groups 0, "
 "material/world/compositor group refs 0, nodes_modifiers 0, "
 "collection_instances 0, action_lib_local 344, fonts/texts/scene carry no "
 "lib field, extractor CompositorNodeGroup and GeometryNodeGroup reads 0. "
 "Decide before spec fill: "
 "(1) GEN node groups declared by name and bl_idname with lib and users, or "
 "zero by declaration; GEN check reads bpy.data.node_groups from the built "
 "scene re-proving zero NONFINITE/UNKNOWN-TREE/FAIL-RANGE/UNRECORDED, and "
 "every group reference (shader, compositor, geometry modifier) names a "
 "declared group; (2) GEN libraries declared by name and filepath, every "
 "linked datablock declared by family and name with its library, shared "
 "assets linked from the versioned kit library per standards rather than "
 "copied, or zero libraries by declaration with every record local "
 "re-proved in the built scene; (3) GEN overrides declared by family and "
 "name with reference target, or zero by declaration; an undeclared LINKED "
 "or OVERRIDE record refused by name.")
def f(dd):
    if not any(j['id'] == 'REV-U4-NODE-GROUP-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-NODE-GROUP-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 45 bad 0 NONFINITE UNKNOWN-FAMILY UNKNOWN-TREE FAIL-RANGE UNRECORDED LINKED OVERRIDE PASS-LOCAL',
               'source': 'synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-NODE-GROUP-AUDIT -- nice -n 15 python3 work/u4-node-group-audit/audit.py --known-bad',
               'log': 'work/u4-node-group-audit/known-bad.log'},
              {'claim': 'source 3222 judged 3222 named_unjudged 0 difference 0; PASS-LOCAL 3222; LINKED 0; OVERRIDE 0; libraries 0; node_groups 0; material_group_refs 0; nodes_modifiers 0; collection_instances 0; action_lib_local 344; count_outside 48; reference_u3_source source 3711 PASS-LOCAL 3711; node_group_csv_rows 3222',
               'source': 'unit4-build/dump/dump-v3.json + geom-v3.json + sdna-v3.json + extras-v3.json + unit3-build/dump/dump-v9.json',
               'basis': 'every lib-bearing record judged; rerun diff-empty, CSV byte-identical',
               'cwd': 'PROJ', 'command': 'render-slot/cpulock --job U4-NODE-GROUP-AUDIT -- nice -n 15 python3 work/u4-node-group-audit/audit.py --u4',
               'log': 'work/u4-node-group-audit/run.log'}],
              'hostile': [{'shape': 'linked or overridden datablock, or an undeclared node group, carried silently into GEN as a local copy; compositor/geometry group reference invisible to the shader-group scan read as clean',
                           'result': 'plants LINKED/OVERRIDE/UNKNOWN-TREE/UNKNOWN-FAMILY/NONFINITE by name; live census PASS-LOCAL 3222 LINKED 0 OVERRIDE 0 libraries 0 node_groups 0 difference 0, group-ref and modifier channels 0, blind spots named with GEN built-scene read-back decisions'}]},
             census_evidence={'censuses': [
              {'source': 'every lib-bearing record in unit4-build/dump/dump-v3.json, synonym census across dump/geom/sdna/extras',
               'source_count': 3222, 'judged_count': 3222, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-node-group-audit/audit.py --u4', 'cwd': 'PROJ',
               'log': 'work/u4-node-group-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-node-group-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-node-group-audit/known-bad.log', 'work/u4-node-group-audit/run.log',
                       'work/u4-node-group-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-NODE-GROUP-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-NODE-GROUP-AUDIT')
            if 'U4-NODE-GROUP-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-NODE-GROUP-AUDIT' in j['task'],
      'U4-NODE-GROUP-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-NODE-GROUP-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-NODE-GROUP-AUDIT'],
      'jobs', len(d['jobs']))
