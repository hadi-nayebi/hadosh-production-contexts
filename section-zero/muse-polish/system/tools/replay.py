"""Build the review cut beside a pinned Muse system checkout without modifying it.

python3 -B tools/replay.py /path/to/42fbe55/system /path/to/new-system
The destination is a media-free review checkout. Use the original scenes/assets
with the comparison tests. This is a one-cut migration, not a live updater.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parents[1]
PIN = '42fbe55c581560d250e96b0d7735e701350ec73c'
# The source of truth includes all files used in the reference resolution.
SOURCE = {
    "capture/review-overlay.js": "6fef85ad6c2c3d0f8625db6889cfe6c915fba16b349c4d4d6f19567b832505f8",
    "capture/scene_include.py": "5758dde49f193efc20763d07b45db496de2e88449cc88d271d3bd5d21c731bf6",
    "capture/scene_sequence.py": "dd02e83b8301306cc63b9f1aebd42ba14eb1efbfdec8b05dfeaeabd4721cf5b9",
    "compiler/v2/audio.js": "ebc47e66980ca6bfa8e0a2b81edcba436c4c5eaa7d1e767e80997c677c7f0d0f",
    "compiler/v2/live.js": "40e6ebb9e21718a516c2e55cca695c5b471e480a34fae2a9d1b688f758d9b78b",
    "compiler/v2/player.html": "89da61949efd3f8a770bc4d5cb0bfec6b07a13572088e40474d60a78515582b7",
    "compiler/v2/player.js": "952335cc3ec647d389b9a8452fc9cb8d5d89f6689ab0d0bbd2468829189806cf",
    "scenes/objects/_index.json": "0cbf834e73ed037c5fc39b8632c51b66618909d9a7b9e752862be6713688392c",
    "scenes/objects/u02-size-key-canoe.json": "0bc7cc3c61406f17793e7f08b95c18d8c653428685aadab49277cb727f578711",
    "scenes/objects/u02-size-key-galleon.json": "855657081665aa699adbaa4ed365d1c6b137642a14e6ee7e3755d705ef53ddd5",
    "scenes/objects/u02-size-key-yacht.json": "cbdec3711251b00e62a2d52ce7ccb848216022904f2628132aa9cdd8b219889b",
    "scenes/objects/u3-runabout.json": "2ceeda3e5f391d28b0506dc7513d663b087d10db415514fc85f642242959e6c4",
    "scenes/section-zero/b046-050.json": "14d325d73dbf2abfa755c5c75b283560842c9813d886ccf8e5031d0018b978e5",
    "scenes/section-zero/b051-055.json": "0b11553265a7541ed4161a67343f4ca40a47dd9b66354bd4d4dc3f481d4e837c",
    "scenes/section-zero/b056-060.json": "dde6daf523ef931804e11e558a591c86f9d81963c462b5455735f4f299713163",
    "scenes/section-zero/b061-065.json": "82673c5b1e694ad7fef7ca95cadd15fa52ec28fbe95b1dc38199b444c7c3715b",
    "scenes/section-zero/b066-071.json": "755c7b30ffcfce2cd59ea078b9a5899abc2421deecba800b873ac4ce6cf9d2cf",
    "scenes/section-zero/b072-075a.json": "609f2b1becdaf658d717b69e1190bc309a6cf2ff10f2aec882039ded6d840eda",
    "scenes/section-zero/b076-080.json": "588a40416bf6c4061a540765ed18287f7b1da2e81a3313397bcce2c5a6d0440e",
    "scenes/section-zero/b081-082d.json": "e2f750da89a5bb953d5cd8cc64fbb3c3a3bc3cdf1167104528a0a3d02829af7f",
    "scenes/section-zero/b083-086a.json": "e9ab534ea4321f7bcf3241c112021e2601388738386ad287e9d10d19c7369ed6",
    "scenes/section-zero/b086b-087.json": "56260492ffb3c0d509b3efef91b24f13688cd5d4c6338bd4448e2d0ed69b06db",
    "scenes/section-zero/b088-092b.json": "9af2c1723e65e31f5614e57af73b8cf580f87462d149a0cd41ab2416cadb6a81",
    "scenes/section-zero/b093-094d.json": "9fe4c1ee0f6fc14d46d2efc3719b2f1b26d2d8717965664fbb211c10d26937a7",
    "scenes/section-zero/b094e-094j.json": "fc7f4407040fa2d15d7d285b57a30114d06bbd37b06482f507d550919d5e8e1e",
    "scenes/section-zero/b095-099.json": "462adc728e714857a6cf5af36d0c4a5d6f25be1f45c3e14b8faea4a0d11bbcfb",
    "scenes/section-zero/b102-109.json": "6609226e5e44496aaed8119363498504522622ad44edb3ca3123924a650f5cb2",
    "scenes/section-zero/unit-01.json": "a13c5a0baf580df7b966fe4719dfccec977cd0dd9c4602d0c9d544de58845383",
    "scenes/section-zero/unit-02.json": "e388da19dbc59604d3b0a1687dda936ecd6b1601f26ef17b594796338e3d3090",
    "scenes/section-zero/unit-03.json": "452abec7d7be5f153c2dfc4c15fadecd0ec1322cac91e198f94f5d36f45f6434",
    "scenes/section-zero/unit-04.json": "164cd1d4c7aa4890ed5c3e27160721ce62fe8c5910e50b7df870986b972aaf67",
    "scenes/section-zero-b001-035.final.json": "476e7853ecc746dea440f917d0ca41e9a5b055bbd2008f3724fee5581158f2ea"
}
EXTRA = [
    "COMPOSITION.md",
    "EDIT_REVIEW.md",
    "WORD_TIMING.md",
    "capture/capture2.py",
    "capture/compose_units.py",
    "capture/scene_include.py",
    "capture/scene_sequence.py",
    "capture/test_composition.py",
    "capture/test_score.py",
    "capture/test_shots.py",
    "capture/test_speech.py",
    "capture/test_words.py",
    "compiler/v2/audio.js",
    "compiler/v2/live.js",
    "compiler/v2/player.html",
    "compiler/v2/player.js",
    "scenes/direction-study/apart.json",
    "scenes/direction-study/near.json",
    "scenes/direction-study/unit.json",
    "scenes/direction-study.json",
    "scenes/section-zero/camera/lower-center.json",
    "scenes/section-zero/camera/lower-eye.json",
    "scenes/section-zero/camera/lower-f.json",
    "scenes/section-zero/camera/lower-fovY_deg.json",
    "scenes/section-zero/camera/lower-target.json",
    "scenes/section-zero/camera/push-camera-push-pose.json",
    "scenes/section-zero/camera/push-scale.json",
    "scenes/section-zero/camera/push-x.json",
    "scenes/section-zero/camera/push-y.json",
    "scenes/section-zero/camera/screen-entry-center.json",
    "scenes/section-zero/camera/screen-entry-eye.json",
    "scenes/section-zero/camera/screen-entry-f.json",
    "scenes/section-zero/camera/screen-entry-target.json",
    "scenes/section-zero/camera/tilt-tilt-pose.json",
    "scenes/section-zero/camera/tilt-tilt-room-x.json",
    "scenes/section-zero/camera/tilt-tilt-room-y.json",
    "scenes/section-zero/continuation.json",
    "scenes/section-zero/continuous-stage.json",
    "scenes/section-zero/production-notes.json",
    "scenes/section-zero/scenes/U1-S1.json",
    "scenes/section-zero/scenes/U1-S2.json",
    "scenes/section-zero/scenes/U1-S3.json",
    "scenes/section-zero/scenes/U1-S4.json",
    "scenes/section-zero/scenes/U2-S1.json",
    "scenes/section-zero/scenes/U2-S2.json",
    "scenes/section-zero/scenes/U2-S3.json",
    "scenes/section-zero/scenes/U2-S4.json",
    "scenes/section-zero/scenes/U2-S5.json",
    "scenes/section-zero/scenes/U3-S1.json",
    "scenes/section-zero/scenes/U3-S2.json",
    "scenes/section-zero/scenes/U3-S3.json",
    "scenes/section-zero/scenes/U3-S4.json",
    "scenes/section-zero/scenes/U3-S5.json",
    "scenes/section-zero/scenes/U3-S6.json",
    "scenes/section-zero/scenes/U4-S1.json",
    "scenes/section-zero/scenes/U4-S2.json",
    "scenes/section-zero/scenes/U4-S3.json",
    "scenes/section-zero/scenes/U4-S4.json",
    "scenes/section-zero/scenes/U4-S5.json",
    "scenes/section-zero/soundtrack.json",
    "scenes/section-zero/stage/assets.json",
    "scenes/section-zero/stage/b036-world.json",
    "scenes/section-zero/stage/b039-map-halo.json",
    "scenes/section-zero/stage/b039-map.json",
    "scenes/section-zero/stage/held-after-two-numbers.json",
    "scenes/section-zero/stage/held-opening.json",
    "scenes/section-zero/stage/map-resources.json",
    "scenes/section-zero/stage/measure-resources.json",
    "scenes/section-zero/stage/motor-yacht-set.json",
    "scenes/section-zero/stage/opening-resources.json",
    "scenes/section-zero/stage/plan.json",
    "scenes/section-zero/stage/space-resources.json",
    "scenes/section-zero/stage/two-numbers.json",
    "scenes/section-zero-b001-035.final.json",
    "tests/at.mjs",
    "tests/direction-study.mjs",
    "tests/edit-cli.mjs",
    "tests/editing.mjs",
    "tests/joins.py",
    "tests/locate.mjs",
    "tests/mix.py",
    "tests/moment.py",
    "tests/motion.py",
    "tests/preview.cjs",
    "tests/score-seek.py",
    "tests/seek.py",
    "tests/split.mjs",
    "tests/stress-edits.mjs",
    "tests/voice-pulses.mjs",
    "tests/word-takes.json",
    "tools/EDITING.md",
    "tools/at.mjs",
    "tools/canon.mjs",
    "tools/edit.mjs",
    "tools/locate.mjs",
    "tools/split.mjs"
]


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'{path} is not the expected {PIN} source. Refusing to replace newer work.')
    return data


def require(condition, text):
    if not condition:
        raise ValueError(text)


def nest(old, authored):
    """Join by identity. Keep authored stage paths, holds and measured offsets from the review."""
    source_id = old['unit'][0]['id']
    require(source_id == authored['unit']['id'], 'Unit changed')
    index = {b['id']: b for b in old['beats']}
    require(list(index) == [b['id'] for sc in authored['scenes'] for b in sc['beats']],
            source_id + ' order changed')
    require([s['id'] for s in old['scenes']] == [s['id'] for s in authored['scenes']],
            source_id + ' scene order changed')
    clips = [c for group in old['audio_runs'].values() for c in group]
    out = deepcopy(authored)
    for sc in out['scenes']:
        for beat in sc['beats']:
            orig = index[beat['id']]
            require(orig['unit'] == source_id and orig['scene_id'] == sc['id'], 'Ownership changed')
            for k in ('written', 'arc', 'src', 'built', 'skeleton'):
                if k in orig:
                    require(orig[k] == beat[k], beat['id'] + ' changed ' + k)
                    beat[k] = orig[k]
            local = [c for c in clips if c['beat'] == beat['id']]
            require([c['id'] for c in local] == [c['id'] for c in beat['clips']], 'Clip order changed')
            for actual, part in zip(local, beat['clips']):
                for k,v in actual.items():
                    if k != 'beat':
                        require(v == part[k], 'Clip changed ' + actual['id'] + '/' + k)
                        part[k] = v
    return out


def migrate(source, dest):
    if dest.exists() or dest.is_symlink() or dest.is_relative_to(source) or dest.is_relative_to(HERE):
        raise ValueError('Choose a new destination outside both source trees')
    data = {k:checked(source / k,v) for k,v in SOURCE.items()}
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        out = Path(tmp) / 'system'
        for rel,body in data.items():
            target = out / rel
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(body)
        for rel in EXTRA:
            target = out / rel
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(HERE / rel, target)
        for i in range(1,5):
            rel = f'scenes/section-zero/unit-{i:02d}.json'
            template = json.loads((HERE / rel).read_bytes())
            template['scenes'] = [sc for entry in template['scenes']
                                  for sc in json.loads((out / 'scenes' / entry['$include']).read_bytes())]
            loaded = nest(json.loads(data[rel]), template)
            require(loaded == template, 'Unexpected unit difference')
            # Retain the canonical serialization, including tuple layout and key order.
            (out / rel).write_bytes((HERE / rel).read_bytes())
        subprocess.run(['node','tests/editing.mjs',str(source)],cwd=out,check=True)
        subprocess.run(['python3','-B','-m','unittest','capture.test_composition.CompositionTest.test_film'],
                       cwd=out,check=True)
        if dest.exists() or dest.is_symlink():
            raise FileExistsError(dest)
        out.rename(dest)
    print('Verified media-free review copy at',dest)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('destination',type=Path)
    args=p.parse_args()
    migrate(args.source.resolve(),args.destination.absolute())
