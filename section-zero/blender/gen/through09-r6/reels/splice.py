"""Verify original/encoded packet identity and emit the pre-Unit-9 listing without writing a master."""
from reelplan import *
from tempfile import TemporaryDirectory
def linepath(path):
 name=str(path.absolute()).replace("'","'\\''")
 assert '\r' not in name and '\n' not in name
 return "file '"+name+"'"
def make_spec(segments):
 spec=['ffconcat version 1.0']
 for key,a,b in segments:
  if key=='old':
   spec.append(linepath(MASTER))
   if a:spec.append('inpoint '+t(a))
   # Cut strictly between DTS values. The input track is lossless with zero reorder delay.
   spec.append('outpoint '+t(b-.25))
  else:
   spec.append(linepath(target(key)))
  spec.append('duration '+t(b-a))
 return '\n'.join(spec)+'\n'
def packets(p,islist=False):
 pre=['-f','concat','-safe','0','-auto_convert','0'] if islist else []
 q=sp.check_output(['ffprobe','-v','error',*pre,'-select_streams','v:0','-show_entries','packet=pts,dts,duration,size,flags,data_hash','-show_data_hash','sha256','-of','json',str(p)])
 return json.loads(q)['packets']
def sig(row):return (row['data_hash'],int(row['size']),row['flags'])
def clipmeta(key,lo,hi,offset):
 p=MASTER if key=='old'else target(key)
 return dict(role=key,source=p.name,program_zero_based=[offset,offset+hi-lo],source_zero_based=[lo,hi] if key=='old' else [0,hi-lo],unit_frame_range_inclusive=[lo+1,hi] if key.startswith(('change','unit-07')) else None)
def source_check(key,lo,hi,record):
 if key in ('unit-03','unit-04','unit-04-fixed'):
  u=int(key[6])
  if key.endswith('-fixed'):
   assert record['verified_original_tail_packets']==1712 and record['first_gop_verified_frames']==250
   from patch04 import FIX
   assert len(record['native_tiles'])==36 and all(sha(FIX/n)==h for n,h in record['native_tiles'].items())
  assert record['conform']==sha(R/'conform.py') and record['job']==sha(R/f'open/jobs{u}.json')
  assert record['input_start']==lo and record['local_inclusive']==[lo-start[u-1]+1,hi-start[u-1]]
  return {'local_inclusive':record['local_inclusive'],'master_zero_based':[lo,hi],'job_sha256':record['job'],'conform_sha256':record['conform']}
 if key.startswith('keep'):
  assert record['input_start']==lo and record['filename']==MASTER.name
  return {'master_zero_based':[lo,hi]}
 if key.startswith('change'):
  src=R/f'u8/out/{lo+1:05}-{hi:05}.mp4'
  review=src.with_suffix('.review.json')
  if review.is_file():assert record['source']==json.loads(review.read_text())['sha256']
 elif key=='unit-07':
  src=R/'u7/Picture-07-f1751-f3160.mp4'
  assert record['source']==json.loads((R/'u7/final-join.json').read_text())['sha256']
 else:src=R/f'u56/Picture-0{key[-1]}.mp4'
 assert record['filename']==src.name and record['input_start']==0 and record['source']==sha(src)
 return {'local_inclusive':[lo+1,hi],'source_filename':src.name,'source_sha256':record['source']}
def mux_probe(listing):
 # The old source AAC primer starts before video. Preserve input PTS to avoid a 1,920-tick offset.
 with TemporaryDirectory(dir=P)as folder:
  path=Path(folder)/'probe.mp4'
  cmd=FF+['-copyts','-f','concat','-safe','0','-auto_convert','0','-i',listing,
    '-f','lavfi','-i','anullsrc=r=48000:cl=stereo:d=0.2','-map','0:v:0','-map','1:a:0',
    '-frames:v','6','-c:v','copy','-threads','1','-c:a','aac','-movie_timescale','48000','-video_track_timescale','90000',path]
  sp.run(cmd,check=True)
  check(path,6)
  meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,start_pts,time_base,nb_frames','-of','json',path]))
  assert len(meta['streams'])==2 and all(r['start_pts']==0 for r in meta['streams'])
  return dict(copyts=True,streams=meta['streams'])
def run(segments,fn):
 listing=P/(fn+'.ffconcat')
 spec=make_spec(segments)
 if not listing.exists() or listing.read_text()!=spec:
  tmp=listing.with_suffix(".staging")
  tmp.write_text(spec)
  tmp.replace(listing)
 n=sum(b-a for k,a,b in segments)
 src=packets(MASTER)
 assert len(src)==24500 and all(r['pts']==r['dts']==3000*i and r['duration']==3000 for i,r in enumerate(src))
 check(MASTER,24500)
 rows=[];notes=[];original=0;offset=0
 for k,a,b in segments:
  nframes=b-a
  note=clipmeta(k,a,b,offset)
  if k=='old':
   selected=src[a:b]
   original+=nframes
  else:
   v=target(k)
   check(v,nframes)
   rec=json.loads((P/(k+'.json')).read_text())
   assert sha(v)==rec['file_sha'] and nframes==rec['frames']
   note.update(source_check(k,a,b,rec))
   if k=='unit-04-fixed':note.update(shadows_disabled=[1,18],corrected_gop_frames=250,original_tail_packets=1712)
   selected=packets(v)
   assert len(selected)==nframes
   note.update(reel_sha256=rec['file_sha'],decoded_yuv_sha256=rec['input_yuv'],bytes=rec['bytes'])
  assert selected[0]['flags'].startswith('K'),(k,a,selected[0])
  rows.extend(sig(r) for r in selected)
  notes.append(note);offset+=nframes
 actual=packets(listing,True)
 assert len(actual)==n,(n,len(actual))
 for i,row in enumerate(actual):
  assert row['pts']==row['dts']==3000*i and row['duration']==3000,(i,row)
  assert sig(row)==rows[i],(i,row,rows[i])
 assert all(row['flags'].startswith('K') for row in (actual[part['program_zero_based'][0]] for part in notes))
 h=hashlib.sha256()
 for row in actual:h.update(bytes.fromhex(row['data_hash'].split(':')[-1]))
 result=dict(copyts_probe=mux_probe(listing),frames=n,seconds=n/30,original_packets=original,new_lossless_packets=n-original,all_packets_identical_to_references=True,
    packet_duration=3000,timescale=90000,original_sha256=sha(MASTER),video_header=FOURCC,listing_sha256=sha(listing),
    ordered_packet_hash_digest=h.hexdigest(),new_bytes=sum(v.get('bytes',0)for v in notes),cuts=notes)
 (P/(fn+'.json')).write_text(json.dumps(result,indent=2)+'\n')
 print('CHECKED',fn,n,original,len(notes),result['new_bytes'],result['ordered_packet_hash_digest'])
if __name__=='__main__':
 if '--test' in sys.argv:run([x for x in SEGMENTS if x[0]=='old' or target(x[0]).exists()],'pilot')
 else:
  from patch04 import final_segments
  run(final_segments(),'pre09')
