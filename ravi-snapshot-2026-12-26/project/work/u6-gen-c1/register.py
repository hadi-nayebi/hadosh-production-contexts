import sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb, datetime
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).isoformat(timespec='seconds')
EXEMPT = [{'token': t, 'reason': r} for t, r in [
    ('26', 'date'), ('2026', 'date'), ('unit6-build/dump-gen/gen', 'path'),
    ('3rd', 'draft step standard'), ('40%', 'draft percent standard'),
    ('1800', 'flock timeout seconds in command'), ('arc-0..3', 'object name range'),
    ('23', 'selftest count in build log prose'), ('rig.mf9', 'spec field name'),
    ('4.498', 'worst matrix rounded from compare log'), ('3.5e-04', 'colour error rounded'),
    ('1e-04', 'compare tolerance constant'), ('f102/120/141', 'frame list from compare log')]]
def fn(d):
    for j in d['jobs']:
        if j['id'] == 'U6-GEN-C1':
            j['status'] = 'code-done'
            j['outputs'] = ['unit6-build/gen/u6-gen-c1.blend', 'unit6-build/dump-gen/gen.json',
              'work/u6-gen-c1/README.md', 'work/u6-gen-c1/compare-proof.json',
              'draft/u6/c01/manifest.json', '~/workspace/your_files/unit6-c1/Unit-06-C1-draft.mp4',
              '~/workspace/your_files/unit6-c1/Unit-06-C1-still-f0359.png', '~/workspace/your_files/unit6-c1/CHUNK-NOTES.md']
            j['evidence'] = 'work/u6-gen-c1/README.md + summary.log build-dump6.log compare.log story.log screen-floors.log draft2.log assemble.log'
            j['note'] = ('As-is C1 built+dumped+drafted. Compare FAIL 173 (undeclared kit-arrow/grid replacements, drum/label colour); '
              'story PASS; screen floors cannot judge (unclassified U6 names); no draft/u6 table so no film_gate record/deliver. '
              'Verify skips listed in README. Lock wait 76min behind U5 as-is.')
            j['code_done'] = {
             'derived': [
              {'claim': 'compare verdict FAIL fails 173', 'source': 'work/u6-gen-c1/compare-proof.json failures', 'basis': 'GEN 1-702 vs v5g retime-mapped', 'cwd': 'PROJ', 'command': 'python3 work/u6-gen-c1/summary.py', 'log': 'work/u6-gen-c1/summary.log'},
              {'claim': 'draft frames 234', 'source': 'draft/u6/c01 f_*.png', 'basis': 'every 3rd frame 1-702', 'cwd': 'PROJ', 'command': 'python3 work/u6-gen-c1/summary.py', 'log': 'work/u6-gen-c1/summary.log'},
              {'claim': 'build_s 93 dump_s 39 draft_render_s 448', 'source': 'work/u6-gen-c1/build-dump6.log draft2.log stage epochs', 'basis': 'lock-acquired to stage end', 'cwd': 'PROJ', 'command': 'python3 work/u6-gen-c1/summary.py', 'log': 'work/u6-gen-c1/summary.log'},
              {'claim': 'asis_skips 3 camera_bad_frames 9 in_c1 0', 'source': 'work/u6-gen-c1/build-dump6.log ASIS lines', 'basis': 'builder verify whole unit, C1 subset', 'cwd': 'PROJ', 'command': 'python3 work/u6-gen-c1/summary.py', 'log': 'work/u6-gen-c1/summary.log'}],
             'hostile': [
              {'shape': 'unclassified screen-floor candidate names', 'result': 'refused by name: cannot judge rc 2, names listed in work/u6-gen-c1/screen-floors.log'},
              {'shape': 'draft manifest missing', 'result': 'refused by name: draft bind REFUSED manifest missing (draft.log), prep via draft_core.prep_chunk then rendered'},
              {'shape': 'builder verify camera/hide/arrows assertions', 'result': 'refused by name in plain build (build-dump.log); as-is wrapper records+skips, listed in README'}]}
            j['prose_count_evidence'] = {'files': [{'path': 'work/u6-gen-c1/README.md', 'cwd': 'PROJ',
              'logs': ['work/u6-gen-c1/summary.log', 'work/u6-gen-c1/compare.log', 'work/u6-gen-c1/story.log', 'work/u6-gen-c1/build-dump6.log', 'work/u6-gen-c1/draft2.log', 'work/u6-gen-c1/assemble.log', 'work/u6-gen-c1/screen-floors.log'],
              'exempt': EXEMPT}]}
            j['census_evidence'] = {'censuses': [{'claim': 'story-order census of GEN dump keys', 'source': 'unit6-build/dump-gen/gen.json keys', 'source_count': 562, 'judged_count': 562, 'named_unjudged_count': 0, 'unjudged_reasons': [], 'cwd': 'PROJ', 'command': 'python3 work/u6-gen-c1/story_check.py', 'log': 'work/u6-gen-c1/story.log'}]}
    if not any(j['id'] == 'REV-U6-GEN-C1' for j in d['jobs']):
        d['jobs'].append({
         'id': 'REV-U6-GEN-C1', 'type': 'review', 'kind': 'video', 'unit': ['U6'], 'status': 'scheduled',
         'title': 'Review Unit 6 GEN C1 as-is build, compare faults, draft',
         'task': ('Review U6-GEN-C1: unit6-build/gen/u6-gen-c1.blend + dump-gen 1-702, compare_u6 FAIL 173 '
           '(work/u6-gen-c1/compare-proof.json), as-is verify skips (camera C3, hide listing, arrows verify 24), '
           'story PASS, screen floors cannot-judge, draft your_files/unit6-c1/. Must-fix/archive, right way or shortcut; '
           'name owners for undeclared replacements, screen-floors patterns, draft/u6 table+pin.'),
         'est_min': 20, 'created': now, 'request': 'H205', 'film_consumer': 'Unit 6 GEN C1 draft for Hadi',
         'skills': ['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
         'depends_on': ['U6-GEN-C1'], 'reviews': ['U6-GEN-C1'],
         'claim_proof': {'scope': 'single', 'boundary': 'Unit 6 C1 only; out of scope C2-C4 builds and kit edits',
           'reference': 'work/u6-gen-c1/README.md; v5g dump unit6-build/dump/v5g',
           'known_bad': 'undeclared replacement clearing compare; verify skip hiding C1 fault; draft from stale blend',
           'live_shape': 'GEN 1-702, compare FAIL 173, draft 234 frames'}})
jobsdb.update(fn)
print('ok', now)
