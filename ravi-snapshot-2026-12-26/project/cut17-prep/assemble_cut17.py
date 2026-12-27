"""Cut 17 stitch for Section Zero / Direction (prepared Dec 23, 2026 by Ravi's J6 worker; local only, publishes nothing).

Usage:  ~/workspace/tools/audioenv/bin/python assemble_cut17.py INPUTS.json OUTDIR [--qa] [--skip-video]

INPUTS.json (see inputs-final.json / inputs-dryrun.json):
  units: list of 6 entries {number, video, frames, mix?, bed?, voice?, cut16_region?, pause_map}
    - Units 1-2 are LOCKED: always taken from Cut 16 (picture = their per-unit movies, sound = Cut 16 film track
      samples 0 .. 4104*1600, which is the locked Units-01-02-FINAL-v2 sound).
    - video: per-unit MP4 (h264 High yuv420p 1280x720 30/1, timescale 15360). Stream-copied, never re-encoded:
      NO RGB round-trip (Cut 15 lesson: it darkened Unit 2 by 1.15 levels).
    - mix/bed/voice: per-unit WAVs exactly frames*1600 samples (mix = voice + clean bed + separate effects).
      cut16_region: [first_frame0, end_frame0] -> take mix/bed/voice from the Cut 16 film stems instead (placeholders,
      or Unit 6 left unchanged).
    - pause_map: "plan" (clean-music/logs/plan.json pauses for that unit) or "identity". Used to re-time guide files.
  u6_music: "cut16" (Unit 6 keeps its Cut 16 sound) or "clean" (Unit 6 voice from Cut 16 + clean run of the
    recording continuing seamlessly from Unit 5's last sample; PROVISIONAL envelope, see PLAN.md).
Outputs in OUTDIR: film MP4, film-mix/bed/voice WAV (float), Guide/ (SRT, Cues.csv, Words.csv, Direction-Cues-01-06.csv),
  production.json draft, report.json (frames/offsets, sample checks, join music levels, picture framemd5 match).
"""
import json, os, sys, subprocess as sp, hashlib, csv, io, re
import numpy as np, soundfile as sf

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
R, SPF, FPS = 48000, 1600, 30
C16 = P + 'cut16-build/work/'
C16_B = [0, 1356, 4104, 8249, 10157, 13232, 15572]           # Cut 16 unit boundaries (0-based frames)
LOCK_END = 4104                                              # Units 1-2 locked, end frame (film 136.8 s)
sys.path.insert(0, P + 'clean-music'); sys.path.insert(0, P)


def order_from_pauses(n_orig, pauses):                       # same definition as clean-music/build_units.py
    hold, drop, cur = {}, set(), {}
    for p, d in sorted(pauses):
        if d > 0: hold[p] = hold.get(p, 0) + d
        else:
            s = cur.get(p, p)
            for f in range(s + 1, s + 1 - d): drop.add(f)
            cur[p] = s - d
    o = []
    for f in range(1, n_orig + 1):
        if f in drop: continue
        o.append(f); o += [f] * hold.get(f, 0)
    return np.array(o)


def rd(path, a=None, b=None):
    x, r = sf.read(path, start=a, stop=b, dtype='float64', always_2d=True); assert r == R, path
    return x if x.shape[1] == 2 else x.repeat(2, 1)


def db(s):
    return float(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-12)) if len(s) else -200.0


def main(inp_path, out, qa=False, skip_video=False):
    cfg = json.load(open(inp_path)); os.makedirs(out, exist_ok=True); os.makedirs(out + '/Guide', exist_ok=True)
    U = sorted(cfg['units'], key=lambda u: u['number']); assert [u['number'] for u in U] == [1, 2, 3, 4, 5, 6]
    rep = dict(inputs=inp_path, units=[], checks={})
    # ---------- frame bookkeeping ----------
    plan = json.load(open(P + 'clean-music/logs/plan.json'))['units']
    start = [0]
    for u in U: start.append(start[-1] + u['frames'])
    N = start[-1]
    maps = {}
    for i, u in enumerate(U):
        n = u['number']
        if u.get('pause_map') == 'plan':
            c = plan[str(n)]; order = order_from_pauses(c['orig_frames'], c['pauses'])
            assert len(order) == u['frames'], f'unit {n}: pause map gives {len(order)} frames, input says {u["frames"]}'
        else:
            order = np.arange(1, u['frames'] + 1)
        maps[n] = order
        rep['units'].append(dict(number=n, frames=u['frames'], film_first_frame=start[i] + 1, film_last_frame=start[i + 1],
                                 film_start_s=round(start[i] / FPS, 3), video=u['video'], placeholder=u.get('placeholder', False)))
    assert U[0]['frames'] == 1356 and U[1]['frames'] == 2748, 'Units 1-2 are locked'
    # ---------- sound ----------
    mix = np.zeros((N * SPF, 2), 'float32'); bed = np.zeros_like(mix); voice = np.zeros_like(mix)
    for k, arr in (('film-mix', mix), ('film-bed', bed), ('film-voice', voice)):
        arr[:LOCK_END * SPF] = rd(C16 + k + '.wav', 0, LOCK_END * SPF)
    for i, u in enumerate(U[2:], start=2):
        a, n_s = start[i] * SPF, u['frames'] * SPF
        if u.get('cut16_region'):
            f0, f1 = u['cut16_region']; assert f1 - f0 == u['frames']
            for k, arr in (('film-mix', mix), ('film-bed', bed), ('film-voice', voice)):
                arr[a:a + n_s] = rd(C16 + k + '.wav', f0 * SPF, f1 * SPF)
        else:
            m = rd(P + u['mix']); assert len(m) == n_s, (u['number'], len(m), n_s); mix[a:a + n_s] = m
            b = rd(P + u['bed']); assert len(b) == n_s; bed[a:a + n_s] = b
            voice[a:a + n_s] = rd(P + u['voice']) if u.get('voice') else m - b      # (includes separate effects)
    if cfg.get('u6_music') == 'clean':
        sys.argv = [sys.argv[0]]; import build_units as BU                       # recording + Cut 16 Unit 6 envelope
        i6 = 5; a, n_s = start[i6] * SPF, U[i6]['frames'] * SPF
        p6 = cfg['u6_clean_p_sample']                                             # = Unit 5 in-point + Unit 5 length
        tau = BU.LEAD + np.arange(n_s); L = BU.SCORELEN[6]; kn = BU.KN[6]
        env = np.interp(np.minimum(tau, L - 1), np.arange(len(kn)) * BU.K, kn)    # PROVISIONAL: tail holds last value
        env = np.maximum(env, BU.FLOOR)
        b6 = BU.REC[p6:p6 + n_s] * env[:, None]; assert p6 + n_s <= len(BU.REC)
        mix[a:a + n_s] += b6 - bed[a:a + n_s]; bed[a:a + n_s] = b6
        rep['checks']['u6_music'] = dict(mode='clean PROVISIONAL', p_sample=p6, p_s=p6 / R, ends_recording_s=(p6 + n_s) / R,
                                         note='Unit 6 envelope = Cut 16 fit held flat over its last 62 frames; fade-out to be authored in the Unit 6 upgrade')
    elif cfg.get('u6_music') == 'own':
        rep['checks']['u6_music'] = dict(mode='own (real Unit 6: its own built mix/bed; --u6 not applied)',
                                         mix=U[5].get('mix'), bed=U[5].get('bed'))
    else:
        rep['checks']['u6_music'] = dict(mode='cut16 (old Unit 6 score; 5->6 join and music-free ending as in Cut 16)')
    for k, arr in (('film-mix', mix), ('film-bed', bed), ('film-voice', voice)):
        sf.write(f'{out}/{k}.wav', arr.astype('float32'), R, subtype='FLOAT')
    rep['checks']['samples'] = dict(total=len(mix), expected=N * SPF, ok=len(mix) == N * SPF, peak=float(np.abs(mix).max()))
    # locked prefix sample-exact vs Cut 16
    ref = rd(C16 + 'film-mix.wav', 0, LOCK_END * SPF)
    rep['checks']['locked_prefix_audio_max_diff'] = float(np.abs(mix[:LOCK_END * SPF] - ref).max())
    # music level per 0.5 s across every join (kit/qa.join_music) + sample step at each join
    sys.path.insert(0, P + 'kit'); from qa import join_music
    jm = []
    for i in range(1, 6):
        js = start[i] / FPS; r = join_music(bed, voice, R, js)
        s = start[i] * SPF; step = float(np.abs(bed[s] - bed[s - 1]).max())
        jm.append(dict(join=f'{U[i-1]["number"]}->{U[i]["number"]}', film_s=round(js, 3), status=r[1], detail=r[2],
                       bed_sample_step=step))
    rep['checks']['join_music'] = jm
    # longest run below -55 dB under voice, whole film (0.5 s blocks)
    n = R // 2; low = run = 0; worst = (0, 0)
    for j in range(0, len(bed) - n, n):
        if db(bed[j:j + n].mean(1)) < -55 and db(voice[j:j + n].mean(1)) > -45:
            run += 1
            if run > worst[0]: worst = (run, j / R)
        else: run = 0
    rep['checks']['film_longest_low_music_under_voice_s'] = dict(seconds=worst[0] * 0.5, ends_at_s=worst[1])
    # music-free tail
    tail = 0
    for j in range(len(bed) - n, 0, -n):
        if db(bed[j:j + n].mean(1)) < -70: tail += 0.5
        else: break
    rep['checks']['music_free_end_s'] = tail
    rep['checks']['tail_profile_db'] = [round(db(bed[j:j + n].mean(1)), 1) for j in range(len(bed) - 6 * n, len(bed) - n + 1, n)]  # last 3 s, 0.5 s blocks
    # ---------- guide files ----------
    def fmap(master):                       # old Cut 16 master frame (1-based, may be fractional) -> new master frame
        f = float(master); i = max(k for k in range(6) if C16_B[k] < f or k == 0)
        local = f - C16_B[i]; u = U[i]['number']; order = maps[u]
        if u in (1, 2) or U[i].get('pause_map') != 'plan':
            new_local = local
        else:
            fl = int(np.floor(local)); idx = int(np.searchsorted(order, max(fl, 1)))
            new_local = idx + 1 + (local - fl)
        return start[i] + new_local, u, new_local
    def tstr(sec, srt=False):
        sec = max(sec, 0); m, s = divmod(sec, 60)
        if srt:
            ms = int(round(sec * 1000)); h, ms = divmod(ms, 3600000); mi, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000)
            return f'{h:02}:{mi:02}:{s_:02},{ms:03}'
        return f'{int(m):02}:{s:06.3f}'
    g = P + 'work/cut16/Guide/'
    # SRT
    srt = open(g + 'Direction-Cut-16.srt', encoding='utf-8-sig').read()
    def srt_t(m):
        h, mi, s, ms = map(int, m.groups()); sec = h * 3600 + mi * 60 + s + ms / 1000
        nf, _, _ = fmap(sec * FPS + 1); return tstr((nf - 1) / FPS, True)
    open(out + '/Guide/Direction-Cut-17.srt', 'w', encoding='utf-8').write(re.sub(r'(\d\d):(\d\d):(\d\d),(\d\d\d)', srt_t, srt))
    # CSV guides
    def shift_csv(src, dst):
        raw = open(src, encoding='utf-8-sig').read(); rows = list(csv.DictReader(io.StringIO(raw))); cols = list(rows[0].keys())
        for r in rows:
            for c in cols:
                v = r[c]
                if re.fullmatch(r'(Voice master|Master) (first|last|frame)', c) and v.strip():
                    nf, u, nl = fmap(int(v))
                    if c.endswith('last'):   # a 'last' frame dropped by a pause cut -> the kept frame before it (keeps cues contiguous)
                        i_ = max(k for k in range(6) if C16_B[k] < int(v) or k == 0); loc = int(v) - C16_B[i_]
                        if U[i_].get('pause_map') == 'plan' and U[i_]['number'] not in (1, 2) and loc not in set(maps[U[i_]['number']].tolist()):
                            nf -= 1; nl -= 1
                    r[c] = str(int(round(nf)))
                    lc = c.replace('Voice master', 'Voice local').replace('Master', 'Local')
                    if lc in r: r[lc] = str(int(round(nl)))
            for tc, fc in (('Start', 'Master first'), ('End', 'Master last'), ('Start', 'Master frame')):
                if tc in r and fc in r:
                    r[tc] = tstr((int(r[fc]) - 1 + (1 if tc == 'End' else 0)) / FPS)
            for tc, fc in (('Local start', 'Local first'), ('Local end', 'Local last'), ('Local start', 'Local frame')):
                if tc in r and fc in r:
                    r[tc] = tstr((int(r[fc]) - 1 + (1 if tc == 'Local end' else 0)) / FPS)
        o = io.StringIO(); w = csv.DictWriter(o, fieldnames=cols, lineterminator='\r\n' if '\r\n' in raw else '\n'); w.writeheader(); w.writerows(rows)
        open(dst, 'w', encoding='utf-8-sig').write(o.getvalue())
    for f in ('Cues.csv', 'Words.csv'): shift_csv(g + f, out + '/Guide/' + f)
    shift_csv(P + 'work/cut16/Direction-Cues-01-06.csv', out + '/Guide/Direction-Cues-01-06.csv')
    # ---------- production.json draft ----------
    spec = json.load(open(P + 'work/cut16/production.json'))
    spec.update(edition='Direction \u2022 Units 01\u201306 \u2022 Cut 17', timeline='Direction-Cut-17.blend', cut='17',
                movie='Direction-Units-01-06-Cut-17.mp4')
    for su, u in zip(spec['units'], U):
        su['frames'] = u['frames']
        for k in ('scene', 'stem', 'script', 'renderer'):
            if u.get(k): su[k] = u[k]
    mf = []                                                   # Mix-*.flac split: same number of segments per unit as Cut 16
    per = {1: 1, 2: 2, 3: 3, 4: 2, 5: 3, 6: 2}
    for u in U:
        k = per[u['number']]; base = u['frames'] // k; parts = [base] * k; parts[0] += u['frames'] - base * k; mf += parts
    spec['mix_frames'] = mf
    for h in ('pcm_sha256', 'film_sha256', 'prefix_sha256'): spec[h] = 'TO-FILL-BY-finalize_cut17'
    json.dump(spec, open(out + '/production.json', 'w'), indent=2, ensure_ascii=False)
    # ---------- picture: stream-copy concat (no re-encode) + AAC of the mix ----------
    film = f'{out}/Direction-Units-01-06-Cut-17{cfg.get("suffix", "")}.mp4'
    if not skip_video:
        lst = out + '/concat.txt'
        open(lst, 'w').write(''.join(f"file '{P + u['video']}'\n" for u in U))
        # The concat demuxer shifts the first video PTS (+328 ticks = +21 ms here, B-frame delay of the first source not
        # carried over), which moves picture vs sound and changes the Unit 1 prefix hash. Measure it and cancel it exactly.
        def pts0(path, extra=()):
            o = sp.check_output(['ffprobe', '-v', 'error', *extra, '-select_streams', 'v:0', '-show_entries', 'packet=pts',
                                 '-read_intervals', '%+#1', '-of', 'csv=p=0', path]).decode().split()
            return int(o[0])
        tst = out + '/concat-probe.mp4'
        sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-map', '0:v:0', '-c:v', 'copy',
                '-frames:v', '3', tst], check=True)
        shift = pts0(tst) - pts0(P + U[0]['video']); os.remove(tst)
        rep['checks']['concat_pts_shift_ticks'] = shift
        sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-itsoffset', f'{-shift / 15360:.10f}', '-f', 'concat', '-safe', '0',
                '-i', lst, '-i', f'{out}/film-mix.wav', '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                '-movflags', '+faststart', film], check=True)
        nb = sp.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                              'stream=nb_read_packets', '-of', 'csv=p=0', film]).decode().strip()
        rep['checks']['film_frames'] = dict(packets=int(nb), expected=N, ok=int(nb) == N)
        p_f, p_s = pts0(film), pts0(P + U[0]['video'])
        rep['checks']['film_first_video_pts'] = dict(film=p_f, source=p_s, ok=p_f == p_s)
        assert p_f == p_s, f'film video starts at pts {p_f}, source at {p_s}: picture/sound offset'
        rep['film'] = dict(path=film, bytes=os.path.getsize(film), sha256=hashlib.sha256(open(film, 'rb').read()).hexdigest())
        if qa:   # every decoded film frame must equal its per-unit source frame (proves no re-encode / no tone shift)
            def md5s(p):
                o = sp.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-i', p, '-an', '-f', 'framemd5', '-'])
                return [l.split(b',')[-1].strip() for l in o.splitlines() if not l.startswith(b'#')]
            fm = md5s(film); src = sum((md5s(P + u['video']) for u in U), [])
            bad = [i + 1 for i, (x, y) in enumerate(zip(fm, src)) if x != y]
            rep['checks']['picture_framemd5'] = dict(film=len(fm), sources=len(src), mismatches=len(bad), first=bad[:10])
            loud = sp.run(['ffmpeg', '-nostdin', '-v', 'info', '-i', film, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                          capture_output=True, text=True).stderr
            I = re.findall(r'I:\s+(-?[\d.]+) LUFS', loud); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', loud)
            rep['checks']['loudness'] = dict(integrated_LUFS=float(I[-1]) if I else None, true_peak_dBTP=float(TP[-1]) if TP else None)
    rep['film_frames_total'] = N; rep['film_duration_s'] = round(N / FPS, 3)
    json.dump(rep, open(out + '/report.json', 'w'), indent=1, default=str)
    print(json.dumps(rep, indent=1, default=str)[:6000])


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], qa='--qa' in sys.argv, skip_video='--skip-video' in sys.argv)
