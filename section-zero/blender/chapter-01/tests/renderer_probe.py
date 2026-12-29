"""Read-only check of the first Unit 2 base image on a candidate Blender runtime.

Use the unchanged supplied 02-base.blend to isolate runtime differences. This
probe deliberately bypasses source regeneration and all production caches.
A raw mismatch exits 2. Run the separate full build only after investigation.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = 'c93c4cf970ed91008f4d2e94127b4b08c6a67eb116babcb824ec8e2a167d38ad'
RENDER = """
import bpy, json, sys
s = bpy.context.scene
if any(l.is_missing for l in bpy.data.libraries):
    raise RuntimeError('Missing Blender library')
r = s.render
r.use_sequencer = r.use_border = r.use_crop_to_border = False
r.image_settings.file_format = 'PNG'
r.image_settings.color_depth = '8'
r.image_settings.color_mode = 'RGBA'
r.resolution_percentage = 100
r.threads_mode = 'FIXED'
r.threads = int(sys.argv[-2])
r.use_persistent_data = r.use_placeholder = False
s.frame_set(1)
r.filepath = sys.argv[-1]
print('PROBE ' + json.dumps(dict(version=bpy.app.version_string,
      build=bpy.app.build_hash.decode(), samples=s.cycles.samples,
      threads=r.threads, device=s.cycles.device, engine=r.engine,
      denoise=s.cycles.use_denoising, transform=s.view_settings.view_transform,
      seed=s.cycles.seed)), flush=True)
bpy.ops.render.render(write_still=True)
"""

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def rgb(path):
    with Image.open(path) as image:
        if image.size != (1280, 720):
            raise ValueError('Expected the full 1280 x 720 base picture')
        return np.array(image.convert('RGB'), dtype=np.int16)

def checksum(pixels):
    return hashlib.sha256(pixels.astype('uint8').tobytes()).hexdigest()

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--threads', type=int, default=6)
    cli.add_argument('--blender', default='blender')
    cli.add_argument('--reference-png', type=Path)
    cli.add_argument('--scene', type=Path, help='Optional comparison scene such as Picture-02-GEN.blend')
    args = cli.parse_args()
    scene = (args.scene or ROOT/'out/02-base.blend').resolve(strict=True)
    original = sha(scene)
    if not args.scene and original != json.loads(scene.with_suffix('.source.json').read_text())['hash']:
        raise RuntimeError('Base scene has been modified')
    if not 1 <= args.threads <= 1024:
        cli.error('Invalid thread count')
    ref = rgb(args.reference_png) if args.reference_png else None
    if ref is not None and checksum(ref) != EXPECTED:
        raise ValueError('Wrong archival reference image')
    binary = Path(shutil.which(args.blender) or args.blender).resolve(strict=True)
    report = dict(scene=scene.name, scene_sha256=original, executable_sha256=sha(binary),
                  archive_rgb_sha256=EXPECTED, unit=2, local_frame=1, joined_frame=1357)
    cpu = Path('/proc/cpuinfo')
    if cpu.exists():
        info = dict(row.split(':',1) for row in cpu.read_text().split('\n\n')[0].splitlines() if ':' in row)
        report['cpu'] = {k.strip(): v.strip() for k,v in info.items() if k.strip() in ('model name','flags')}
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp)/'probe.png'
        start = time.monotonic()
        result = subprocess.run([str(binary),'-b','--factory-startup','--disable-autoexec',
            '-t',str(args.threads),str(scene),'--python-exit-code','1','--python-expr',RENDER,
            '--',str(args.threads),str(image)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors='replace', env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        report['elapsed_seconds'] = round(time.monotonic()-start,3)
        if result.returncode or not image.is_file():
            raise RuntimeError(result.stdout[-2000:])
        report['renderer'], = [json.loads(line[6:]) for line in result.stdout.splitlines() if line.startswith('PROBE ')]
        pixels = rgb(image)
    if sha(scene) != original:
        raise RuntimeError('Scene changed during test')
    report['actual_rgb_sha256'] = checksum(pixels)
    report['exact'] = report['actual_rgb_sha256'] == EXPECTED
    if ref is not None:
        err = np.abs(ref-pixels).max(axis=2)
        y,x = np.unravel_index(err.argmax(),err.shape)
        report.update(changed_pixels=int((err>0).sum()), one_level=int((err==1).sum()),
                      max_channel_error=int(err.max()))
        if err.max():
            report.update(worst_xy=[int(x),int(y)], reference_rgb=ref[y,x].tolist(), actual_rgb=pixels[y,x].tolist())
    print(json.dumps(report, indent=2))
    return 0 if report['exact'] else 2

if __name__ == '__main__':
    sys.exit(main())
