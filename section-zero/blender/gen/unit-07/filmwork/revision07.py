"""Compare two shipped unit roots including the actual narration, data and held exit."""
from pathlib import Path
import hashlib,json,sys
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def heads(v):return [q['id']for q in v]
def verify(previous,current):
 def beats(x):
  a=x/'audio-work'
  rows=read(a/'speech.json')['beats']
  assert [b['text']for b in rows]==(a/'Unit-07.txt').read_text().strip().split('\n\n')
  for b in rows:assert (a/b['path']).is_file()
  return rows
 old,new=map(beats,[previous,current]);before={b['id']:b for b in old}
 assert len(old)==len(new)==13
 assert sum(len(b['text'].split())for b in old)==232 and sum(len(b['text'].split())for b in new)==246
 cue=read(current/'audio-work/cues07.json')
 assert cue['sha256']==digest(current/'audio-work/Unit-07.wav')
 assert heads(cue['beats'])==heads(new)
 reads=[b['id']for b in new if b['text']==before.get(b['id'],{}).get('text')]
 same=[b['id']for b in new if b['id'] in before and digest(previous/'audio-work'/before[b['id']]['path'])==digest(current/'audio-work'/b['path'])]
 assert same==reads==['B066','B079'],(same,reads)
 assert heads(new)==['B066','B067','B068','B068.1','B068.2','B071','B076','B073','B074','B078','B081','B082','B079']
 assert set(heads(old))-set(heads(new))=={'B072','B075.1'}
 def exit_data(x):
  d=read(x/'filmwork/unit7-build/continuity.json')['next_entrance']
  return {k:v for k,v in d.items() if k not in ('last_cameras','last_voice_end_s')}
 assert exit_data(previous)==exit_data(current)
 rev=current/'filmwork/unit7-build/spec'
 d=read(rev/'homes.json');receipts=read(current/'checks/lesson.json')
 assert receipts['homes_sha256']==digest(rev/'homes.json')
 assert read(rev/'map.json')['cues']=={b['id']:b['start'] for b in cue['beats']}
 assert receipts['audio_sha256']==cue['sha256']
 assert all(r['xy']==v for r,v in zip(read(rev/'entrance.json')['next_entrance']['homes'],d['xy'],strict=True))
 assert digest(current/'audio-work/music07.flac')==digest(previous/'audio-work/music07.flac')
 return dict(compared='R3 to R4',unchanged_readings=same,revised=[k for k in heads(new) if k not in same],
       prior_cues_folded_or_retired=['B072','B075.1'],new_cue_ids=['B068.2','B074'],same_score_source=True,
       same_registered_exit=True,voice_and_timing_sha256=digest(current/'audio-work/cues07.json'),
       homes_sha256=receipts['homes_sha256'])
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 report=verify(Path(sys.argv[1]).resolve(),root)
 (root/'checks/revision.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report['compared'],report['unchanged_readings'],len(report['revised']))
