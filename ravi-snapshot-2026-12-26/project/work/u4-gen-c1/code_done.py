import sys, datetime
sys.path.insert(0,'/home/hatch/workspace/goals/section-zero-blender-film/hidden_files/ops')
import jobsdb
lines=open('work/u4-gen-c1/checks/SUMMARY.log').read().strip().splitlines()
cmds=["bash work/u4-gen-c1/session.sh",
"python3 unit4-build/compare_gen_u4.py unit4-build/dump-gen-c01 --gen gen --ref unit4-build/dump/v3 --out work/u4-gen-c1/checks/compare-proof.json",
"python3 unit4-build/gate_u4_gen.py --dump-dir unit4-build/dump-gen-c01 --label gen --range 1-680 --blend unit4-build/Picture-04-GEN-c01.blend",
"python3 work/u4-ref-v5-diff-2/refv5_2_check.py --dump unit4-build/dump-gen-c01 --label gen",
"python3 work/u4-gen-c1/cut_jump_gen.py 110 130 --dir unit4-build/dump-gen-c01/ --label gen",
"python3 work/u4-gen-c1/film_checks_c1.py --dir unit4-build/dump-gen-c01/ --label gen",
"python3 draft/retime_record.py u4 c01 --src unit4-build/Picture-04-GEN-c01.blend --out unit4-build/Picture-04-GEN-c01-retimed.blend --expect 1950",
"bash draft/render_chunk.sh u4 c01 unit4-build/Picture-04-GEN-c01-retimed.blend 1950",
"python3 draft/assemble_draft.py chunk --unit u4 --chunk c01 --frames 1950 --wav unit4-build/audio/u4-gen-retimed.wav --blend unit4-build/Picture-04-GEN-c01-retimed.blend --out ~/workspace/your_files/unit4-c1/Unit-04-C1-draft.mp4",
"python3 draft/assemble_draft.py joined --parts ~/workspace/your_files/unit3-c6/Units-01-02-03-joined-draft.mp4 ~/workspace/your_files/unit4-c1/Unit-04-C1-draft.mp4 --audio unit4-build/audio/units-01-03-u4c1-retimed-joined.wav --out ~/workspace/your_files/unit4-c1/Units-01-04c1-joined-draft.mp4"]
derived=[{"claim":l,"source":"U4-GEN-C1 session/checks/draft/assemble logs","basis":"c01 compare 1-680 draft 1-671 retimed 1950","cwd":"PROJ","command":c,"log":"work/u4-gen-c1/checks/SUMMARY.log"} for l,c in zip(lines,cmds)]
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).isoformat(timespec='seconds')
def fn(d):
 if not any(j.get('id')=='REV-U4-GEN-C1' for j in d['jobs']):
  d['jobs'].append({"id":"REV-U4-GEN-C1","type":"review","kind":"video","lane":"video","unit":"U4","request":"H207","requests":["H201","H209"],"est_min":15,
   "skills":["~/workspace/custom-skills/worker_review/SKILL.md","~/workspace/custom-skills/section_zero_unit_upgrade/SKILL.md","~/workspace/custom-skills/section_zero_standards/SKILL.md"],
   "status":"scheduled","title":"Review Unit 4 GEN chunk 1 draft as built",
   "task":"Review U4-GEN-C1 outputs your_files/unit4-c1/ (chunk 671f + joined 8859f + CHUNK-NOTES flags) against film checks PASS, refv5 PASS, cut P=119 0.43px, gate G11 FAIL 12 pairs, compare crash IndexError head_geometry_fail + missing compare pin. Must-fix vs archive per review method; draft already shipped as-is, review never holds it.",
   "depends_on":["U4-GEN-C1"],"reviews":["U4-GEN-C1"],"created":now,"film_consumer":"Unit 4 chunk 1 draft for Hadi",
   "claim_proof":{"scope":"single","boundary":"c01 only; out of scope c02/c03","reference":"v3 dump unit4-build/dump/v3, GEN dump dump-gen-c01","known_bad":"delivery with failed film check unflagged","live_shape":"chunk 671f joined 8859f exact, flags listed"}})
 for j in d['jobs']:
  if j.get('id')=='U4-GEN-C1':
   j['status']='code-done'
   j['prose_count_evidence']={"claim":"none","reason":"no evidence prose in PROJ carries derived counts; CHUNK-NOTES.md in your_files/unit4-c1 quotes counts bound in code_done derived entries and work/u4-gen-c1/checks logs"}
   j['census_evidence']={'claim':'none','reason':'chunk build/draft job, no census universe claimed; every-frame compare crashed and is flagged, gate judged dump range 1-680'}
   j['code_done']={"derived":derived,"hostile":[{"shape":"every-frame-compare record with no compare pin","result":"refused by name: no compare pin draft/u4/compare.json (film_gate rc 4); compare crash and gate G11 FAIL flagged in CHUNK-NOTES.md, draft shipped as-is"}],
    "outputs":["~/workspace/your_files/unit4-c1/Unit-04-C1-draft.mp4","~/workspace/your_files/unit4-c1/Units-01-04c1-joined-draft.mp4","~/workspace/your_files/unit4-c1/CHUNK-NOTES.md","~/workspace/your_files/unit4-c1/stills/"]}
   print('code-done + review registered',now)
jobsdb.update(fn)
