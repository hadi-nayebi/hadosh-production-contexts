"""Check a new Unit 8 R7 original or build the private 7 R7 → 8 R7 comparison.
Keep the matching R6 kit for sound, registration and helper provenance.
No Blender call. A full build copies every source picture and verifies its decode.
"""
from pathlib import Path as P
import hashlib, json, os, subprocess, sys, tempfile, zipfile, argparse
from types import SimpleNamespace
sys.dont_write_bytecode=True
for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
SELF=P(__file__).resolve()
ROOT=SELF.parents[2]
sys.path.insert(0,str(ROOT/'seven/assembly'))
import pair78 as engine
from pair78 import sha, need, read
from bridge67 import check_edition, track_hash
from validate78 import audit

REF='270ae8fb8484be59535ed445b1a6dc2d535cb375'
R6KIT='5250dc7660b632d6eecbd40bd8349c18d4a2404ba184674ab975f5b5fc61bb57'
AAC='707309109886e0c79dd5c2f3835ed752a390d18d5a6bc07096298d7c6dfa525e'
TIMING='46a7f859fb40218b9c3aaafc71fb0588ad8f76e069aa0271c90898ec88681382'
CODES={"filmwork/audio/mix08.py":"7b9746ac7f117f74867eb3392518ed3de05d6353","filmwork/audio/bridge08.py":"e06cdbdb847c11f03c0698e7991b2ce23cd771c8","pair08.py":"3afa63db462ee166a4f93781bdba3b415113bb05","filmwork/unit8-build/spec/camera.json":"68be7e25e1fcb0d9b16647b62ce8a8d52cedeb44","continuity.py":"66e58719763672279c2650430aa39996d5a5df8f","filmwork/unit8-build/spec/map.json":"c297e924d9f735731a09b8ae9eceebd45e78315f","filmwork/kit/sphere08.py":"7c8092792ebb81e65ec2a9f96dd63d181fc704fc","tipcheck.py":"46f852587c24ff32f5d11320a04970061c9fc6a8","verify.py":"69ea156742b4c12a6476b64f3cbc2da5360636ef","guide.py":"6f49bf074c7a8f000b7ac9a2b55cdfb882aa92ab","README.md":"0d6b14d11095127b4f532d5e7a4ede9ce105fe8a"}
SOUND=['filmwork/audio/mix08.py','filmwork/audio/bridge08.py','pair08.py','filmwork/unit8-build/spec/camera.json','continuity.py']
EXPECTED='09b73e3cc4dad05ac4c3e4d4a99b358e6d238cfb24a924f115a563a455ef3229'
def compare_source(zpath,rev,prior_kit=None):
    base='Direction-Unit-08-R'+str(rev)+'-Blender/'
    with zipfile.ZipFile(zpath) as z:
        def digest(key,blob=False):
            name=base+key
            need(z.namelist().count(name)==1,'Missing or repeated '+key)
            h=hashlib.sha256()
            if blob:
                h=hashlib.sha1(b'blob '+str(z.getinfo(name).file_size).encode()+bytes(1),usedforsecurity=False)
            with z.open(name) as f:
                while buf:=f.read(131072): h.update(buf)
            return h.hexdigest()
        for name in SOUND if rev==6 else CODES:
            need(digest(name,True)==CODES[name],f'Source differs at {name}')
        common={}
        for name,want in engine.HASHES.items():
            value=digest(name)
            if rev==7 and name.endswith('mix08.json') and value!=want:
                with zipfile.ZipFile(prior_kit) as ref:
                    old=json.loads(ref.read('Direction-Unit-08-R6-Blender/filmwork/audio/mix08.json'))
                need(old==json.loads(z.read(base+name)),'Changed mix settings')
            else:
                need(value==want,'Different boundary or audio source '+name)
            common[name]=value
        return common

def packets(p):
    raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','packet=pts,dts,duration,size,data_hash','-show_data_hash','sha256',
        '-of','compact',str(p)])
    need(len(raw.splitlines())>=5148,'Short AAC packet list')
    return hashlib.sha256(raw).hexdigest()
def check_movie(p):
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams']
    v,a=streams
    need((v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['avg_frame_rate'],v['start_pts'],int(v['nb_frames']))==('h264',1280,720,'yuv420p','30/1',0,3294),'Wrong Unit 8 picture')
    need((a['codec_name'],a['channels'],a['sample_rate'],a['start_pts'],a['duration_ts'],a['time_base'])==('aac',2,'48000',0,5270400,'1/48000'),'Wrong Unit 8 audio clock')
    need(track_hash(p,'a')==AAC,'Unit 8 AAC differs, check whether this is the original')
    return packets(p)
def source(folder,rev):
    p=folder/f'Direction-Unit-08-R{rev}.mp4'
    r=read(folder/f'Direction-Unit-08-R{rev}-Review.json')
    need(r['unit']==8 and r['revision']==rev and r['frames']==3294 and r['stereo_samples_per_channel']==5270400,'Wrong receipt or timing')
    need(r['source_commit']==(REF if rev==7 else '072045c8078a32df782168dd46e0154f97c38bcf'),'Source commit differs')
    digest=sha(p)
    need(digest==r['film_sha256']==r['film']['sha256'] and r['film']['bytes']==p.stat().st_size and p.name==r['film']['name'],'Wrong movie or receipt')
    need((digest==engine.MOVIE8)==(rev==6),'Mislabeled original')
    audio=r['audio']
    need(audio['mix_sha256']==engine.HASHES['filmwork/audio/Unit-08.wav'] and audio['dialogue_sha256']==engine.HASHES['filmwork/audio/Dialogue.wav'] and audio['timing_sha256']==TIMING,'Different R7 audio')
    return p,r,check_movie(p)
def describe(folder,prior):
    old,oldreview,oldpackets=source(folder,6)
    kit=folder/'Direction-Unit-08-R6-Blender.zip'
    need(sha(kit)==R6KIT==oldreview['private_production']['sha256'],'Wrong R6 archive')
    proof=dict(r6_kit_sha256=R6KIT,unit8_r7_commit=REF,unchanged_modules=SOUND,
               r6_source_hashes=compare_source(kit,6),aac_payload_sha256=AAC,aac_timing_and_packet_sha256=oldpackets,
               stereo_sample_frames=5270400,unit8_frames=3294)
    if prior:return proof,kit,None
    new,r,newpackets=source(folder,7)
    need(oldpackets==newpackets,'Unit 8 AAC sample packets or clock differ')
    proof.update(r7_movie_sha256=r['film_sha256'],r7_dialogue_and_mix_match=True,
                 r7_aac_identical=True,r7_archive_checked=False)
    newkit=folder/'Direction-Unit-08-R7-Blender.zip'
    if newkit.is_file():
        need(sha(newkit)==r['private_production']['sha256'],'Wrong R7 kit')
        proof.update(r7_source_hashes=compare_source(newkit,7,kit),r7_archive_checked=True,r7_kit_sha256=sha(newkit))
    return proof,kit,new

def register(u7,u8,kit):
    check_edition(u7,u7)
    with engine.kit(kit,pictures_only=True) as scope:
        spec=scope/'filmwork/unit8-build/spec'
        opts=SimpleNamespace(seven=ROOT/'seven/filmwork/unit7-build/continuity.json',
            reference=spec/'B079.json',eight=spec,picture7=u7,picture8=u8,allow_roundoff=False,scene7=None)
        receipt={'ok':False}
        audit(opts,receipt)
        need(receipt['ok'] and receipt['pixels']['ok'],'Boundary moved')
        return receipt

def build(kit,seven_movie,eight_movie,proof,dest):
    seven=ROOT/'seven'
    engine.sources(seven)
    need(dest.name=='Direction-Units-07-08-R7-R7.mp4' and not dest.exists(),'Use a fresh R7-R7 destination')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with engine.kit(kit) as eight, tempfile.TemporaryDirectory(dir=dest.parent) as td:
        temp=P(td)
        audio=temp/'continuous.wav'
        result=engine.join_audio(seven,eight,audio)
        result['comparison']=engine.check_reference(audio)
        need(result['sha256']==EXPECTED,'R7 audio differs from the verified paired mix')
        pair=engine.helper(eight/'pair08.py')
        film=temp/dest.name
        review=pair.build(seven_movie,seven/'audio-work/Unit-07.wav',eight_movie,eight/'filmwork/audio/Unit-08.wav',film,bridge=audio)
        need(review.pop('bridge')==result['fade_check'],'Incorrect edit or fades')
        need(review['frames']==review['decoded_pictures_verified']==6454 and review['stereo_sample_frames']==10326400,'Incorrect paired timeline')
        need(review['source_sha256'][2]==proof['r7_movie_sha256'],'Unit 8 changed')
        need(review['source_sha256'][0]==proof['boundary']['sha256']['outgoing'],'Unit 7 changed')
        engine.sources(seven)
        os.link(film,dest)
    review.update(bridge=result,continuity=proof)
    return review

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=P,help='Original Unit 8 review files and archive')
    ap.add_argument('--preflight-r6',action='store_true')
    ap.add_argument('--seven',type=P,help='Full standalone Unit 7 R7, for image registration')
    ap.add_argument('--output',type=P,help='Optional new R7-R7 movie')
    ap.add_argument('--report',type=P)
    o=ap.parse_args()
    need(not o.output or o.seven,'Supply standalone Unit 7 R7')
    need(not o.preflight_r6 or not o.seven,'R6 preflight does not join the films')
    if o.output and not o.report:o.report=o.output.with_suffix('.json')
    if o.report:need(o.report.suffix=='.json' and not o.report.exists(),'Use a fresh JSON report')
    proof,kit,new=describe(o.folder,o.preflight_r6)
    if o.seven:proof['boundary']=register(o.seven,new,kit)
    if o.output:proof=build(kit,o.seven,new,proof,o.output)
    value=json.dumps(proof,indent=2,allow_nan=False)+'\n'
    if o.report:
        o.report.parent.mkdir(parents=True,exist_ok=True)
        with o.report.open('x') as f:f.write(value)
    print(value,end='')
if __name__=='__main__':main()
