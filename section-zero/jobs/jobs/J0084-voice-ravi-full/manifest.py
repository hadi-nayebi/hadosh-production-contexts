import json,glob,datetime
L=json.load(open('lines.json')); A=json.load(open('asr.json'))
items=[]
for r in L:
    x=json.load(open(f"tmp/{r['id']}.res.json"))
    a=A.get(r['id'],{})
    items.append(dict(id=x['id'],file=x['file'],text=x['text'],duration=x['duration'],matched_to=x['matched_to'],
      clone_duration=x['clone_duration'],length_err_speech=x['length_err'],
      total_err=round(x['duration']/x['clone_duration']-1,4) if x['clone_duration'] else None,
      pace_syl_s=x['pace_syl_s'],tts_speed=x['speed'],lufs=x['lufs'],peak_dbfs=x['peak_dbfs'],head=x['head'],tail=x['tail'],
      sha256=x['sha256'],asr=a.get('asr'),asr_ratio=a.get('ratio'),asr_missing=a.get('missing'),note=x['why']))
M=dict(job='P064 / J0084',voice="Ravi TTS (/opt/hatch/bin/tts default voice) — NOT Hadi's voice",
 warning="Ravi-voice takes for the 'ravi' voice key (VOICE_MODES.md). Hadi's cloned takes stay the 'hadi' key; Ravi takes never ship as Hadi.",
 script="plans/jobs/P062-full-video/final_script.json (P062 9385364) + B082a–c from PLN-P057 00092ac; B013–B031 made by P051 (not here)",
 format="48 kHz 24-bit mono WAV; -20.1 LUFS (±0.3); peaks <= -2 dBFS",
 timing_rule="match: Ravi speech fitted by TTS speed to the clone's trimmed speech, then padded with the clone's own lead/tail silence so total = clone file length (±3%). pace: no current-wording clone; 4.8–5.4 syllables/s over speech, ~50 ms head/tail.",
 made=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),count=len(items),total_seconds=round(sum(i['duration'] for i in items),2),lines=items)
json.dump(M,open('MANIFEST.json','w'),indent=1,ensure_ascii=False)
print(M['count'],M['total_seconds'])
