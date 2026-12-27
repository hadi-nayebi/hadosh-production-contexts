import sys
sys.path.insert(0, '/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb
def f(d):
    ids={j['id'] for j in d['jobs']}
    if 'U3-INTENDED-DIFF-FIELDS' not in ids:
        d['jobs'].append({
          'id':'U3-INTENDED-DIFF-FIELDS','type':'build','lane':'video','kind':'video','unit':'U3',
          'status':'scheduled','est_min':10,
          'title':'intended-differences entries missing known_bad/pattern; re-pin compare; check_skeleton live PASS',
          'task':'Found by U3-CHECK-SKELETON-LIVE 2026-12-26: 11 live check_skeleton problems, all known_bad/pattern missing on post-skeleton intended entries (workshop-sign-linked, emphasis-on-word, exit-shrink-14f, text-face-constraint, leader-rig-ends, z-axis-not-introduced, leader-only-when-needed, bead-on-arrow). intended-differences.json is a pinned compare input (c01-c05 + unit), so edit only after DAILY-U3-C5 delivery, write known_bad/pattern from each entry own what/proof, re-pin c01-c05+unit through draft/pin_compare.py --write only, then python3 unit3-build/spec/check_skeleton.py live PASS and catalogue_u3.py rerun. Report-tier; nothing in front of Blender.',
          'depends_on':['DAILY-U3-C5','U3-CHECK-SKELETON-LIVE'],
          'skills':['~/workspace/custom-skills/worker_build/SKILL.md','~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md'],
          'claim_proof':{'scope':'single','boundary':'in scope: intended entry fields + re-pin + live pass; out of scope: compare verdict changes, spec content decisions',
                         'reference':'work/u3-check-skeleton-live/README.md + probe.log',
                         'known_bad':'live check 11 known_bad/pattern missing problems',
                         'live_shape':'8 post-skeleton entries, fields missing on 8'}})
    if 'REV-U3-CHECK-SKELETON-LIVE' not in ids:
        d['jobs'].append({
          'id':'REV-U3-CHECK-SKELETON-LIVE','type':'review','lane':'video','kind':'video','unit':'U3',
          'status':'scheduled','est_min':6,'reviews':'U3-CHECK-SKELETON-LIVE',
          'title':'review U3-CHECK-SKELETON-LIVE',
          'task':'Judge U3-CHECK-SKELETON-LIVE right way/shortcut (must-fix vs archive): re-run probe.py derived, diff vs work/u3-check-skeleton-live/pre/, own plants (photo order/_note, more_items container, chunk copy retirement). Boundary: intended-differences.json + photo.json pinned/bound beside C5 delivery, remaining 11 field gaps owned by U3-INTENDED-DIFF-FIELDS; sibling consumer-scan drift (sparse_keys 05:25 EST) is not this job.',
          'depends_on':['U3-CHECK-SKELETON-LIVE'],
          'skills':['~/workspace/custom-skills/worker_review/SKILL.md'],
          'claim_proof':{'scope':'single','boundary':'in scope: review verdict; out of scope: edits to pinned/bound spec files',
                         'reference':'work/u3-check-skeleton-live/README.md',
                         'known_bad':'before.log live photo/order + mutants IndexError',
                         'live_shape':'photo in INDEX order, more_items empty, 1 check_skeleton copy'}})
    for j in d['jobs']:
        if j['id']=='U3-CHECK-SKELETON-LIVE':
            j['status']='code-done'
            j['code_done']={
              'derived':[
                {'claim':'live problems 488 = 11 owned field gaps + 477 sibling consumer drift; mutants 68/68 attributed; PROBE ALL PASS',
                 'source':'unit3-build/spec/*.json via check_skeleton.load/check/mutants','basis':'live spec at probe re-run 2026-12-26 ~05:28 EST',
                 'cwd':'PROJ','command':'python3 work/u3-check-skeleton-live/probe.py','log':'~/workspace/projects/section-zero-blender/work/u3-check-skeleton-live/probe.log'},
                {'claim':'INDEX counts anim_channels 594 static 406','source':'unit3-build/spec/anim.json channels/static lengths','basis':'live spec',
                 'cwd':'PROJ','command':'python3 work/u3-check-skeleton-live/probe.py','log':'~/workspace/projects/section-zero-blender/work/u3-check-skeleton-live/probe.log'},
                {'claim':'dry run C1 PASS','source':'unit3-build/spec range 1-842','basis':'earliest chunk',
                 'cwd':'PROJ','command':'python3 kit/dryrun_build.py unit3-build/spec --range 1-842','log':'~/workspace/projects/section-zero-blender/work/u3-check-skeleton-live/dryrun-c1.log'}],
              'hostile':[
                {'shape':'photo removed from INDEX order','result':'refused by name: photo.json not in INDEX order'},
                {'shape':'photo file deleted, order kept','result':'refused by name: INDEX order names photo but photo.json missing'},
                {'shape':'photo _note deleted/non-text/emptied','result':'refused by name: photo.json no _status / _status empty or not text'},
                {'shape':'dead-era anchor appended to empty more_items','result':'refused by name: leader from local norm 4.49e+04 >= 10 (dead-era anchor)'},
                {'shape':'more_items={} / items=text / leader row 42','result':'refused by name: leaders.json more_items is not a list / leader row is not an object'},
                {'shape':'stale INDEX counts 610','result':'refused by name: counts.anim_channels 610 != len 594'},
                {'shape':'invented intended id','result':'refused by name: intended ids not set-equal extra'}]}
jobsdb.update(f); print('registered + code-done ok')
