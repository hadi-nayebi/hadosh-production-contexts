import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
rev = {
 'id': 'REV-U4-CUSTOM-PROPS-AUDIT', 'kind': 'video', 'type': 'review',
 'unit': ['U4'], 'request': 'H199', 'status': 'scheduled', 'est_min': 6,
 'created': now, 'depends_on': ['U4-CUSTOM-PROPS-AUDIT'],
 'reviews': ['U4-CUSTOM-PROPS-AUDIT'],
 'skills': ['~/workspace/custom-skills/worker_review/SKILL.md',
            '~/workspace/custom-skills/worker_research/SKILL.md',
            '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 'task': ("Review U4-CUSTOM-PROPS-AUDIT against its task/claim_proof and evidence "
  "work/u4-custom-props-audit/ (README, audit.py, known-bad.log, run.log, "
  "rerun.log, props.csv): known-bad NaN/bool/nested/blank-key/duplicate/"
  "unknown-owner plants through classify+judge, Unit 3 reference source 985 "
  "judged 985 named_unjudged 0 difference 0, census source 743 judged 743 "
  "named_unjudged 0 difference 0, PASS 737 PASS-OPAQUE 6, owners 636 of "
  "1376 objects, extractor str/truncate/private-key limits verified in "
  "dump_build.py, decisions landed in U4-GEN-INPUTS. Verdict right way or "
  "shortcut, must-fix/archive; record spelling_shape_evidence on close. "
  "Read-only, no Blender/spec/pins/delivery."),
 'claim_proof': {'scope': 'single',
  'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery',
  'reference': 'locked Unit 3 source custom props source 985 judged 985 named_unjudged 0 difference 0',
  'known_bad': 'planted NaN/bool/nested value, blank/duplicate key, unknown owner refused by name',
  'live_shape': 'census source 743 judged 743 named_unjudged 0 difference 0'}}
consumer = (" Consumer requirement from U4-CUSTOM-PROPS-AUDIT (Dec 26, evidence "
 "work/u4-custom-props-audit/README.md + props.csv 743 rows, known-bad plants "
 "33 bad 0, Unit 3 reference source 985 judged 985 named_unjudged 0 "
 "difference 0): census source 743 judged 743 named_unjudged 0 difference 0, "
 "verdicts PASS 737 PASS-OPAQUE 6, shapes INT 648 BOOL 51 TEXT 25 FLOAT 12 "
 "ARRAY-REPR 5 IDPROP-REPR 1 JSON 1, distinct_keys 23, objects 1376 "
 "owners_with_props 636 owners_empty 740 scene_props 6, lesson=628 "
 "background=48 arrow_upgraded=20, extractor records scene str[:200] and "
 "object str[:120] only, underscore-private and object cycles keys skipped, "
 "no other owner family recorded. Decide before spec fill: (1) GEN custom "
 "props declared by owner+key+value with real types or dropped by name, none "
 "inherited silently, check reads built scene re-proving zero NONFINITE/"
 "FAIL-KEY/DUPLICATE-KEY/UNKNOWN-OWNER; (2) lesson bookkeeping declared per "
 "owner family or dropped by name, never decides visibility/timing; (3) hop "
 "family and background/photo_surface declared typed if builder reads them, "
 "dropped by name if not, contact_frames contents from spec never dump repr; "
 "(4) scene unit/lead_frames/preceding frames/retime/c8_key_pull_done "
 "declared or dropped by name, cycles repr never carries; (5) props on "
 "unrecorded owner families (materials/meshes/collections/world/actions) "
 "and private/object-cycles props declared zero or each by owner+key.")
def f(dd):
    if not any(j['id'] == 'REV-U4-CUSTOM-PROPS-AUDIT' for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-CUSTOM-PROPS-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 33 bad 0 NONFINITE FAIL-KEY DUPLICATE-KEY UNKNOWN-OWNER FAIL-UNRECORDED-KEY FAIL-TRUNC PASS-OPAQUE PASS; reference_u3_source source 985 judged 985 named_unjudged 0 difference 0 PASS 979 PASS-OPAQUE 6',
               'source': 'unit3-build/dump/dump-v9.json + synthetic plants',
               'basis': 'classify+judge same code path as live', 'cwd': 'PROJ',
               'command': 'python3 work/u4-custom-props-audit/audit.py --known-bad',
               'log': 'work/u4-custom-props-audit/known-bad.log'},
              {'claim': 'u4 source 743 judged 743 named_unjudged 0 difference 0; verdicts PASS 737 PASS-OPAQUE 6; shapes INT 648 BOOL 51 TEXT 25 FLOAT 12 ARRAY-REPR 5 IDPROP-REPR 1 JSON 1; distinct_keys 23 distinct_kv 39; objects 1376 owners_with_props 636 owners_empty 740 scene_props 6; lesson=628 background=48 arrow_upgraded=20; synonym_keys 11 count_outside 0; opaque_rows 6; props_csv_rows 743',
               'source': 'unit4-build/dump/dump-v3.json',
               'basis': 'every recorded scene/object custom prop row judged; rerun diff-empty',
               'cwd': 'PROJ',
               'command': 'python3 work/u4-custom-props-audit/audit.py',
               'log': 'work/u4-custom-props-audit/run.log'}],
              'hostile': [{'shape': 'array/group prop contents, source types, private keys and non-object owner props invisible in dump read as absent/clean',
                           'result': 'PASS-OPAQUE 6 named, extractor limits verified in dump_build.py, consumer requires built-scene read-back and declared-zero for unrecorded families'}]},
             census_evidence={'censuses': [
              {'source': 'every custom prop recorded on scene and objects in unit4-build/dump/dump-v3.json',
               'source_count': 743, 'judged_count': 743, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-custom-props-audit/audit.py',
               'cwd': 'PROJ', 'log': 'work/u4-custom-props-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-custom-props-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-custom-props-audit/known-bad.log', 'work/u4-custom-props-audit/run.log', 'work/u4-custom-props-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': '1', 'reason': 'decision number, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'}]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-CUSTOM-PROPS-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-CUSTOM-PROPS-AUDIT')
            if 'U4-CUSTOM-PROPS-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = jobsdb.read()
g = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-CUSTOM-PROPS-AUDIT' in g['task'], 'U4-CUSTOM-PROPS-AUDIT' in g['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-CUSTOM-PROPS-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-CUSTOM-PROPS-AUDIT'], 'jobs', len(d['jobs']))
