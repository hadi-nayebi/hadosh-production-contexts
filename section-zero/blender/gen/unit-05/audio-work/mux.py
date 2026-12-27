"""Join 30 fps H.264 picture tracks and an approved, sample-accurate AAC mix.

    python3 mux.py joined -o review.mp4 u3.mp4 [u4.mp4 ...]
    python3 mux.py solo --unit 3 -o review3.mp4 u3.mp4
    python3 mux.py joined --variant A -o review5.mp4 u3.mp4 u4.mp4 u5.mp4

Pass local inputs in order from Unit 3 onward. The script never scales or changes
the submitted picture. A 30 fps H.264 picture track at 1280 x 720 is required.
Keep direction.json, Opening-picture.mp4 and the approved AAC file beside this
script or give a separate --assets path. Keep review material outside this folder.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / 'direction.json').read_text())
FPS, RATE = CONFIG['fps'], CONFIG['audio_hz']
assert FPS == 30 and RATE == 48000
FRAME_COUNT = [row['frames'] for row in CONFIG['units']]
SPF = RATE // FPS


def capture(*args):
    return subprocess.check_output([str(x) for x in args])


def ff(*args):
    return capture("ffmpeg", "-v", "error", "-xerror", "-nostdin", "-n", *args)


def get_stream(path, kind):
    fields = ['codec_name', 'width', 'height', 'pix_fmt', 'nb_frames', 'time_base', 'duration_ts',
              'start_pts', 'avg_frame_rate', 'sample_rate', 'channels', 'has_b_frames', 'color_space']
    probe = json.loads(capture("ffprobe", "-v", "error", "-show_entries", "stream="+','.join(fields),
                               "-select_streams", kind, "-of", "json", path))
    stream, = probe['streams']
    return stream


def check_picture(path, n):
    v = get_stream(path, 'v')
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p', (path,v)
    assert [v['width'], v['height']] == CONFIG['dimensions'], (path,v)
    assert int(v['nb_frames']) == n and v['start_pts']==0, (path,v,n)
    assert v['avg_frame_rate']==f'{FPS}/1', (path,v)
    num,den=map(int,v['time_base'].split('/'))
    assert int(v['duration_ts'])*num*FPS==n*den, (path,v)
    return v


def check_audio(path,n):
    a=get_stream(path,'a')
    assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==RATE, (path,a)
    assert a['time_base']==f'1/{RATE}' and a['start_pts']==0 and a['duration_ts']==SPF*n, (path,a)
    return a


def file_hash(path):
    h=hashlib.sha256()
    with path.open('rb') as src:
        for block in iter(lambda:src.read(2**20), b''):
            h.update(block)
    return h.hexdigest()


def packet_hash(path,kind):
    return ff('-i',path,'-map',f'0:{kind}:0','-c','copy','-f','hash','-hash','sha256','-').decode().strip().split('=')[-1]


def vcl_checksum(path):
    # The MP4 muxer may repeat SPS/PPS headers at joins. Check each coded image separately.
    info=ff('-i',path,'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb,filter_units=pass_types=1-5',
            '-f','framehash','-hash','sha256','-').decode()
    return [l.split(',')[5].strip() for l in info.splitlines() if not l.startswith('#')]


def verify_pts(path,n):
    pts=capture('ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,dts',
                '-of','csv=p=0',path).decode().splitlines()
    pairs=[tuple(map(int,line.split(',')[:2])) for line in pts]
    assert len(pairs)==n
    assert sorted(a for a,b in pairs)==list(range(0,n*512,512)), 'Picture timestamps are not contiguous'
    assert all(y[1]>x[1] for x,y in zip(pairs,pairs[1:])), 'Non-monotone decode times'


def assemble(mode, unit, paths, audio_root, out, variant):
    assert mode in ('joined','solo')
    if mode=='joined':
        assert 1 <= len(paths) <= len(FRAME_COUNT)-2, 'Pass pictures from Unit 3 in order'
        end=len(paths)+2
        lengths=[sum(FRAME_COUNT[:2])] + FRAME_COUNT[2:end]
        paths=[audio_root/'Opening-picture.mp4', *paths]
    else:
        assert len(paths)==1 and 3 <= unit <= len(FRAME_COUNT)
        end=unit
        lengths=[FRAME_COUNT[end-1]]
    assert out.suffix=='.mp4' and not out.exists(), f'Use a fresh .mp4 output: {out}'
    if end==5 or (mode=='joined' and end>5):
        assert variant in 'ABC' and len(variant)==1, 'Use --variant A, B or C for cuts with Unit 5'
        suffix=variant
    else:
        suffix=''
    audio=audio_root/((f'Units-01-{end:02d}' if mode=='joined' else f'Unit-{end:02d}')+suffix+'.m4a')
    n=sum(lengths)
    check_audio(audio,n)
    source_hashes=[]
    report={'frames':n,'duration_seconds':n/FPS,'stereo_samples':n*SPF, 'mix':audio.name,'pictures':[]}
    out.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=out.parent) as folder:
        d=Path(folder)
        for i,(p,frames) in enumerate(zip(paths,lengths,strict=True)):
            v=check_picture(p,frames)
            src=vcl_checksum(p)
            assert len(src)==frames,(p,len(src),frames)
            source_hashes.extend(src)
            report['pictures'].append({'file':p.name,'frames':frames,'file_sha256':file_hash(p),
                                       'color':v.get('color_space'),'decode_delay':v['has_b_frames']})
            ff('-i',p,'-map','0:v:0','-c:v','copy','-video_track_timescale','15360',
               '-movie_timescale',RATE,d/f'{i}.mp4')
        playlist=d/'concat.ffconcat'
        playlist.write_text('ffconcat version 1.0\n'+''.join(f'file {i}.mp4\nduration {f/FPS:.9f}\n' for i,f in enumerate(lengths)))
        result=d/'result.mp4'
        ff('-f','concat','-safe','1','-auto_convert','0' if mode=='solo' else '1','-i',playlist,'-i',audio,'-map','0:v:0','-map','1:a:0',
           '-c','copy','-video_track_timescale','15360','-movie_timescale',RATE,'-movflags','+faststart',
           '-map_metadata','-1',result)
        check_picture(result,n)
        check_audio(result,n)
        verify_pts(result,n)
        assert source_hashes==vcl_checksum(result), 'Coded picture data changed'
        report['vcl_hashes_match']=True
        report['aac_stream_sha256']=packet_hash(audio,'a')
        assert report['aac_stream_sha256']==packet_hash(result,'a')
        ff('-threads','2','-i',result,'-map','0:v:0','-map','0:a:0','-f','null','-')
        report['full_decode']=True
        report['output_sha256']=file_hash(result)
        result.replace(out)
    out.with_suffix('.mux.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('mode',choices=('joined','solo'))
    arg.add_argument('--unit',type=int,default=3)
    arg.add_argument('--variant',choices=('A','B','C'),default='')
    arg.add_argument('--assets',type=Path,default=HERE)
    arg.add_argument('-o','--output',type=Path,required=True)
    arg.add_argument('picture',nargs='+',type=Path)
    a=arg.parse_args()
    assemble(a.mode,a.unit,a.picture,a.assets,a.output,a.variant)
