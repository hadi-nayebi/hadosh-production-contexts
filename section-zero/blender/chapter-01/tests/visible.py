"""Check an individual edit in a completed Joined-review.mp4.

Run python3 tests/visible.py PROJECT EDITKEY, for example
    python3 tests/visible.py /path/to/hold-project hold
The project must contain the changed PNGs, their receipts, the joined review
and its approved review inputs. This check reads those files and writes JSON
to stdout. It measures the changed subject independently of the encoder's
whole-group hash comparison. It does not certify a cold render against R5.
"""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from timeline import Production, digest, load, valid

FILM = '3b863ffd991ef39dfe863a0d825605bc072f6cb4d57d6c60b28cb0b831397647'
FRAMEHASH = 'c84d5e378bffa00dcab4a9659230855e36c706f724e5cf1e68d3b2d6033849c4'
# Fixed local targets avoid choosing a passing frame after seeing the output.
TARGETS = {'sign': 995, 'dolly': 25, 'size': 1933, 'galleon': 195,
           'print': 3011, 'hold': 403, 'question': 1576}
W, H = 1280, 720
PLANE = W * H
STRIDE = PLANE * 3 // 2
# Distinct tests for substantial signal, codec residual and exact outer guards.
MIN_SIGNAL = 32
MIN_PIXELS = 64
MAX_GUARD_MAE = 4.0
MAX_SUBJECT_MAE = 10.0
MIN_AGREEMENT = .95


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def ff(*args):
    return subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '1',
        '-filter_threads', '2', *map(str, args), '-an', '-fps_mode', 'passthrough',
        '-threads', '1', '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(movie, targets):
    # Read consecutive holds in one pass, independently seek distant guards.
    batches = []
    for frame in sorted(set(targets)):
        if batches and frame == batches[-1][-1] + 1:
            batches[-1].append(frame)
        else:
            batches.append([frame])
    result = {}
    for batch in batches:
        start = f'{(batch[0]-1)/30:.9f}'
        data = ff('-ss', start, '-i', movie, '-map', '0:v:0', '-frames:v', len(batch))
        require(len(data) == STRIDE * len(batch), f'Incomplete decode at {batch[0]}')
        for idx, frame in enumerate(batch):
            result[frame] = data[idx*STRIDE:(idx+1)*STRIDE]
    return result


def luma(data, width=W, height=H):
    require(len(data) == width * height * 3 // 2, 'Incorrect plane geometry')
    return np.frombuffer(data, np.uint8, count=width*height).reshape(height, width).astype(np.int16)


def prepare(path, profile, layer):
    # Independently reproduce the uncompressed R5 input, before the final x264 pass.
    if profile == 'map':
        vf = 'nlmeans=s=5.5:p=5:r=9,scale=1280:720:flags=lanczos:out_color_matrix=bt709,format=yuv420p'
    elif layer == 'strip':
        vf = 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p'
    else:
        vf = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    data = ff('-i', path, '-vf', vf, '-frames:v', 1)
    return data, vf


def guard_stats(actual, reference):
    delta = np.abs(actual - reference)
    return dict(mean_absolute_luma=round(float(delta.mean()), 5),
                pixels_over_30=int(np.sum(delta > 30)), peak=int(delta.max()))


def measure(book, key):
    out = book.out / 'Joined-review.mp4'
    receipt = load(out.with_suffix('.json'))
    source = book.root / 'review-inputs'
    approved = source / 'R5.mp4'
    hashes = source / 'picture.framehash'
    require(digest(approved) == FILM and digest(hashes) == FRAMEHASH, 'Invalid R5 comparison inputs')
    require(valid(out) and digest(out) == receipt['sha256'], 'Unverified review output')
    require(book.revision() == receipt['source'], 'Source change after review')
    require(receipt['controls'] == [key], 'Expected a single edit of the selected control')
    require(len(receipt['source_intervals']) == len(receipt['encode_intervals']) == 1,
            'Expected one contiguous support and encoding interval')
    rule = book.rules[key]
    unit = rule['unit']
    active = book.controls(unit)
    require(active[rule['key']] != rule['default'], 'Expected a changed control')
    local = TARGETS[key]
    joined = book.offset[unit] + local
    a, b = receipt['source_intervals'][0]
    left, right = receipt['encode_intervals'][0]
    require(1 < left <= a <= joined <= b <= right < book.length, 'Unexpected edit window')
    layer = 'strip' if key == 'size' else 'picture'
    pose = book.layers(unit, active)[layer][local-1]
    image = book.pose(unit, active, layer, pose)
    require(valid(image), f'Missing verified {layer} at pose {pose}')
    prepared, vf = prepare(image, book.units[unit]['profile'], layer)
    guards = [a-1, b+1]
    if key == 'hold':
        require(a == b == 4507 and pose == 403, 'Wrong one-frame insertion')
        guards = [4505, 4506, 4508, 4509]
    outer = [left-1, right+1]
    reference = [line.rsplit(',', 1)[-1].strip() for line in hashes.read_text().splitlines()
                 if not line.startswith('#')]
    require(len(reference) == book.length, 'Incomplete reference frame list')
    baseline = decode(approved, [joined, *guards])
    review = decode(out, [joined, *guards, *outer])
    for f, data in baseline.items():
        require(sha(data) == reference[f-1], f'Incorrect approved seek at {f}')
    for f in outer:
        require(sha(review[f]) == reference[f-1], f'Unchanged group guard failed at {f}')

    expected = luma(prepared, 832, 72) if layer == 'strip' else luma(prepared)
    prior, actual = luma(baseline[joined]), luma(review[joined])
    checked = {str(f): guard_stats(luma(review[f]), luma(baseline[f])) for f in guards}
    if layer == 'strip':
        # The approved 832 by 72 plate begins at (224,536). Exclude the 12-pixel
        # feather on all sides, and separately guard everything outside the plate.
        outside = np.ones((H, W), dtype=bool)
        outside[536:608, 224:1056] = False
        checked['outside_plate'] = guard_stats(actual[outside], prior[outside])
        prior = prior[548:596, 236:1044]
        actual = actual[548:596, 236:1044]
        expected = expected[12:-12, 12:-12]

    # The B033 detail is a small part of a moving photographic print. One
    # representative still alone has too few high-contrast samples. Score all
    # distinct printed poses, once each, including the original chosen target.
    printed=[]
    if key=='print':
        clock=book.layers(unit,active)[layer]
        numbers=sorted(set(clock[a-1-book.offset[unit]:b-book.offset[unit]]))
        require(len(numbers)==14 and pose in numbers,'Expected 14 printed poses')
        full=range(a,b+1)
        old=decode(approved,full)
        new=decode(out,full)
        samples=[]
        for frame in numbers:
            src=book.pose(unit,active,layer,frame)
            require(valid(src),'Missing printed pose')
            raw,_=prepare(src,book.units[unit]['profile'],layer)
            test=frame+book.offset[unit]
            require(sha(old[test])==reference[test-1],'Wrong film alignment')
            x,y,z=luma(raw),luma(old[test]),luma(new[test])
            points=np.abs(x-y)>=MIN_SIGNAL
            count=int(points.sum())
            delta=np.abs(z[points]-x[points])
            printed.append(dict(local=frame,joined=test,signal=count,source_sha256=digest(src),
                     closer=int((delta<np.abs(z[points]-y[points])).sum()),
                     approved_frame=sha(old[test]),new_frame=sha(new[test])))
            samples.append((x[points],y[points],z[points]))
        expected,prior,actual=[np.concatenate(column) for column in zip(*samples)]
    # Determine the test pixels from the Blender PNG and the approved movie
    # alone. A noisy re-encode of the original cannot select its own evidence.
    mask = np.abs(expected-prior) >= MIN_SIGNAL
    count = int(mask.sum())
    require(count >= MIN_PIXELS, f'Insufficient test signal ({count} pixels)')
    residual = np.abs(actual[mask] - expected[mask])
    prior_mae = float(np.mean(np.abs(expected[mask]-prior[mask])))
    actual_mae = float(residual.mean())
    agreement = float(np.mean(residual < np.abs(actual[mask]-prior[mask])))
    issues = []
    if printed and any(q['signal'] and q['closer']<=q['signal']/2 for q in printed):
        issues.append('A printed pose is closer to the old picture')
    if actual_mae > MAX_SUBJECT_MAE or actual_mae > prior_mae * .25 or agreement < MIN_AGREEMENT:
        issues.append('Decoded subject does not match the prepared edit')
    for label, stats in checked.items():
        if stats['mean_absolute_luma'] > MAX_GUARD_MAE or stats['pixels_over_30'] > max(32, count * .05):
            issues.append('Guard exceeds codec allowance at ' + label)
    return dict(control=key, value=active[rule['key']], unit=unit, local=local, joined=joined,
                layer=layer, pose=pose, source_sha256=digest(image), review_sha256=receipt['sha256'],
                prepared_yuv_sha256=sha(prepared), conversion=vf,
                approved_frame_sha256=reference[joined-1], review_frame_sha256=sha(review[joined]),
                source_interval=[a,b], encoded_interval=[left,right], exact_outer_guards=outer,
                subject=dict(minimum_luma_change=MIN_SIGNAL, pixels=count,
                             approved_to_expected_mae=round(prior_mae, 5),
                             review_to_expected_mae=round(actual_mae, 5),
                             fraction_closer_to_edit=round(agreement, 6),
                             review_vs_approved=guard_stats(actual, prior)),
                printed_poses=printed, guards=checked, passed=not issues, issues=issues)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('editkey', choices=TARGETS)
    args = parser.parse_args()
    result = measure(Production(args.project), args.editkey)
    print(json.dumps(result, indent=2))
    if not result['passed']:
        raise SystemExit(1)
