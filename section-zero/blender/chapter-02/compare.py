"""Read-only Chapter 2 picture comparison against the pinned R8 program.

Examples, run from the review folder
    python work/compare.py --baseline scratch/restored/Direction-Units-01-09-R8.mp4 \
        --master records/master.csv --candidate movie --out evidence/cache
    python work/compare.py --baseline scratch/restored/Direction-Units-01-09-R8.mp4 \
        --master records/master.csv --candidate Chapter-2.mp4 --out evidence/film
    python work/compare.py --baseline old.mp4 --master master.csv \
        --candidate passage.mp4 --candidate-start 2780 --range 2780 2840 --out evidence/join

The output prefix receives .csv and .json. Use --out - for a summary on stdout.
Each --range A B is inclusive on the one-based chapter clock. More than one
range may be supplied. No range means the entire chapter. The stream check
covers the complete file even for a small decoded range. PCM is not inspected.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path

os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
import numpy as np

FPS, END, OFFSET, BLOCK = 30, 11608, 10150, 240
W, H = 1280, 720
Y, UV = W*H, W*H//4
BYTES = Y+UV*2
GRID = 16
TILE_W, TILE_H = W//GRID, H//GRID
FIELDS = ('chapter_frame', 'program_frame', 'chapter_pts_30', 'program_pts_30',
          'sha256_yuv420p', 'exact', 'repeat', 'mae_yuv', 'mae_y', 'mae_u', 'mae_v',
          'bias_y', 'psnr_y_db', 'peak_y', 'peak_u', 'peak_v', 'changed_y',
          'y_ge_16', 'y_ge_64', 'worst_x', 'worst_y', 'worst_tile_mae_y')
WATCH = {
    'workshop': (1, 2808), 'selection': (2809, 5154), 'associations': (5155, 8314),
    'sphere_to_english': (8315, END), 'entry': (1, 5), 'exit': (END-4, END),
    'join_1': (2806, 2811), 'join_2': (5152, 5157), 'join_3': (8312, 8317),
    'encoding_split_1': (1999, 2002), 'encoding_split_2': (4807, 4810),
    'fleet_bend': (1647, 1953), 'house_bend': (6783, 6958), 'copy': (4460, 4699),
    'sphere_trace': (8493, 8629), 'point_conversion': (9135, 9228),
    'point_return': (10710, 10784), 'recall': (11296, 11400),
    'camera_hold': (11439, END),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def hashfile(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for buf in iter(lambda: f.read(1024*1024), b''):
            h.update(buf)
    return h.hexdigest()


def clock(p):
    """Check both stream declaration and every presentation timestamp.

    Packet order may include B-frame reordering. The sorted PTS lattice must
    contain exactly one packet with exactly one frame duration in every slot.
    """
    args = ['ffprobe', '-v', 'error', '-select_streams', 'v:0']
    fields = ('width,height,codec_name,pix_fmt,avg_frame_rate,time_base,start_pts,'
              'duration_ts,nb_frames,color_range,color_space,color_primaries,'
              'color_transfer,sample_aspect_ratio')
    d = json.loads(subprocess.check_output(args+['-show_entries', 'stream='+fields,
                                                  '-of', 'json', str(p)]))['streams'][0]
    require((d['width'], d['height'], d['pix_fmt']) == (W, H, 'yuv420p'), f'{p} pixel format')
    require(Fraction(d['avg_frame_rate']) == FPS and d['start_pts'] == 0, f'{p} cadence or start')
    require(d.get('sample_aspect_ratio', '1:1') in ('1:1', 'N/A'), f'{p} aspect ratio')
    require(d.get('color_space') == 'bt709' and d.get('color_range') == 'tv', f'{p} matrix or levels')
    for key in ('color_transfer', 'color_primaries'):
        require(d.get(key, 'bt709') == 'bt709', f'{p} {key}')
    tick = 1 / (FPS * Fraction(d['time_base']))
    require(tick.denominator == 1, f'{p} fractional PTS interval')
    dt, n = int(tick), int(d['nb_frames'])
    require(d['duration_ts'] == n*dt, f'{p} inconsistent duration')
    packets = subprocess.check_output(args+['-show_entries', 'packet=pts,duration',
                                            '-of', 'csv=p=0', str(p)]).splitlines()
    occupied = bytearray(n)
    for line in packets:
        if not line:
            continue
        pts, duration = map(int, line.split(b',')[:2])
        i, rem = divmod(pts, dt)
        require(duration == dt and not rem and 0 <= i < n and not occupied[i],
                f'{p} duplicate, missing or nonuniform packet at {pts}')
        occupied[i] = 1
    require(all(occupied), f'{p} missing presentation timestamps')
    d.update(checked_pts=n, ticks_per_frame=dt, path=p.name)
    d['missing_color_tags'] = [k for k in ('color_transfer', 'color_primaries') if k not in d]
    return d


def read_master(p):
    hashes = {}
    with p.open(newline='', encoding='utf-8-sig') as fp:
        for row in csv.DictReader(fp):
            program = int(row['program_frame'])
            f = program-OFFSET
            require(row['chapter_frame'] == (str(f) if 1 <= f <= END else ''),
                    f'{p} program map at {program}')
            require(int(row['program_first_sample']) == (program-1)*1600, f'{p} sample map at {program}')
            digest = row['sha256_yuv420p']
            require(len(bytes.fromhex(digest)) == 32 and f not in hashes, f'{p} entry {program}')
            hashes[f] = digest
    require(list(hashes) == list(range(-4, END+6)), f'{p} expected chapter and five external frames per side')
    return hashes


def ranges(requested):
    ordered = []
    for a, b in sorted(requested or [(1, END)]):
        require(1 <= a <= b <= END, f'Invalid chapter interval {a} {b}')
        if ordered and a <= ordered[-1][1]+1:
            a0, b0 = ordered.pop()
            ordered.append((a0, max(b0, b)))
        else:
            ordered.append((a, b))
    return ordered


def inputs(opts, requested):
    """Validate the input index before decoding. No growing file is opened."""
    movie = opts.candidate
    info = []
    intervals = []
    if movie.is_dir():
        require(opts.candidate_start == 1, '--candidate-start applies to a single file')
        for a, b in requested:
            for first in range(1+((a-1)//BLOCK)*BLOCK, b+1, BLOCK):
                last = min(END, first+BLOCK-1)
                path = movie/f'{first:05d}.mp4'
                intervals.append((path, first, max(first, a), min(last, b)))
        stamps = {}
        for path, first, _, _ in intervals:
            if path in stamps:
                continue
            last = min(END, first+BLOCK-1)
            meta = json.loads(path.with_suffix('.json').read_text())
            require((meta['first'], meta['last']) == (first, last) and
                    [v[0] for v in meta['frames']] == list(range(first, last+1)),
                    f'{path} range receipt')
            stamp = hashlib.sha256(json.dumps([meta['scene'], first, last], sort_keys=True).encode()).hexdigest()
            require(stamp == meta['input'] and hashfile(path) == meta['sha256'], f'{path} cache receipt mismatch')
            stamps[path] = meta['scene']
            d = clock(path)
            require(d['checked_pts'] == last-first+1, f'{path} frame count')
            d.update(first=first, last=last, sha256=meta['sha256'], source_key=stamp)
            info.append(d)
        source = next(iter(stamps.values()))
        require(all(v == source for v in stamps.values()),
                'Mixed scene or renderer revisions in candidate cache')
    else:
        d = clock(movie)
        first, last = opts.candidate_start, opts.candidate_start+d['checked_pts']-1
        require(1 <= first <= last <= END, 'Candidate extent outside chapter')
        for a, b in requested:
            require(first <= a <= b <= last, f'Candidate does not cover {a}–{b}')
            intervals.append((movie, first, a, b))
        d.update(first=first, last=last, sha256=hashfile(movie))
        info.append(d)
        source = None
    return intervals, info, source


@contextmanager
def decoder(path, start_zero, count):
    """Use exact whole-second seek plus an integer trim with no frame synthesis."""
    seconds, skip = divmod(start_zero, FPS)
    args = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '1',
            '-ss', str(seconds), '-i', str(path), '-map', '0:v:0', '-an', '-sn',
            '-filter_threads', '1', '-vf', 'trim=start_frame='+str(skip),
            '-frames:v', str(count), '-fps_mode', 'passthrough', '-pix_fmt', 'yuv420p',
            '-threads', '1', '-f', 'rawvideo', 'pipe:1']
    proc = subprocess.Popen(args, stdout=subprocess.PIPE)
    buf = bytearray(BYTES)
    data = np.frombuffer(buf, dtype=np.uint8)
    seen = 0

    def read():
        nonlocal seen
        n = proc.stdout.readinto(buf)
        require(n == BYTES, f'{path} short decode at index {start_zero+seen}, {n} bytes')
        seen += 1
        return data, hashlib.sha256(buf).hexdigest()

    try:
        yield read
        require(seen == count and not proc.stdout.read(1) and proc.wait() == 0,
                f'{path} decoded frame count or process failure')
    finally:
        proc.stdout.close()
        if proc.poll() is None:
            proc.kill()
        proc.wait()


def stats():
    return dict(frames=0, different=0, first_different=None, abs_yuv=[0, 0, 0], square_y=0,
                changed_y=0, y_ge_16=0, y_ge_64=0, worst={})


def accumulate(row, sums, square, out):
    out['frames'] += 1
    frame = row['chapter_frame']
    if not row['exact']:
        out['different'] += 1
        if out['first_different'] is None:
            out['first_different'] = frame
    for i, v in enumerate(sums):
        out['abs_yuv'][i] += v
    out['square_y'] += square
    for k in ('changed_y', 'y_ge_16', 'y_ge_64'):
        out[k] += row[k]
    for k in ('mae_yuv', 'mae_y', 'y_ge_16', 'y_ge_64', 'peak_y', 'worst_tile_mae_y'):
        previous = out['worst'].get(k)
        if not previous or row[k] > previous['value']:
            out['worst'][k] = dict(frame=frame, value=row[k], x=row['worst_x'], y=row['worst_y'])


def db(square, pixels):
    return round(10*math.log10(255**2 * pixels/square), 5) if square else None


def summarize(out):
    n = out['frames']
    if n:
        a = out['abs_yuv']
        out['mae_yuv'] = round(sum(a)/(n*BYTES), 7)
        out['mae_by_plane'] = [round(x/(n*s), 7) for x, s in zip(a, (Y, UV, UV))]
        out['psnr_y_db'] = db(out['square_y'], n*Y)
        out['changed_y_fraction'] = round(out['changed_y']/(n*Y), 8)
    return out


def measure(frame, ref, actual, digest, reference_digest, repeated, work):
    np.subtract(actual, ref, dtype=np.int16, out=work)
    y, u, v = work[:Y], work[Y:Y+UV], work[Y+UV:]
    bias = int(y.sum(dtype=np.int32))
    np.abs(work, out=work)
    tiles = y.reshape(GRID, TILE_H, GRID, TILE_W).sum(axis=(1, 3), dtype=np.int32)
    top = int(tiles.argmax())
    ty, tx = divmod(top, GRID)
    sums = [int(tiles.sum()), int(u.sum(dtype=np.int32)), int(v.sum(dtype=np.int32))]
    square = int(np.einsum('i,i->', y, y, dtype=np.int64, optimize=False))
    row = dict(chapter_frame=frame, program_frame=frame+OFFSET,
               chapter_pts_30=frame-1, program_pts_30=frame+OFFSET-1,
               sha256_yuv420p=digest, exact=int(digest == reference_digest), repeat=repeated,
               mae_yuv=round(sum(sums)/BYTES, 7), mae_y=round(sums[0]/Y, 7),
               mae_u=round(sums[1]/UV, 7), mae_v=round(sums[2]/UV, 7),
               bias_y=round(bias/Y, 7), psnr_y_db=db(square, Y),
               peak_y=int(y.max()), peak_u=int(u.max()), peak_v=int(v.max()),
               changed_y=int(np.count_nonzero(y)), y_ge_16=int(np.count_nonzero(y >= 16)),
               y_ge_64=int(np.count_nonzero(y >= 64)), worst_x=tx*TILE_W, worst_y=ty*TILE_H,
               worst_tile_mae_y=round(int(tiles[ty, tx])/(TILE_W*TILE_H), 7))
    return row, sums, square, tiles


def compare(opts, sink):
    started = time.perf_counter()
    requested = ranges(opts.range)
    hashes = read_master(opts.master)
    ref_info = clock(opts.baseline)
    start=getattr(opts,'first_program_frame',1)
    require(1<=start<=OFFSET-4 and ref_info['checked_pts']+start-1 >= OFFSET+END+5, 'Reference lacks external neighbors')
    ref_info['first_program_frame']=start
    intervals, candidate_info, source = inputs(opts, requested)
    total = stats()
    windows = {n:stats() for n in WATCH}
    heat = np.zeros((GRID, GRID), dtype=np.int64)
    raw = np.empty(BYTES, dtype=np.int16)
    repeated = reference_repeated = 0
    guard = []
    boundary_steps = {}
    before_entry = after_exit = None

    def step(neighbor, old, new):
        # Use each external picture solely as the adjacent frame for
        # measuring the size of the cut. It never joins the candidate.
        def change(x):
            np.subtract(x, neighbor, dtype=np.int16, out=raw)
            np.abs(raw, out=raw)
            return dict(mae_yuv=round(int(raw.sum())/BYTES, 7),
                        mae_y=round(int(raw[:Y].sum())/Y, 7),
                        y_ge_16=int(np.count_nonzero(raw[:Y] >= 16)))
        return dict(historical=change(old), candidate=change(new))
    previous = None
    checked = 0
    rows = csv.DictWriter(sink, fieldnames=FIELDS) if sink else None
    if rows:
        rows.writeheader()
    for path, first, a, b in intervals:
        before = 5 if a == 1 else 0
        after = 5 if b == END else 0
        with decoder(opts.baseline, OFFSET+a-start-before, b-a+1+before+after) as original, \
             decoder(path, a-first, b-a+1) as generated:
            for f in range(a-before, b+after+1):
                ref, old_hash = original()
                require(old_hash == hashes[f], f'Historical hash mismatch on program frame {OFFSET+f}')
                checked += 1
                if f < 1 or f > END:
                    guard.append(OFFSET+f)
                    if f == 0:
                        before_entry = ref.copy()
                    elif f == END+1:
                        boundary_steps['to_following_chapter'] = step(ref, *after_exit)
                        after_exit = None
                    continue
                data, digest = generated()
                if f == 1:
                    boundary_steps['from_previous_chapter'] = step(before_entry, ref, data)
                    before_entry = None
                elif f == END:
                    after_exit = (ref.copy(), data.copy())
                repeat = None
                if previous is not None and f == previous[0]+1:
                    repeat = int(digest == previous[1])
                    repeated += repeat
                    reference_repeated += int(old_hash == hashes[f-1])
                previous = (f, digest)
                row, sums, square, tiles = measure(f, ref, data, digest, old_hash, repeat, raw)
                heat += tiles
                if rows:
                    rows.writerow(row)
                accumulate(row, sums, square, total)
                for key, (lo, hi) in WATCH.items():
                    if lo <= f <= hi:
                        accumulate(row, sums, square, windows[key])
                if total['frames'] % 240 == 0:
                    print('Compared', total['frames'], 'through chapter frame', f,
                          'elapsed', round(time.perf_counter()-started, 1), 's', file=sys.stderr, flush=True)
    n = sum(b-a+1 for a, b in requested)
    require(n == total['frames'] == checked-len(guard), 'Comparison count')
    return dict(scope='Decoded 8-bit YUV420P picture. Differences include codec and rendering changes. No audio.',
                ranges=requested, full_chapter=requested == [(1, END)], fps=FPS, program_offset=OFFSET,
                compared=n, reference_hashes_verified=checked, external_guards=guard, boundary_steps=boundary_steps,
                candidate_adjacent_repeats=repeated, historical_adjacent_repeats=reference_repeated,
                total=summarize(total),
                windows={k:dict(interval=WATCH[k], **summarize(v)) for k,v in windows.items() if v['frames']},
                spatial=dict(metric='Mean absolute luma error. Origin top left. Each reported worst frame uses its highest mean luma tile.',
                             tile_width=TILE_W, tile_height=TILE_H,
                             heatmap=np.round(heat/(n*TILE_W*TILE_H), 5).tolist()),
                baseline=ref_info, master_sha256=hashfile(opts.master), candidate=candidate_info,
                source=source, ffmpeg=subprocess.check_output(['ffmpeg','-version'], text=True).splitlines()[0],
                seconds=round(time.perf_counter()-started, 3))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument('--baseline', required=True, type=Path)
    p.add_argument('--master', required=True, type=Path)
    p.add_argument('--candidate', required=True, type=Path)
    p.add_argument('--first-program-frame',type=int,default=1,help='First program frame in a stream-copied reference. Every frame still requires its original digest.')
    p.add_argument('--candidate-start', type=int, default=1)
    p.add_argument('--range', nargs=2, type=int, action='append', metavar=('FIRST','LAST'))
    p.add_argument('--out', required=True, help='Evidence prefix, or - for a JSON summary on stdout')
    opts = p.parse_args()
    if opts.out == '-':
        print(json.dumps(compare(opts, None), allow_nan=False))
        return
    summary = Path(opts.out+'.json')
    table = Path(opts.out+'.csv')
    require(not summary.exists() and not table.exists(), 'Use a fresh evidence prefix')
    summary.parent.mkdir(parents=True, exist_ok=True)
    temp = [f.with_name('.'+f.name+f'.{os.getpid()}.part') for f in (table, summary)]
    try:
        with temp[0].open('x', newline='', encoding='utf8') as output:
            report = compare(opts, output)
        report['frame_csv_sha256'] = hashfile(temp[0])
        temp[1].write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf8')
        os.replace(temp[0], table)
        os.replace(temp[1], summary)
        print(json.dumps(report['total'], allow_nan=False))
    finally:
        for f in temp:
            f.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
