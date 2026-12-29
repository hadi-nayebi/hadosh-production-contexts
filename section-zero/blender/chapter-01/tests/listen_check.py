"""Independent extraction checks in a private temporary project.

Run python3 tests/listen_check.py from the Chapter 1 directory.
The reference is the entire 32-bit decode repacked to 24 bits, verified
against the original FLAC STREAMINFO checksum. It never seeks or trims.
"""
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audition
from timeline import Production, ROOT, digest, seal, valid


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def reference(path):
    with path.open('rb') as f:
        header = f.read(42)
    check(header[:8] == b'fLaC\x00\x00\x00\x22', 'Missing STREAMINFO')
    fields = int.from_bytes(header[18:26], 'big')
    check((fields>>44, (fields>>41 & 7)+1, (fields>>36 & 31)+1, fields & (2**36-1))
          == (48000, 2, 24, 16240000), 'Different FLAC clock')
    raw = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1',
              '-i',str(path),'-map','0:a:0','-c:a','pcm_s32le','-f','s32le','-'])
    check(len(raw)==16240000*8 and not any(raw[::4]), 'Expected lossless 24-bit values')
    pcm = bytearray(16240000*6)
    for i in range(3):
        pcm[i::3] = raw[i+1::4]
    check(hashlib.md5(pcm, usedforsecurity=False).digest()==header[26:42],
          'Reference decoder disagrees with original FLAC checksum')
    return memoryview(pcm)


def run(root, full):
    for path in [*ROOT.glob('*.py'), ROOT/'chapter.json',
                 *(ROOT/'inputs'/name for name in ('controls.json','cues.json','assets.json'))]:
        copy = root/path.relative_to(ROOT)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, copy)
    source = root/'audio/Mix-01-04.flac'
    source.parent.mkdir()
    source.symlink_to(ROOT/'audio/Mix-01-04.flac')
    pcm = reference(source)
    p = Production(root)
    checks, negative = [], []
    def verify(unit, first, last, a, b, cli=False):
        now = time.monotonic()
        if cli:
            cmd = [sys.executable,'-B','studio.py','listen',str(first),str(last)]
            if unit is not None:
                cmd += ['--unit',str(unit)]
            result = json.loads(subprocess.check_output(cmd, cwd=root))
        else:
            result = audition.listen(p, str(first), str(last), unit)
        elapsed = round(time.monotonic()-now,3)
        start, stop = (a-1)*1600, b*1600
        check(result['joined']==[a,b] and result['unit']==unit and
              result['first_sample']==start and result['end_sample_exclusive']==stop and
              result['samples_per_channel']==stop-start, 'Clock mismatch')
        target = root/result['path']
        check(target==root/'out/listen'/f'{a:05d}-{b:05d}.wav' and valid(target), 'Output receipt')
        expected = pcm[start*6:stop*6]
        with target.open('rb') as f:
            fields = struct.unpack('<4sI4s4sIHHIIHH4sI', f.read(44))
            check(fields==(b'RIFF',36+len(expected),b'WAVE',b'fmt ',16,1,2,48000,
                           288000,6,24,b'data',len(expected)), 'Wrong WAV format or length')
            for i in range(0,len(expected),960000):
                check(f.read(960000)==expected[i:i+960000], 'Sample difference or extra tail')
            check(not f.read(1), 'Unrequested tail')
        check(hashlib.sha256(expected).hexdigest()==result['pcm_sha256']
              and digest(target)==result['sha256'], 'Wrong returned digests')
        checks.append(dict(unit=unit, joined=[a,b], samples=stop-start, exact=True, cli=cli,
                           reused=result['reused'], sha256=result['sha256'], seconds=elapsed))
        return target

    # Identical requests to the seven master and eight unit probes in audio_audit.py.
    for start in (1,1342,4089,4090,4091,8174,10121):
        verify(None, start, start+29, start, start+29)
    for unit, (offset, duration) in enumerate(((0,1356),(1356,2748),(4104,4084),(8188,1962)),1):
        for start in (1,duration-29):
            verify(unit, start, start+29, offset+start, offset+start+29, cli=(unit==3 and start==1))
    check(len(checks)==15, 'Missing seek windows')
    verify(None, '0:00:00', '0:00:00', 1, 1, cli=True)
    verify(None, '05:38:09', '05:38:09', 10150, 10150)
    verify(3, '00:00', '00:00:29', 4105, 4134)
    check(checks[-1]['reused'] and checks[-1]['sha256']==checks[11]['sha256'], 'Repeated export')
    dest = verify(None, 4104, 4105, 4104, 4105)
    if full:
        verify(None, 1, 10150, 1, 10150)

    def reject(name, a='4104', b='4105', unit=None):
        try:
            audition.listen(p, a, b, unit)
        except ValueError:
            negative.append(name)
            return
        raise AssertionError('Accepted '+name)

    for name, a, b, u in [('zero','0','1',None), ('reversed','35','34',None),
                         ('past end','10150','10151',None), ('outside unit','4084','4085',3),
                         ('unknown unit','1','1',5), ('negative','-1','2',None),
                         ('timecode','00:60:00','02:00',None), ('frames','1','0:00:30',None),
                         ('fraction','1.0','2',None), ('empty','','2',None)]:
        reject(name, a, b, u)
    p.offset[3]+=1
    reject('clock shifted')
    p.offset[3]-=1
    p.data['mix']='other.flac'
    reject('unpinned input path')
    p.data['mix']='audio/Mix-01-04.flac'
    receipt = Path(str(dest)+'.receipt')
    receipt.unlink()
    reject('missing receipt')
    seal(dest)
    dest.write_bytes(b'private work')
    reject('modified WAV')
    seal(dest)
    reject('different WAV with valid receipt')
    check(dest.read_bytes()==b'private work','Overwrote changed output')
    dest.unlink()
    reject('orphan receipt')
    dest.symlink_to(source)
    reject('linked output')
    dest.unlink()
    receipt.unlink()
    receipt.symlink_to(source)
    reject('linked receipt')
    receipt.unlink()
    temp = root/'safe'
    dest.parent.rename(temp)
    dest.parent.symlink_to(temp, target_is_directory=True)
    reject('linked folder')
    dest.parent.unlink()
    temp.rename(dest.parent)
    with patch.object(audition, 'PCM_SHA', '0'*64):
        reject('decoded checksum disagreement')
    check(not dest.exists() and not receipt.exists(), 'Failed validation published a file')
    source.unlink()
    source.write_bytes(b'corrupt FLAC')
    reject('changed source')
    return dict(reference='32-bit decode repacked and matched to FLAC STREAMINFO MD5',
                reference_sha256=hashlib.sha256(pcm).hexdigest(), exact_blender_ranges=15,
                ranges=checks, rejected=negative)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true',help='Include the entire 97.44 MB WAV')
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        report=run(Path(folder),parser.parse_args().full)
    print(json.dumps(report, indent=2))
