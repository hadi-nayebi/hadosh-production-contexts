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
 g=read('filmwork/unit8-build/spec/guide.json')
 voice=read('filmwork/audio/timing.json')
 e=read('evidence/scene-check.json')
 require(e['ok'] and not e['source_drift'] and not e['card_projection']['first_last_count'] and not e['brief_prints'],'Scene audit flags')
 require(sha(P/'filmwork/unit8-final/Picture-08-GEN.blend')==read('exit.json')['scene_sha256']==e['scene_sha256'],'Scene identity')
 require(t['fps']==30 and t['samples']==1600*t['frames']==4488000 and e['evaluated_frames']==t['frames'],'Clock or scene checks')
 require(e['fixed_tip_checks']==t['frames']*13 and e['max_visible_head_distance'][0]<.0001,'Shell registration')
 check=read('evidence/local-edit.json')
 require(check['1459']['changed_pixels']==check['1461']['changed_pixels']==0 and check['1460']['changed_pixels']>0,'Local edit')
 for x in t,g,voice:
  require([(v['id'],v['text']) for v in x['cues']]==[(v['id'],v['text']) for v in a['cues']],'Cue or speech mismatch')
 txt=' '.join(c['text'] for c in t['cues'] if c['text'])
 srt=(P/'guide/Direction-Unit-08-R3.srt').read_text()
 require(' '.join(r for r in srt.splitlines() if r and not r.isdigit() and '-->' not in r)==txt,'SRT words')
 require(' '.join(row['word'] for row in csv.DictReader((P/'guide/Words.csv').open()))==txt,'Word clock')
 require([c['id'] for c in t['cues'] if c['text']==None]==['B082.4','B082.7'],'Silences')
 with wave.open(str(P/'filmwork/audio/Unit-08.wav'),'rb') as wav:
  require((wav.getnframes(),wav.getnchannels(),wav.getframerate())==(4488000,2,48000),'Audio format')
  for c in t['cues']:
   if c['text']:continue
   require(abs(c['end']-c['start']-3)<1e-5,'Pause duration')
   wav.setpos(round(48000*c['start'])); require(not any(wav.readframes(144000)),'Dialogue in silent beat')
 print('Verified',len(rows),'members, 15 cues, 229 words, two silent beats and unit boundaries')
def film(path,receipt):
 r=json.loads(receipt.read_text())
 require(read('exit.json')['scene_sha256'] in (r['scene_sha256'],r['viewer_scene_sha256']),'Receipt scene mismatch')
 require(sha(path)==r['film_sha256'],'Wrong film for Unit 8 R3')
 raw=subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(path)])
 tracks=json.loads(raw)['streams']
 v,a=tracks
 require(v['codec_type']=='video' and a['codec_type']=='audio','Stream order')
 require([v['width'],v['height'],int(v['nb_read_frames']),Fraction(v['avg_frame_rate'])]==[1280,720,2805,30],'Picture format')
 require(int(a['sample_rate'])==48000 and a['channels']==2,'Audio format')
 for x in tracks:
  require(Fraction(x['time_base'])*x['duration_ts']==Fraction(187,2) and int(x['start_pts'])==0,'Stream length')
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
 print('Exact movie and full decode verified')
if __name__=='__main__':
 cli=argparse.ArgumentParser();cli.add_argument('--film',type=pathlib.Path)
 cli.add_argument('--receipt',type=pathlib.Path,default=P/'review.json')
 args=cli.parse_args()
 verify()
 if args.film:film(args.film,args.receipt)

