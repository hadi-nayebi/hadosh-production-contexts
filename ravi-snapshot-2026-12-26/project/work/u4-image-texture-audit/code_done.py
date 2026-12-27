import copy, json, os
os.chdir(os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import sys; sys.path.insert(0, os.getcwd())
import jobsdb
from datetime import datetime, timezone, timedelta
now = datetime.now(timezone(timedelta(hours=-5))).strftime('%Y-%m-%dT%H:%M:%S-05:00')
d = json.load(open('jobs.json'))
src = [j for j in d['jobs'] if j['id'] == 'U4-IMAGE-TEXTURE-AUDIT'][0]
rev = copy.deepcopy(src); rev['id'] = 'REV-U4-IMAGE-TEXTURE-AUDIT'; rev['type'] = 'review'
rev['status'] = 'scheduled'; rev['est_min'] = 6
for k in ('worker', 'started_at', 'finished_at', 'code_done', 'prose_count_evidence', 'census_evidence'):
    rev.pop(k, None)
rev.update(created=now, depends_on=['U4-IMAGE-TEXTURE-AUDIT'], reviews=['U4-IMAGE-TEXTURE-AUDIT'],
 skills=['~/workspace/custom-skills/worker_review/SKILL.md', '~/workspace/custom-skills/worker_research/SKILL.md', '~/workspace/custom-skills/section_zero_standards/SKILL.md'],
 task="Review U4-IMAGE-TEXTURE-AUDIT against its task/claim_proof and evidence work/u4-image-texture-audit/ (README, audit.py, known-bad.log, run.log, rerun.log, images.csv): known-bad missing-path/NaN-users/unknown-colour-space/alpha/src/packed/size/linked plants through classify+judge, Unit 3 reference source images 1 PASS 1 packed 1 and GEN photo spec declared external, census images source 1 judged 1 named_unjudged 0 PASS 1 packed 1 file_exists_false 1 colorspace_unrecorded 1 alpha_unrecorded 1, ref_sites 1 teximage_nodes 1 imageless 0 orphan_refs 0, decisions landed in U4-GEN-INPUTS. Verdict right way or shortcut, must-fix/archive; record spelling_shape_evidence on close. Read-only, no Blender/spec/pins/delivery.",
 claim_proof={'scope': 'single', 'boundary': 'read-only audit evidence vs Unit 4 dump and Unit 3 reference; out of scope: spec, Blender, pins, delivery', 'reference': 'locked Unit 3 source image packed PASS 1, GEN photo re-exposed declared external', 'known_bad': 'planted missing path, NaN users, unknown colour space or alpha, imageless TexImage node, or absent external file passing as declared GEN image state', 'live_shape': 'images 1 judged 1 PASS 1 packed 1 file_exists_false 1 ref_sites 1 orphan_refs 0'})
consumer = (" Consumer requirement from U4-IMAGE-TEXTURE-AUDIT (Dec 26, evidence work/u4-image-texture-audit/README.md + images.csv 1 row, known-bad missing-path/NaN-users/unknown-colour-space/alpha/src/packed/size/linked plants flagged through classify+judge, Unit 3 reference source images 1 PASS 1 packed 1 and GEN photo spec re-exposed declared external): census images source 1 judged 1 named_unjudged 0 difference 0, PASS 1, packed 1, zero_user 0, linked 0; the one image is the B040 full exposure photograph 1280x720 users 1 refs 1 material B040 Photograph; file_exists_false 1 (external file absent beside the blend, packed copy is the only pixels); colorspace_unrecorded 1 alpha_unrecorded 1 (extractor records neither); ref_sites 1, materials_scanned 224, teximage_nodes 1, imageless_teximage_nodes 0, orphan_refs 0. Decide before spec fill: (1) GEN images declared external/linked assets with a path that exists, or re-exposed from the GEN scene like locked Unit 3, never silently packed and never an absent path; (2) colour space and alpha mode declared per image and read back from the built scene; (3) GEN check re-proves zero FAIL-MISSING-PATH/FAIL-UNKNOWN-COLORSPACE/FAIL-UNKNOWN-ALPHA/ZERO-USER/LINKED outside declared links, TexImage nodes equal references; (4) every reference site declared, zero orphan references; (5) image size declared per use, draft and final exposures separately.")
def f(dd):
    if not any(j['id'] == rev['id'] for j in dd['jobs']):
        dd['jobs'].append(rev)
    for j in dd['jobs']:
        if j['id'] == 'U4-IMAGE-TEXTURE-AUDIT':
            j.update(status='code-done', finished_at=now,
             code_done={'derived': [
              {'claim': 'KNOWN-BAD PASS plants 29 bad 0 FAIL-MISSING-PATH NONFINITE FAIL-UNKNOWN-COLORSPACE FAIL-UNKNOWN-ALPHA UNKNOWN-SRC ZERO-USER LINKED PASS; reference_u3_source images source 1 judged 1 named_unjudged 0 difference 0 PASS 1 packed 1 ref_sites 1 materials_scanned 377 teximage_nodes 1 imageless_teximage_nodes 0 orphan_refs 0',
               'source': 'unit3-build/dump/dump-v9.json + unit3-build/spec/photo.json + synthetic plants', 'basis': 'classify+judge same code path as live',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-image-texture-audit/audit.py --known-bad', 'log': 'work/u4-image-texture-audit/known-bad.log'},
              {'claim': 'u4 images source 1 judged 1 named_unjudged 0 difference 0; PASS 1; packed 1 unpacked 0 zero_user 0 linked 0; colorspace_unrecorded 1 alpha_unrecorded 1; file_exists_false 1; ref_sites source 1 judged 1 difference 0 material 1; materials_scanned 224 teximage_nodes 1 imageless_teximage_nodes 0 orphan_refs 0; images_csv_rows 1',
               'source': 'unit4-build/dump/dump-v3.json + deps-v3.json blend path stat', 'basis': 'every dump image record and reference site judged, reconciled with counts dict; rerun diff-empty',
               'cwd': 'PROJ', 'command': 'nice -n 15 python3 work/u4-image-texture-audit/audit.py --u4', 'log': 'work/u4-image-texture-audit/run.log'}],
              'hostile': [{'shape': 'missing path, NaN/bool/string users, unknown/lowercase/joined colour space, unknown alpha, unknown/lowercase/plural src, packed string, degenerate size, linked lib, or imageless TexImage node passing as declared GEN image state',
                           'result': 'plants FAIL-MISSING-PATH/NONFINITE/FAIL-UNKNOWN-COLORSPACE/FAIL-UNKNOWN-ALPHA/UNKNOWN-SRC/ZERO-USER/LINKED by name; census difference 0, orphan_refs 0'}]},
             census_evidence={'censuses': [
              {'source': 'every image record in unit4-build/dump/dump-v3.json images, reconciled with counts.images',
               'source_count': 1, 'judged_count': 1, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-image-texture-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-image-texture-audit/run.log'},
              {'source': 'every image reference site in unit4-build/dump/dump-v3.json (material node images across 224 materials, compositor, world, object empty-display)',
               'source_count': 1, 'judged_count': 1, 'named_unjudged_count': 0,
               'unjudged_reasons': [],
               'command': 'python3 work/u4-image-texture-audit/audit.py --u4', 'cwd': 'PROJ', 'log': 'work/u4-image-texture-audit/run.log'}]},
             prose_count_evidence={'files': [{'path': 'work/u4-image-texture-audit/README.md', 'cwd': 'PROJ',
              'logs': ['work/u4-image-texture-audit/known-bad.log', 'work/u4-image-texture-audit/run.log', 'work/u4-image-texture-audit/rerun.log'],
              'exempt': [{'token': '26', 'reason': 'date'}, {'token': '2026', 'reason': 'date'},
                         {'token': '4', 'reason': 'unit number, not a count'},
                         {'token': '3', 'reason': 'unit number, not a count'},
                         {'token': 'Rec709', 'reason': 'Rec709 colour standard name, not a count'},
                         {'token': '2', 'reason': 'decision number, not a count'},
                         {'token': '5', 'reason': 'decision number, not a count'},
                        ]}]})
        if j['id'] == 'U4-GEN-INPUTS':
            if 'U4-IMAGE-TEXTURE-AUDIT' not in j['depends_on']:
                j['depends_on'].append('U4-IMAGE-TEXTURE-AUDIT')
            if 'U4-IMAGE-TEXTURE-AUDIT' not in j['task']:
                j['task'] += consumer
jobsdb.update(f)
print('ok', now)
d = json.load(open('jobs.json'))
j = [x for x in d['jobs'] if x['id'] == 'U4-GEN-INPUTS'][0]
print('consumer landed', 'U4-IMAGE-TEXTURE-AUDIT' in j['task'], 'U4-IMAGE-TEXTURE-AUDIT' in j['depends_on'])
print('review', [x['status'] for x in d['jobs'] if x['id'] == 'REV-U4-IMAGE-TEXTURE-AUDIT'])
print('job', [x['status'] for x in d['jobs'] if x['id'] == 'U4-IMAGE-TEXTURE-AUDIT'])
print('jobs', len(d['jobs']))
