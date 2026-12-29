"""Frame-exact Chapter 1 sound excerpts. No range seeks, gain or codec changes."""
import hashlib
import os
import re
import subprocess
import tempfile
import wave
from pathlib import Path

from timeline import digest, seal, valid


MIX = 'audio/Mix-01-04.flac'
SOURCE_SHA = 'e2453fcbc0baae922ee54f3f36927036caa5b9694b0c3ca0ef498f8f5f1c98fb'
# Complete, interleaved signed 24-bit little-endian signal of the approved mix.
PCM_SHA = '3ba7260f87d8d0b2566e2873aeb337d4e569ef792452d2304ba1754c508890cf'
RATE, BYTES, SPF = 48000, 6, 1600
LENGTHS = (1356, 2748, 4084, 1962)


def _range(p, first, last, unit):
    if (p.data.get('mix') != MIX or p.fps != 30 or p.spf != SPF or
            p.data['audio_hz'] != RATE or p.length != sum(LENGTHS) or
            p.offset != {1:0, 2:1356, 3:4104, 4:8188} or
            tuple(u['frames'] for u in p.units.values()) != LENGTHS):
        raise ValueError('Expected the locked Chapter 1 mix and frame clock')
    if unit is not None:
        if str(unit) not in ('1','2','3','4'):
            raise ValueError('Expected unit 1 to 4')
        unit = int(unit)
    if any(not re.fullmatch(r'[0-9]+(?::[0-9]{1,2}){0,2}', str(t)) for t in (first, last)):
        raise ValueError('Use frame numbers or MM:SS:FF')
    start, end = p.frame(first), p.frame(last)
    offset = 0 if unit is None else p.offset[unit]
    limit = p.length if unit is None else p.units[unit]['frames']
    if end < start or end > limit:
        raise ValueError('Invalid inclusive range for this clock')
    return start + offset, end + offset, unit


def _extract(source, stage, first_byte, stop_byte):
    """Decode from sample zero, verify the whole signal and retain only the requested bytes."""
    signal, selected = hashlib.sha256(), hashlib.sha256()
    pos = 0
    cmd = ['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(source),
           '-map','0:a:0','-c:a','pcm_s24le','-f','s24le','pipe:1']
    with wave.open(str(stage), 'wb') as target:
        target.setparams((2, 3, RATE, (stop_byte-first_byte)//BYTES, 'NONE', 'not compressed'))
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            try:
                while data := process.stdout.read(65536 * BYTES):
                    signal.update(data)
                    end = pos + len(data)
                    if end > first_byte and pos < stop_byte:
                        part = data[max(0, first_byte-pos):stop_byte-pos]
                        target.writeframesraw(part)
                        selected.update(part)
                    pos = end
            finally:
                process.stdout.close()
            if process.wait() != 0:
                raise ValueError('FLAC decoding failed')
    if pos != sum(LENGTHS)*SPF*BYTES or signal.hexdigest() != PCM_SHA:
        raise ValueError('Decoded signal differs from approved Chapter 1')
    return selected.hexdigest()


def _verify(path, count, expected):
    actual = hashlib.sha256()
    with wave.open(str(path), 'rb') as wav:
        if ((wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes(),
             wav.getcomptype()) != (2, 3, RATE, count, 'NONE') or path.stat().st_size != 44+count*BYTES):
            raise ValueError('Invalid stereo WAV format or sample count')
        while data := wav.readframes(65536):
            actual.update(data)
    if actual.hexdigest() != expected:
        raise ValueError('Excerpt differs from the selected PCM')


def listen(p, first, last, unit=None):
    """Write a deterministic WAV for an inclusive frame range under the studio lock."""
    a, b, unit = _range(p, first, last, unit)
    start, stop = (a-1)*SPF, b*SPF
    source = p.root/MIX
    if digest(source) != SOURCE_SHA:
        raise ValueError('Chapter 1 FLAC does not match approved R5')
    folder = p.out/'listen'
    if folder.resolve() != p.root/'out'/'listen':
        raise ValueError('Refusing redirected output directory')
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder/f'{a:05d}-{b:05d}.wav'
    receipt = Path(str(dest)+'.receipt')
    if any(f.is_symlink() or (f.exists() and not f.is_file()) for f in (dest,receipt)):
        raise ValueError('Refusing redirected or non-file output')
    reuse = dest.exists() or receipt.exists()
    if reuse and not valid(dest):
        raise ValueError('Unexpected or modified excerpt. Move the WAV and receipt aside first.')
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)/dest.name
        pcm_sha = _extract(source, stage, start*BYTES, stop*BYTES)
        _verify(stage, stop-start, pcm_sha)
        sha = digest(stage)
        if reuse:
            if digest(dest) != sha:
                raise ValueError('A different excerpt occupies this range')
        else:
            seal(stage)
            # Link only into absent names. Never replace unrelated work.
            os.link(stage, dest)
            try:
                os.link(Path(str(stage)+'.receipt'), receipt)
            except OSError:
                if dest.exists() and dest.samefile(stage):
                    dest.unlink()
                raise
        if not valid(dest) or digest(dest) != sha:
            raise ValueError('Could not verify published WAV')
    return dict(path=dest.relative_to(p.root).as_posix(), unit=unit, joined=[a,b],
                first_sample=start, end_sample_exclusive=stop, samples_per_channel=stop-start,
                channels=2, rate_hz=RATE, bits=24, source_sha256=SOURCE_SHA,
                sha256=sha, pcm_sha256=pcm_sha, reused=reuse)
