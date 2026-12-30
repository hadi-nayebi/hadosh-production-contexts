"""Encode the full listening copy once, then check every presentation timestamp and encoded payload."""
import argparse
import hashlib
import json
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
if __package__:
    from . import HERE, read, clock, require, wav_hash
else:
    from __init__ import HERE, read, clock, require, wav_hash


def probe(path):
    args = ['ffprobe', '-loglevel', 'error', '-select_streams', 'a:0', '-show_streams',
            '-show_packets', '-show_entries', 'stream=codec_name,duration_ts,time_base,start_pts,channels:packet=pts,duration',
            '-of', 'json', str(path)]
    doc = json.loads(sp.check_output(args))
    return doc['streams'][0], doc['packets']


def prepare(source, out):
    spec, block, count = clock()
    key = wav_hash(source)
    require(key == read('mix.json')['pcm_sha256'] == read('stems.json')['pcm_sha256']
            and not read('gain.json'), 'Use lossless export for sound revisions')
    packet = 1024
    priming = packet
    tail = count % packet or packet
    packets = (count+packet-1)//packet+1
    ff = ['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-threads', '1']
    with TemporaryDirectory(dir=out.parent) as temp:
        target=Path(temp)/'listen.m4a'
        sp.run(ff+['-i',str(source),'-map','0:a:0','-map_metadata','-1',
                   '-c:a','aac','-b:a','320k','-ar','48000','-movie_timescale','48000',
                   '-avoid_negative_ts','disabled','-movflags','+faststart',str(target)],check=True)
        meta, rows = probe(target)
        require(meta['time_base'] == '1/48000' and meta['duration_ts'] == count and
                meta['start_pts'] == 0 and meta['channels'] == 2, 'Audio duration or sample clock changed')
        require(len(rows) == packets and all(p['pts'] == j*packet-priming for j,p in enumerate(rows)) and
                all(p['duration'] == packet for p in rows[:-1]) and rows[-1]['duration'] == tail,
                'Packet presentation times changed')
        sha = sp.check_output(ff+['-i',str(target),'-map','0:a:0','-c:a','copy',
                                    '-f','hash','-hash','sha256','-']).decode().strip()
        receipt = dict(pcm_sha256=key,packets=packets, pre_skip=priming, final_packet=tail, duration=count, payload=sha,
                       file_sha256=hashlib.sha256(target.read_bytes()).hexdigest())
        target.replace(out)
    return receipt


def verify_film(path, require_pcm=False):
    spec, _, count = clock()
    master = HERE / 'Chapter2.wav'
    expected = wav_hash(master)
    require(expected == read('mix.json')['pcm_sha256'], 'Listening master was modified')
    meta, rows = probe(path)
    require(meta['time_base'] == '1/48000' and meta['duration_ts'] == count and
            meta['start_pts'] == 0 and meta['channels'] == 2, 'Unexpected chapter duration')
    args = ['ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-threads', '1', '-i', str(path), '-map', '0:a:0']
    if meta['codec_name'] == 'aac':
        require(not read('gain.json') and expected == read('stems.json')['pcm_sha256'],
                'Use lossless master or freshly encode the edited sound')
        payload = sp.check_output(args + ['-c:a', 'copy','-f','hash','-hash','sha256','-']).decode().strip()
        packet=read('packets.json')
        require(payload == packet['payload'] and expected == packet['pcm_sha256'], 'Wrong AAC source or payload')
        require(len(rows)==packet['packets'] and all(r['pts']==j*1024-packet['pre_skip']
                for j,r in enumerate(rows)) and all(r['duration']==1024 for r in rows[:-1]) and
                rows[-1]['duration']==packet['final_packet'], 'Changed AAC time map')
    import numpy as np
    import wave
    nbytes = 4 * spec['rate']
    with wave.open(str(master),'rb') as master, sp.Popen(args+['-f','s16le','-'],stdout=sp.PIPE) as decoder:
        offset = different = worst = square = power = 0
        first = last = peak = None
        try:
            while offset < count:
                n = min(spec['rate'], count - offset)
                expected_block = np.frombuffer(master.readframes(n), '<i2').reshape(-1,2).astype('i8')
                test = np.frombuffer(decoder.stdout.read(4*n),'<i2').reshape(-1,2)
                require(len(test) == n, 'Short decoded audio')
                diff = np.abs(test - expected_block)
                power += int((expected_block**2).sum())
                square += int((diff**2).sum())
                changed = np.flatnonzero(diff.max(axis=1))
                if len(changed):
                    if first is None: first = offset + int(changed[0])
                    last = offset + int(changed[-1])
                    different += len(changed)
                if int(diff.max()) > worst:
                    worst = int(diff.max())
                    peak = offset + int(diff.argmax()) // 2
                offset += n
            trailing = decoder.stdout.read()
            require(decoder.wait() == 0 and len(trailing)%4 == 0, 'Decode failed')
        except BaseException:
            decoder.kill()
            raise
    padding = len(trailing)//4
    require(padding == ((-count)%1024 if meta['codec_name'] == 'aac' else 0), 'Unexpected codec padding')
    require(not require_pcm or different == 0, 'Lossless master changed')
    return dict(codec=meta['codec_name'], samples_per_channel=offset,
                ignored_after_declared_duration=padding, first_changed=first, last_changed=last,
                changed_stereo_samples=different, peak_error_s16=worst, peak_at=peak,
                root_mean_squared_error_s16=(square/(offset*2))**.5,
                snr_db=round(10*np.log10(power/square),3) if square else None)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--encode',action='store_true')
    p.add_argument('--verify',type=Path)
    p.add_argument('--exact',action='store_true')
    a = p.parse_args()
    if a.encode:
        r = prepare(HERE/'Chapter2.wav', HERE/'media/Listening.m4a')
        (HERE/'packets.json').write_text(json.dumps(r,indent=2)+'\n')
        print(r)
    if a.verify:
        print(json.dumps(verify_film(a.verify,a.exact),indent=2))
