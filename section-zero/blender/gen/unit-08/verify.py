"""Check a relocated copy. Exact identity and media checks are intentionally independent."""
import sys,pathlib,json,subprocess,hashlib,wave,argparse,re,csv
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def require(ok,s):
 if not ok:raise ValueError(s)
def read(p):return json.loads((P/p).read_text())
def verify():
 from storycheck import review
 review()
 f=P/'SHA256SUMS'
 rows=f.read_text().splitlines()
 for x in rows:
  h,name=x.split('  ',1);path=(P/name).resolve()
  require(path.is_relative_to(P) and path.is_file() and sha(path)==h,'Changed package member '+name)
 t=read('filmwork/unit8-build/spec/timing.json')
 a=read('approved.json')
 r5=read('approval-before-R6.json')['cues']
 require(r5==read('approval-before-R5.json')['cues'],'R5 speech must equal the full R4 script')
 require([z['id'] for z,v in zip(a['cues'],r5,strict=True) if z!=v]==['B079.5'],'Preserve the other fifteen cues')
 require(hashlib.sha256(a['cues'][4]['text'].encode()).hexdigest()=='575e12d22a12a70f52af31a1bbff949164b8c3a8c6f3c033a4a6410720cbdcba','R6 narration')
 require(a['cues'][4]['id']==r5[4]['id'],'Interior cue ID')
 g=read('approval-before-R4.json')
 voice=read('filmwork/audio/timing.json')
 e=read('evidence/scene-check.json')
 late=read('evidence/reveal.json')
 require(late['ok'] and not late['issues'] and late['frames']==[2198,3294] and late['sha256']==e['scene_sha256'],'Late reveal verification')
 marks=read('evidence/tips.json')
 require(marks['ok'] and marks['scene_sha256']==e['scene_sha256'] and marks['registered']==11520 and marks['printed']==11505 and marks['peak_direction_error']<2e-6,'Check the continuity of the printed sphere')
 for name in ('interior','movement','cones'):
  result=read('evidence/'+name+'.json')
  require(result['ok'] and not result['issues'] and result.get('scene_sha256',result.get('sha256'))==e['scene_sha256'],'Check '+name)
 orbit=read('evidence/movement.json')['orbit']
 require(abs(orbit['duration']-7.54)<.001 and orbit['degrees_per_second']['value']<16 and orbit['hub_reversal_px']<.02,'Check orbit speed or settling')
 for item in ['seam8','seam7-r6']:
  rec=read('evidence/'+item+'.json')
  require(rec['ok'] and rec['reference_sha256']==sha(P/'filmwork/unit8-build/spec/B079.json'),'Check '+item)
  require(rec['last_07_frame']==3160 and rec['cut_sample_zero_based']==5056000,'Check the Unit 7 R6 boundary')
 require(e['ok'] and not e['source_drift'] and not e['card_projection']['first_last_count'] and not e['brief_prints'],'Scene audit flags')
 require(sha(P/'filmwork/unit8-final/Picture-08-GEN.blend')==read('exit.json')['scene_sha256']==e['scene_sha256'],'Scene identity')
 require(t['fps']==30 and t['samples']==1600*t['frames']==5270400 and e['evaluated_frames']==t['frames'],'Clock or scene checks')
 require(e['fixed_tip_checks']==t['frames']*13 and e['max_visible_head_distance'][0]<.0001,'Shell registration')
 check=read('evidence/local-edit.json')
 require(check['1459']['changed_pixels']==check['1461']['changed_pixels']==0 and check['1460']['changed_pixels']>0,'Local edit')
 require(voice==t,'Picture and sound clocks differ')
 require(len(t['cues'])==len(a['cues'])==16,'Expected 16 cues')
 previous=[c['text'] for c in g['cues']]
 def kept(c):
  if c['id']=='B079.5':return r5[4]['text']
  if c['id']=='B079.3':
   w=c['text'].split()
   return ' '.join(w[:6]+w[10:])
  return c['text']
 require([kept(c) for c in t['cues'] if c['id']!='B082.6a']==previous,'Unexpected script change')
 for x in t,voice:
  require([(v['id'],v['text']) for v in x['cues']]==[(v['id'],v['text']) for v in a['cues']],'Cue or speech mismatch')
 txt=' '.join(c['text'] for c in t['cues'] if c['text'])
 require(len(txt.split())==257,'Word count')
 srt=(P/'guide/Direction-Unit-08-R7.srt').read_text()
 require(' '.join(r for r in srt.splitlines() if r and not r.isdigit() and '-->' not in r)==txt,'SRT words')
 require(' '.join(row['word'] for row in csv.DictReader((P/'guide/Words.csv').open()))==txt,'Word clock')
 require([c['id'] for c in t['cues'] if c['text']==None]==['B082.4','B082.7'],'Silences')
 ticks=[c for c in t['cues'] if c['text'] is None]
 require([round((c['end']-c['start'])*30) for c in ticks]==[177,36],'Beat duration changed')
 marks=read('filmwork/unit8-build/spec/render.json')['markers']
 require(marks==[[c['id'],1+round(30*c['start'])]for c in t['cues']],'Marker mismatch')
 audio=P/'filmwork/audio'
 if (audio/'Dialogue.wav').exists():
  with wave.open(str(audio/'Dialogue.wav'),'rb') as dry:
   require(dry.getparams()[:4]==(2,3,48000,t['samples']),'Dialogue format')
   for c in ticks:
    start=round(c['start']*48000)
    dry.setpos(start)
    require(not any(dry.readframes(round(c['end']*48000)-start)), 'Speech over music-only beat')
  mix=read('filmwork/audio/mix08.json')
  require(sha(audio/'Unit-08.wav')==mix['mix_sha256'] and sha(audio/'Dialogue.wav')==mix['dialogue_sha256'],'Mix identity')
 with wave.open(str(audio/'Unit-08.wav'),'rb') as wav:
  require((wav.getnframes(),wav.getnchannels(),wav.getframerate())==(5270400,2,48000),'Audio format')
  for c in ticks:
   start=round(c['start']*48000)
   wav.setpos(start)
   for blk in range((round(c['end']*48000)-start)//4800):
    require(any(wav.readframes(4800)),'Music missing in '+c['id'])
 print('Verified',len(rows),'members, 16 cues, 257 words, two score-only beats and unit boundaries')
def film(path,receipt):
 r=json.loads(receipt.read_text())
 require(read('exit.json')['scene_sha256'] in (r['scene_sha256'],r['viewer_scene_sha256']),'Receipt scene mismatch')
 require(sha(path)==r['film_sha256'],'Wrong film for Unit 8 R7')
 raw=subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(path)])
 tracks=json.loads(raw)['streams']
 v,a=tracks
 require(v['codec_type']=='video' and a['codec_type']=='audio','Stream order')
 require([v['width'],v['height'],int(v['nb_read_frames']),Fraction(v['avg_frame_rate'])]==[1280,720,3294,30],'Picture format')
 require(v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']=='bt709','Color or codec')
 require(int(a['sample_rate'])==48000 and a['channels']==2 and a['codec_name']=='aac','Audio format')
 for x in tracks:
  require(Fraction(x['time_base'])*x['duration_ts']==Fraction(549,5) and int(x['start_pts'])==0,'Stream length')
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
 print('Exact movie and full decode verified')
if __name__=='__main__':
 cli=argparse.ArgumentParser();cli.add_argument('--film',type=pathlib.Path)
 cli.add_argument('--receipt',type=pathlib.Path,default=P/'review.json')
 args=cli.parse_args()
 verify()
 if args.film:film(args.film,args.receipt)

