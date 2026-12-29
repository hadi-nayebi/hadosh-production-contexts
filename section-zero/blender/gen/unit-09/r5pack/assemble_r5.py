#!/usr/bin/env python3
r"""Assemble a fresh Direction Unit 9 from complete verified picture reels or a checked standalone.

Run beside assemble09.py, assemble_r4.py, render_stamp09.py and cumulative_audio.py.
Use FFmpeg 7.1.6 with libx264, Python 3.12, NumPy and 3 GB free on the output volume.

    python3 -B assemble_r5.py --reels ../cache --prefix ../Through08.mp4 \
      --audio08 ../unit08/filmwork/audio --phone04 ../Direction-Units-01-09-R4-Review.mp4 \
      --out ../new-assembly

Replace --reels with --unit path/to/standalone.mp4 to assemble a known good export.
The master is the finishing source. The review alone re-encodes the final open
compression group of the preceding unit, starting at a verified keyframe.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import assemble09 as base
import assemble_r4 as film
import render_stamp09 as stamp
from assemble_r4 import FF, MUX, LEAD, LIMIT, clock, load, need, run, sha

ROOT = Path(__file__).resolve().parent
AUDIO = ROOT/'filmwork/audio'
SPEC = ROOT/'filmwork/unit9-build/spec'
PRIOR = '8ff4b507ab0f74128203fec4700d986ac9305ad982140ca9a4960980b844dfcc'
PHONE = '76c14d935c53363af9e6bd21366bd86d30defbdb93b95d659be0c220aa0ef13f'
FIRST = 22107462
START = time.monotonic()
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')


def log(message):
    print(f'{time.monotonic()-START:6.1f}s  {message}', flush=True)


def record(path, value):
    with path.open('x') as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write('\n')


def checked_json(script, *args):
    return json.loads(run(sys.executable, '-B', ROOT/script, *args))


def timeline():
    doc = load(SPEC/'timing.json')
    n = base.frames09()
    need(n>=150 and doc['sample_rate']==48000, 'Timeline is too short or uses another rate')
    need(sha(SPEC/'timing.json')==sha(AUDIO/'timing.json'), 'Audio and visual timing differ')
    mix = load(AUDIO/'mix09.json')
    need((mix['frames'], mix['samples'], mix['music']['first_sample'],
          mix['music']['last_sample_exclusive'])==(n, n*1600, FIRST, FIRST+n*1600), 'Score clock')
    return n


def audio_chain(prefix, audio08, stage, n):
    log('Restoring continuous score at the transition')
    wav = stage/'Bridge-08-09.wav'
    bridge = checked_json('filmwork/audio/bridge09.py', audio08, wav, '--prior-frames', 360)
    need(bridge['sha256']==sha(wav) and bridge['first_unit9_sample']==576000 and
         bridge['joined_samples']==(n+360)*1600 and bridge['speech_samples_changed']==0,
         'Wrong bridge length, dialogue placement or identity')
    record(stage/'bridge.json', bridge)
    sound = stage/'Cumulative.m4a'

    def verify(target, *options):
        result = checked_json('cumulative_audio.py', prefix, wav, target, '--source-sha', PRIOR,
                              '--bridge-sha', bridge['sha256'], *options)
        need(result['frames']==n+LEAD and result['pcm_identity_verified'] and
             result['packet_identity_verified'], 'Cumulative audio check')
        return result

    encoded = verify(sound)
    record(stage/'sound.json', encoded)
    return sound, verify, encoded


def existing(unit, dest, n):
    """Accept either run.py's MP4 clock or the archived reel clock."""
    base.movie(unit,n)
    v = base.probe(unit,'v:0')
    if v['time_base']=='1/90000':
        shutil.copyfile(unit,dest)
        need(sha(unit)==sha(dest), 'Standalone changed during copy')
    else:
        run(*FF,'-i',unit,'-map','0:v:0','-map','0:a:0','-c','copy',*MUX,dest)
        for sel in ('v:0','a:0'):
            source = [r.sha256 for r in film.packets(unit,sel)]
            muxed = [r.sha256 for r in film.packets(dest,sel)]
            need(source==muxed, 'Standalone packets changed during remux')
    film.video(dest,n,2)


def seam(master):
    """Inspect the two decoded frames immediately adjacent to the Unit 8 cut."""
    import numpy as np
    rgb = run(*FF,'-ss',clock(LEAD-1),'-i',master,'-map','0:v:0','-frames:v','2',
              '-threads','1','-pix_fmt','rgb24','-f','rawvideo','-')
    pair = np.frombuffer(rgb,np.uint8).reshape(2,720,1280,3)
    change = float(np.abs(pair[1].astype(np.int16)-pair[0]).mean())
    need(0<change<5, 'Duplicate or discontinuous entrance')
    return round(change,8)


def reels(cache, dest, scratch, n):
    settings = stamp.verify(cache)
    need(settings==film.PROFILE, 'Use four samples, 100% size and glow')
    paths = sorted(cache.glob('[0-9][0-9][0-9][0-9][0-9].mp4'))
    parts, rows, head = [], [], None
    for p in paths:
        first = len(rows)+1
        count = int(base.probe(p, 'v:0')['nb_frames'])
        need(int(p.stem)==first and count>0, 'Check gap or overlap at '+p.name)
        stamp.interval(p, first, first+count-1)
        part, ex = film.video(p, count, 2)
        need(head in (None, ex), 'Incompatible reel '+p.name)
        head = ex
        rows.extend(film.shifted(part, first-1))
        parts.append(load(p.with_suffix('.interval.json')))
    need(len(rows)==n, f'Got {len(rows)} pictures for {n} frames')
    # Disable automatic SPS/PPS insertion. A common header is verified above.
    listing = scratch/'reels.ffconcat'
    film.write_list([(p,0,r['last']-r['first']+1,r['last']-r['first']+1)
                     for p,r in zip(paths,parts)], listing, 2)
    run(*FF, '-copyts','-f','concat','-safe','0','-auto_convert','0','-i', listing,
        '-threads','1','-i', AUDIO/'Unit-09.wav','-map','0:v:0','-map','1:a:0',
        '-c:v','copy','-c:a','aac','-ar','48000','-ac','2','-b:a','320k', *MUX, dest)
    actual, ex = film.video(dest, n, 2)
    need(ex==head and rows==actual, 'Reels changed in standalone mux')
    return dict(settings=settings, render_inputs_sha256=sha(cache/'render-inputs.json'),
                reels=parts, matched_packets=n)


def join_picture(prior, prior_n, stop, tail, tail_n, b, audio, dest, scratch):
    """Copy both compressed pictures exactly, replacing sound with the new joined AAC."""
    old, headers = film.video(prior, prior_n, b)
    more, next_headers = film.video(tail, tail_n, b)
    need(headers==next_headers, 'Incompatible AVC headers')
    need(stop==prior_n or old[stop].flags.startswith('K'), 'Partial compression group')
    listing = scratch/'join.ffconcat'
    film.write_list([(prior,0,stop,prior_n),(tail,0,tail_n,tail_n)], listing, b)
    run(*FF,'-copyts','-f','concat','-safe','0','-auto_convert','0','-i',listing,
        '-threads','1','-i',audio,'-map','0:v:0','-map','1:a:0','-c','copy',*MUX,dest)
    after, final = film.video(dest, stop+tail_n, b)
    need(final==headers and after==old[:stop]+film.shifted(more,stop),
         'Video packet or timestamp mismatch at assembly')
    return dict(protected_picture_packets=stop, appended_picture_packets=tail_n,
                matched_picture_packets=len(after), avc_extradata_sha256=headers.split(':')[-1])


def picture_digest(src, start, n, patch=None):
    """Hash raw 4:2:0 pictures and optionally write the new lossless tail in one decode."""
    cmd = [*FF,'-ss',clock(start),'-i',src]
    if patch:
        cmd += ['-map','0:v:0','-frames:v',str(n),'-an',
                '-vf','setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
                '-c:v','libx264','-threads','4',
                '-pix_fmt','yuv420p','-preset','veryfast','-qp','0','-color_primaries','bt709',
                '-color_trc','bt709','-colorspace','bt709','-video_track_timescale','90000',patch]
    cmd += ['-map','0:v:0','-frames:v',str(n),'-an','-pix_fmt','yuv420p','-threads','1',
            '-f','rawvideo','-']
    count = 0
    digest = hashlib.sha256()
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as process:
        while data:=process.stdout.read(1048576):
            count += len(data)
            digest.update(data)
        need(process.wait()==0 and count==n*1280*720*3//2, 'Wrong picture count or decode error')
    return digest.hexdigest()


def phone_copy(old, master, sound, dst, total, scratch):
    prior_count = int(base.probe(old,'v:0')['nb_frames'])
    rows, headers = film.video(old, prior_count, 2)
    stop = max(i for i,r in enumerate(rows[:LEAD+1]) if r.flags.startswith('K'))
    need(stop>=LEAD-300 and rows[stop].pts==stop*3000, 'Unrecognized review prefix')
    # Reserve space for all mux tables and metadata. Take the changed images from
    # the lossless master, never from the previous phone encode.
    budget = LIMIT-sum(r.size for r in rows[:stop])-sound.stat().st_size-1300000
    tail = scratch/'review-new.mp4'
    # The R4 helper subtracts LEAD from both arguments. Supply joined-film
    # coordinates so its reported frame numbers refer to the joined output.
    report = film.encode_patch(master, LEAD+stop, LEAD+total, tail, 'phone', budget, headers)
    result = join_picture(old, prior_count, stop, tail, total-stop, 2, sound, dst, scratch)
    need(dst.stat().st_size<=LIMIT, 'Review exceeds delivery budget')
    return dict(**result, reencoded_joined_frames_1based=[stop+1,total], maxrate=report['maxrate'],
                mean_y_ssim=report['mean_y_ssim'],
                lowest_joined_frames_1based=report['lowest_unit_frames_1based'])


def lead_in(unit, dest, n):
    """Make a separate five-second diagnostic with exact pixels and the standalone sound."""
    start = n-150
    run(*FF, '-ss',clock(start),'-i',unit,'-threads','1','-i',AUDIO/'Unit-09.wav',
        '-map','0:v:0','-map','1:a:0','-af',f'atrim=start_sample={start*1600},asetpts=PTS-STARTPTS',
        '-vf','setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-c:v','libx264','-threads','2','-preset','veryfast','-qp','0','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-c:a','aac','-ar','48000','-ac','2','-b:a','320k',*MUX,dest)
    base.movie(dest,150)
    need(film.decode_hash(dest,0,150)==film.decode_hash(unit,start,150), 'Lead differs')
    return dict(local_frames_1based=[start+1,n], pictures=150, insert_in_master=False)


def build(unit, cache, prefix, audio08, phone04, out):
    need(not out.exists(), 'Use a new output directory')
    need(sha(prefix)==PRIOR and sha(phone04)==PHONE, 'Use the verified prefix and R4 review')
    n = timeline()
    total = LEAD+n
    inputs = stamp.sources()
    out.parent.mkdir(exist_ok=True, parents=True)
    tmp = Path(tempfile.mkdtemp(prefix='assembly-',dir=out.parent))
    stage = tmp/'result'
    stage.mkdir()
    standalone = stage/'Direction-Unit-09-R5.mp4'
    master = stage/'Direction-Units-01-09-R5.mp4'
    review = stage/'Direction-Units-01-09-R5-Review.mp4'
    lead = stage/'Direction-Unit-09-R5-Lead.mp4'
    report = dict(assembler_sha256=sha(Path(__file__)), frames=n, joined_frames=total,
                  prefix_sha256=PRIOR, prior_review_sha256=PHONE,
                  next_joined_frame_1based=total+1, next_score_sample_48khz=FIRST+n*1600,
                  ffmpeg=run('ffmpeg','-version').decode().splitlines()[0])
    try:
        log(f'Verifying standalone on a {n}-frame clock')
        if unit:
            existing(unit,standalone,n)
            report['input_unit_sha256']=sha(unit)
        else:
            report['intervals']=reels(cache,standalone,tmp,n)
        base.movie(standalone,n)
        mix = checked_json('filmwork/audio/mix09.py','--verify','--film',standalone)
        record(stage/'standalone-sound.json', mix)
        sound, verify, encoded = audio_chain(prefix,audio08,stage,n)
        log('Encoding only the new pictures for the lossless master')
        patch = tmp/'master-new.mp4'
        pixels = picture_digest(standalone,0,n,patch)
        log('Copying and checking every protected packet')
        report['master'] = join_picture(prefix, LEAD, LEAD, patch, n, 0, sound, master, tmp)
        need(picture_digest(master,LEAD,n)==pixels,
             'Decoded standalone pictures differ from the master')
        report['master']['mean_delta_8_to_9_rgb_255']=seam(master)
        report['master']['verified_decoded_tail']=n
        report['master']['tail_yuv420p_sha256']=pixels
        patch.unlink()
        log('Encoding and checking the review against the master')
        report['review']=phone_copy(phone04,master,sound,review,total,tmp)
        for key, target in [('master',master),('review',review)]:
            log('Auditing cumulative audio in '+key)
            check = verify(target, '--verify')
            need(check['audio_packet_manifest_sha256']==encoded['audio_packet_manifest_sha256'],
                 'Joined audio changed during mux')
            record(stage/(key+'-audio.json'), check)
        report['lead']=lead_in(standalone, lead, n)
        report['films']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size,
                                      frames=length) for p,length in
                         [(standalone,n),(master,total),(review,total),(lead,150)]}
        need(timeline()==n and stamp.sources()==inputs, 'Sources changed during assembly')
        record(stage/'assembly.json', report)
        need(not out.exists(), 'Destination appeared during assembly')
        stage.rename(out)
        log(f'Checked and saved {out}')
    except Exception:
        print(f'Incomplete. Diagnostic files retained under {tmp}', file=sys.stderr)
        raise
    else:
        shutil.rmtree(tmp)
    return report


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--unit',type=Path)
    group.add_argument('--reels',type=Path,dest='cache')
    for name in ['prefix','audio08','phone04','out']:
        p.add_argument('--'+name,type=Path,required=True)
    build(**{k:v.resolve() if v else None for k,v in vars(p.parse_args()).items()})
