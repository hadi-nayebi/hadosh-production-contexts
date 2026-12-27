import sys; sys.path.insert(0,'/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb, datetime
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).isoformat(timespec='seconds')
def mut(d):
 j=[x for x in d['jobs'] if x['id']=='U4-NE4-AXIS-PULSES'][0]
 j.update(status='code-done',code_done_at=now,
  outputs=['unit4-build/spec-rows-NE4-pulse-fill.json','work/u4-ne4-pulses/README.md','work/u4-ne4-pulses/build_fill.py','work/u4-ne4-pulses/proof_ne4.py','work/u4-ne4-pulses/build.log','work/u4-ne4-pulses/proof.log'],
  code_done=dict(
   derived=[
    dict(claim='entries 9 SIZE word 1100 peak 1104 window 1090 1118 EARLIER RECENT word 1114 peak 1118 window 1104 1132 pulse 1 1.12 1 up 14 down 14 peak_after_word 4',
         source='unit4-build/spec-rows-NE4-pulse-fill.json applied to copy of work/u4-c2-merge-prep/spec-c2 via ne1_lib.apply_fill, curves evaluated per frame',
         basis='all 9 tag scale channels, frames 1..1962, outside-window diff vs base copy',
         cwd='PROJ',command='python3 work/u4-ne4-pulses/proof_ne4.py',log='work/u4-ne4-pulses/proof.log'),
    dict(claim='CHECK PASS PROOF PASS known-bads caught 5 / 5 census files 19 judged 1067 unjudged 0',
         source='proof_ne4.py check on fill-applied copy vs base copy',
         basis='every anim channel+static and every json file in spec-c2 copy; known-bads pre-fill, +10 shift, dropped entry, outside-window change, empty fill',
         cwd='PROJ',command='python3 work/u4-ne4-pulses/proof_ne4.py',log='work/u4-ne4-pulses/proof.log'),
    dict(claim='speed NO PULSE Tag | SPEED runs [[84, 514]] word 1139 would-be peak 1143',
         source='spec-c2 u4-hide-render.json Tag | SPEED runs + anim.json owner census (build.log tag_anim_channels 0)',
         basis='base copy before fill; B043 speed word frame from NE-1 fill values',
         cwd='PROJ',command='python3 work/u4-ne4-pulses/proof_ne4.py',log='work/u4-ne4-pulses/proof.log')],
   hostile=[
    dict(shape='pre-fill base (no B043 pulse)',result='refused by name: Tag | SIZE scale[0] keys missing 1090/1104/1118, peak f1090 value 1.0'),
    dict(shape='+10 frame shifted pulse',result='refused by name: keys shifted, changed outside window at f1119'),
    dict(shape='dropped entry',result='refused by name: entries 8 != 9, Tag | RECENT scale[2] keys'),
    dict(shape='outside-window key change',result='refused by name: changed outside window at f504'),
    dict(shape='empty fill entries',result='refused by name: fill entries missing/empty')]),
  prose_count_evidence=dict(files=[dict(path='work/u4-ne4-pulses/README.md',cwd='PROJ',
      logs=['work/u4-ne4-pulses/proof.log','work/u4-ne4-pulses/build.log'],exempt=[dict(token='spec-c2',reason='directory identifier, not a count')])]),
  census_evidence=dict(censuses=[dict(
      source='every anim channel+static in work/u4-c2-merge-prep/spec-c2 copy (19 json files also compared)',
      source_count=1067,judged_count=1067,named_unjudged_count=0,unjudged_reasons=[],
      cwd='PROJ',command='python3 work/u4-ne4-pulses/proof_ne4.py',log='work/u4-ne4-pulses/proof.log')]))
 if not any(x['id']=='REV-U4-NE4-AXIS-PULSES' for x in d['jobs']):
  d['jobs'].append(dict(id='REV-U4-NE4-AXIS-PULSES',type='review',unit='U4',kind='video',status='scheduled',
   est_min=6,created=now,depends_on=['U4-NE4-AXIS-PULSES'],skills=['worker_review'],
   reviews=['U4-NE4-AXIS-PULSES'],
   task='Review U4-NE4-AXIS-PULSES: NE-4 B043 axis tag pulses fill (unit4-build/spec-rows-NE4-pulse-fill.json) + speed no-pulse declaration; proof work/u4-ne4-pulses/proof.log, README beside it.',
   claim_proof=dict(scope='single',boundary='NE-4 B043 pulse fill + speed declaration only; out of scope: NE-1 fill, C2 rows, live spec',
    reference='NE-1 pulses f490/f503 pattern; word frames size f1100 history f1114 speed f1139',
    known_bad='pulse off word frame; change outside pulse windows; invented SPEED pulse on undrawn tag',
    live_shape='fill entries + per-frame proof on spec-c2 copy')))
jobsdb.update(mut); print('code-done + review registered',now)
