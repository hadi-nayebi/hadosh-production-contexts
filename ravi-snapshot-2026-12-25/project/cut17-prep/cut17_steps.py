"""Cut 17 package steps after assemble_cut17.py (Section Zero / Direction). LOCAL ONLY: never pushes, uploads or shares.

Usage:  ~/workspace/tools/audioenv/bin/python cut17_steps.py INPUTS.json OUTDIR STEP [STEP ...] [--final]

OUTDIR is the assemble_cut17.py output folder (film MP4, film-*.wav, Guide/, production.json draft, report.json).
Steps (run in this order by run_cut17.sh):
  package     copy the Cut 16 package (work/cut16) to OUTDIR/package (no caches, no .blend1)
  production  production.json: Cut 17 names + frames (from the draft) + scene/stem of every changed unit; copy the
              new scene .blend files into the package, drop scenes no unit uses any more; check every file a new
              scene depends on resolves inside the package (Blender -b, no render)
  guides      Guide/: Cues.csv, Words.csv, Direction-Cues-01-06.csv, Direction-Cut-17.srt from the assemble step,
              'Picture' column = each unit's scene, check_rows() of the package's production.py
  transcript  Guide/Transcript.md: every cue time and unit range re-timed from the new Cues.csv, scene links and
              cut name updated, word text checked identical to Cut 16
  audio       Audio/Mix-*.flac re-cut from the film's decoded track (Cut 13-16 convention) + pcm/film/prefix hashes;
              separate stems for the Drive Audio folder: OUTDIR/stems/ Music-bed (clean music only), Effects
              (shutters only), Voice -- with proofs: mix == voice + bed + effects sample-exact, no effect energy in
              the bed at any effect position
  master      Direction-Cut-17.blend via the package's assemble_picture.py (link + save, no render), then its check
  sums        SHA256SUMS over the package inventory (deliver.py rules)
  verify      package verify.py --film <Cut 17 film> (hashes, cues, narration vs approved.json, mix, master blend)
--final: strict mode for the real cut: every unit 3-5 must be real (no placeholder) with scene + stem set; README and
  AGENTS.md must name Cut 17 (hand-written handoff). Without --final (dry run) placeholders are allowed and reported.
"""
import csv, hashlib, io, json, os, re, shutil, subprocess as sp, sys
from pathlib import Path
import numpy as np, soundfile as sf

P = Path.home() / 'workspace/projects/section-zero-blender'
C16PKG = P / 'work/cut16'
BLENDER = str(Path.home() / 'workspace/tools/blender-4.3.2/blender')
R, SPF, FPS = 48000, 1600, 30


class Fail(SystemExit):
    pass


def need(ok, msg):
    if not ok:
        print('FAIL:', msg, flush=True)
        raise Fail(1)


def log(rep, step, **kw):
    rep.setdefault(step, {}).update(kw); print(step, json.dumps(kw, default=str)[:1500], flush=True)


def tstr(frames0):
    m, s = divmod(frames0 / FPS, 60); return f'{int(m):02}:{s:06.3f}'


def sha(p):
    with open(p, 'rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


# ------------------------------------------------------------------ steps
def step_package(cfg, out, pkg, rep, final):
    if pkg.exists(): shutil.rmtree(pkg)
    shutil.copytree(C16PKG, pkg, ignore=shutil.ignore_patterns('__pycache__', '*.blend1', '*.pyc'))
    # J6c overlay: renderer code that maps re-timed local frames back to original frames for workshop poses
    ov = Path(__file__).resolve().parent / 'overlay'; laid = []
    for f in sorted(ov.rglob('*.py')):
        dst = pkg / f.relative_to(ov); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, dst); laid.append(str(f.relative_to(ov)))
    need(laid, 'overlay missing (cut17-prep/overlay: opening/retime.py, opening/film.py, render.py)')
    rep.setdefault('overlay', laid)
    log(rep, 'package', source=str(C16PKG), files=sum(1 for _ in pkg.rglob('*') if _.is_file()))


def step_production(cfg, out, pkg, rep, final):
    draft = json.load(open(out / 'production.json'))
    spec = json.load(open(pkg / 'production.json'))
    old_scenes = {u['scene'] for u in spec['units']}
    U = {u['number']: u for u in cfg['units']}
    changed = []
    for su, du in zip(spec['units'], draft['units']):
        n = su['number']; u = U[n]
        su['frames'] = du['frames']
        if n in (3, 4, 5) or (n == 6 and not u.get('cut16_region')):
            if u.get('placeholder'):
                need(not final, f'Unit {n} is still a PLACEHOLDER (TBD): set its real video/mix/bed/frames/scene/stem in the inputs')
                continue
            for k in ('scene', 'stem'):
                need(u.get(k) and 'TBD' not in str(u[k]), f'Unit {n}: "{k}" is TBD in the inputs')
            need(u.get('scene_src'), f'Unit {n}: "scene_src" (the built .blend) is TBD in the inputs')
            src = P / u['scene_src']; need(src.is_file(), f'Unit {n}: scene_src missing: {src}')
            dst = pkg / u['scene']; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)
            su['scene'], su['stem'] = u['scene'], u['stem']
            for k in ('script', 'renderer'):
                if u.get(k): su[k] = u[k]
            if u.get('pause_map') == 'plan':          # J6c: scene is re-timed; renderer maps back via production.json
                pu = json.load(open(P / 'clean-music/logs/plan.json'))['units'][str(n)]
                su['retime'] = dict(orig_frames=pu['orig_frames'], pauses=pu['pauses'])
            changed.append(dict(unit=n, scene=u['scene'], stem=u['stem'], src=str(src), sha256=sha(dst)))
    for k in ('edition', 'timeline', 'cut', 'movie', 'mix_frames'): spec[k] = draft[k]
    need(sum(spec['mix_frames']) == sum(u['frames'] for u in spec['units']), 'mix_frames do not add up to the film')
    for h in ('pcm_sha256', 'film_sha256', 'prefix_sha256'): spec[h] = '0' * 64   # placeholder digest, replaced by the audio step (verify.py fails on it)
    new_scenes = {u['scene'] for u in spec['units']}
    dropped = sorted(old_scenes - new_scenes)
    for s in dropped: (pkg / s).unlink(missing_ok=True)
    old_tl = pkg / 'Direction-Cut-16.blend'
    if old_tl.exists(): old_tl.unlink()
    json.dump(spec, open(pkg / 'production.json', 'w'), indent=2, ensure_ascii=False); open(pkg / 'production.json', 'a').write('\n')
    # dependency check of each copied scene (no render, one thread)
    deps = []
    probe = ("import bpy,json,os\nr=[]\n"
             "for c in (bpy.data.libraries,bpy.data.images,bpy.data.sounds,bpy.data.fonts,bpy.data.movieclips):\n"
             " for d in c:\n  fp=getattr(d,'filepath','') or ''\n"
             "  if not fp or fp=='<builtin>' or (getattr(d,'packed_file',None) is not None): continue\n"
             "  a=os.path.abspath(bpy.path.abspath(fp,library=getattr(d,'library',None)))\n"
             "  r.append([type(d).__name__,d.name,fp,a,os.path.exists(a)])\nsc=[(x.name,x.frame_start,x.frame_end,len(x.timeline_markers),x.get('retime')) for x in bpy.data.scenes]\nprint('DEPS'+json.dumps(dict(file=bpy.data.filepath,objects=len(bpy.data.objects),scenes=sc,deps=r)))\n")
    for c in changed:
        o = sp.run([BLENDER, '-b', '-t', '1', '--factory-startup', str(pkg / c['scene']), '--python-expr', probe],
                   capture_output=True, text=True, timeout=300)
        line = [l for l in o.stdout.splitlines() if l.startswith('DEPS')]
        need(line, f'Unit {c["unit"]}: could not read scene dependencies ({o.stderr[-300:]})')
        D = json.loads(line[0][4:]); d = D['deps']
        need(D['file'] and D['objects'] > 0, f'Unit {c["unit"]}: scene did not load ({D})')
        bad = [x for x in d if not x[4] or not Path(x[3]).resolve().is_relative_to(pkg.resolve())]
        su = next(x for x in spec['units'] if x['number'] == c['unit'])
        timed = [x for x in D['scenes'] if (x[1], x[2]) == (1, su['frames']) and x[3] == su['cues']]
        if timed and su.get('retime'):
            need(json.loads(timed[0][4] or 'null') == su['retime'], f"Unit {c['unit']}: scene['retime'] {timed[0][4]} differs from production.json retime {su['retime']} (re-time the scene with kit/retime_scene.py from the plan)")
        need(timed, f"Unit {c['unit']}: scene timing {D['scenes']} does not match the unit movie (frames 1..{su['frames']}, "
                    f"{su['cues']} markers). The pause edits exist only in the assembled movie: the scene must be re-timed "
                    f"with the same pause map (as Picture-02-FINAL.blend was) before it can be published")
        deps.append(dict(unit=c['unit'], objects=D['objects'], scenes=D['scenes'], dependencies=len(d), outside_or_missing=bad[:10]))
        need(not bad, f'Unit {c["unit"]}: {len(bad)} dependencies missing or outside the package, e.g. {bad[:3]}')
    log(rep, 'production', changed=changed, dropped_scenes=dropped, deps=deps,
        placeholders=[n for n in (3, 4, 5) if U[n].get('placeholder')])


def step_guides(cfg, out, pkg, rep, final):
    spec = json.load(open(pkg / 'production.json')); g = pkg / 'Guide'
    (g / 'Direction-Cut-16.srt').unlink(missing_ok=True)
    shutil.copy2(out / 'Guide/Direction-Cut-17.srt', g / 'Direction-Cut-17.srt')
    scene = {u['number']: u['scene'] for u in spec['units']}
    for name, dst in (('Cues.csv', g / 'Cues.csv'), ('Words.csv', g / 'Words.csv'), ('Direction-Cues-01-06.csv', pkg / 'Direction-Cues-01-06.csv')):
        raw = open(out / 'Guide' / name, encoding='utf-8-sig').read(); rows = list(csv.DictReader(io.StringIO(raw)))
        if 'Picture' in rows[0]:
            for r in rows: r['Picture'] = scene[int(r['Unit'])]
        o = io.StringIO(); w = csv.DictWriter(o, fieldnames=list(rows[0].keys()), lineterminator='\r\n' if '\r\n' in raw else '\n')
        w.writeheader(); w.writerows(rows); open(dst, 'w', encoding='utf-8-sig').write(o.getvalue())
    # words unchanged vs Cut 16, cue rows valid for the new manifest
    for name, src in (('Cues.csv', C16PKG / 'Guide/Cues.csv'), ('Words.csv', C16PKG / 'Guide/Words.csv')):
        a = [(r['Cue'], r.get('Words', r.get('Word'))) for r in csv.DictReader(open(src, encoding='utf-8-sig'))]
        b = [(r['Cue'], r.get('Words', r.get('Word'))) for r in csv.DictReader(open(g / name, encoding='utf-8-sig'))]
        need(a == b, f'{name}: words or cue order differ from Cut 16')
    srt_a = re.sub(r'\d\d:\d\d:\d\d,\d\d\d', '', open(C16PKG / 'Guide/Direction-Cut-16.srt', encoding='utf-8-sig').read())
    srt_b = re.sub(r'\d\d:\d\d:\d\d,\d\d\d', '', open(g / 'Direction-Cut-17.srt', encoding='utf-8-sig').read())
    need(srt_a.strip() == srt_b.strip(), 'SRT text differs from Cut 16 (only times may change)')
    r = sp.run([sys.executable, '-c', 'import csv,production as p;s=p.load();'
                'p.check_rows(s,list(csv.DictReader(open("Guide/Cues.csv",encoding="utf-8-sig"))));print("rows ok")'],
               cwd=pkg, capture_output=True, text=True)
    need(r.returncode == 0, 'check_rows: ' + (r.stderr or r.stdout)[-400:])
    log(rep, 'guides', check_rows='pass', words_vs_cut16='identical', srt_text_vs_cut16='identical')


def step_transcript(cfg, out, pkg, rep, final):
    spec = json.load(open(pkg / 'production.json'))
    rows = list(csv.DictReader(open(pkg / 'Guide/Cues.csv', encoding='utf-8-sig')))
    first = {r['Cue']: int(r['Master first']) for r in rows}
    t = open(C16PKG / 'Guide/Transcript.md', encoding='utf-8').read()
    N = sum(u['frames'] for u in spec['units'])
    seen = set()
    def cue(m):
        c = m.group(2); need(c in first, f'Transcript cue {c} not in Cues.csv'); seen.add(c)
        return f'**{tstr(first[c] - 1)} · {c}**'
    t = re.sub(r'\*\*(\d\d:\d\d\.\d\d\d) · (B\d+(?:\.\d+)?)\*\*', cue, t)
    need(seen == set(first), f'Transcript cues differ from Cues.csv: {sorted(set(first) ^ seen)[:5]}')
    # unit range lines, in order
    starts = [0]
    for u in spec['units']: starts.append(starts[-1] + u['frames'])
    k = iter(range(6)); hits = []
    def rng(m):
        i = next(k); u = spec['units'][i]; name = Path(u['scene']).name; hits.append(i)
        return f'{tstr(starts[i])}–{tstr(starts[i + 1])} · [{name}](../{u["scene"]})'
    t = re.sub(r'^(\d\d:\d\d\.\d\d\d)–(\d\d:\d\d\.\d\d\d) · \[[^\]]+\]\(\.\./[^)]+\)', rng, t, flags=re.M)
    need(len(hits) == 6, f'found {len(hits)} unit range lines, expected 6')
    t = t.replace('Cut 16', 'Cut 17').replace('Direction-Cut-16.srt', 'Direction-Cut-17.srt')
    t = re.sub(r'Units 1–6 · \d\d:\d\d\.\d\d\d', f'Units 1–6 · {tstr(N)}', t)
    strip = lambda s: re.sub(r'\d\d:\d\d\.\d\d\d|\(\.\./[^)]+\)|\[[^\]]+\.blend\]|Cut 1[67]|Direction-Cut-1[67]', '', s)
    need(strip(t) == strip(open(C16PKG / 'Guide/Transcript.md', encoding='utf-8').read()), 'Transcript words changed (only times/links may)')
    open(pkg / 'Guide/Transcript.md', 'w', encoding='utf-8').write(t)
    log(rep, 'transcript', cues=len(seen), unit_ranges=6, duration=tstr(N), words='identical to Cut 16')


def step_audio(cfg, out, pkg, rep, final):
    spec = json.load(open(pkg / 'production.json'))
    film = Path(json.load(open(out / 'report.json'))['film']['path'])
    FR = sum(u['frames'] for u in spec['units'])
    track = sp.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(film), '-vn', '-af', f'atrim=end_sample={FR * SPF}', '-f', 's24le', '-'])
    need(len(track) == FR * SPF * 6, f'film track has {len(track) // 6} samples, expected {FR * SPF}')
    for f in (pkg / 'Audio').glob('*.flac'): f.unlink()
    off = 0
    for f, n in zip(spec['mix'], spec['mix_frames']):
        seg = track[off:off + n * SPF * 6]; off += n * SPF * 6
        sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 's24le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'flac',
                '-sample_fmt', 's32', '-bits_per_raw_sample', '24', str(pkg / f)], input=seg, check=True)
    spec['pcm_sha256'] = hashlib.sha256(track).hexdigest(); spec['film_sha256'] = sha(film)
    pre = hashlib.sha256()
    pr = sp.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(film), '-frames:v', '1356', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
    for chunk in iter(lambda: pr.stdout.read(1 << 20), b''): pre.update(chunk)
    pr.wait(); spec['prefix_sha256'] = pre.hexdigest()
    c16 = json.load(open(C16PKG / 'production.json'))
    json.dump(spec, open(pkg / 'production.json', 'w'), indent=2, ensure_ascii=False); open(pkg / 'production.json', 'a').write('\n')
    # ---- stems: clean music bed, effects alone, voice alone (for the Drive Audio folder; voice stays private)
    mix, _ = sf.read(out / 'film-mix.wav', dtype='float32'); bed, _ = sf.read(out / 'film-bed.wav', dtype='float32')
    fx = np.zeros_like(mix); starts = [0]
    for u in sorted(cfg['units'], key=lambda u: u['number']): starts.append(starts[-1] + u['frames'])
    placed = []
    for i, u in enumerate(sorted(cfg['units'], key=lambda u: u['number'])):
        e = u.get('effects')
        if not e: continue
        a = starts[i] * SPF
        if isinstance(e, str):                                   # full-unit-length effects track
            x, r = sf.read(P / e, dtype='float32', always_2d=True); need(r == R and len(x) == u['frames'] * SPF, f'unit {u["number"]} effects length')
            x = x if x.shape[1] == 2 else x.repeat(2, 1); fx[a:a + len(x)] += x
            nz = np.flatnonzero(np.abs(x).max(1) > 0); placed.append(dict(unit=u['number'], first_sample_local=int(nz[0]) if len(nz) else None, src=e))
        else:                                                    # list of {wav, sample_offset}
            for ev in e:
                x, r = sf.read(P / ev['wav'], dtype='float32', always_2d=True); x = x if x.shape[1] == 2 else x.repeat(2, 1)
                s = a + int(ev['sample_offset']); fx[s:s + len(x)] += x
                placed.append(dict(unit=u['number'], first_sample_local=int(ev['sample_offset']), frame_local=ev['sample_offset'] / SPF + 1, src=ev['wav']))
    voice = mix - bed - fx
    # proofs: (1) mix == voice + bed + effects (definitional, float32 exact) (2) each effect is in the mix, not in the bed:
    # subtracting it from the mix lowers energy at that spot, and the bed carries no transient there.
    proofs = []
    for p in placed:
        if p['first_sample_local'] is None: continue
        s = starts[[u['number'] for u in sorted(cfg['units'], key=lambda u: u['number'])].index(p['unit'])] * SPF + p['first_sample_local']
        w = slice(s, s + 4800)
        e_fx = float(np.sqrt((fx[w] ** 2).mean())); e_bed_hp = float(np.sqrt((np.diff(bed[w], axis=0) ** 2).mean()))
        e_bed_ref = float(np.sqrt((np.diff(bed[s - 48000:s - 4800], axis=0) ** 2).mean()))
        proofs.append(dict(unit=p['unit'], film_s=round(s / R, 3), effect_rms=e_fx, bed_hf_rms_at_effect=e_bed_hp,
                           bed_hf_rms_1s_before=e_bed_ref, bed_clean=e_bed_hp < 2 * e_bed_ref + 1e-6))
        need(e_fx > 1e-4, f'unit {p["unit"]}: effect track is silent at its placement')
        need(e_bed_hp < 2 * e_bed_ref + 1e-6, f'unit {p["unit"]}: the music bed has a transient at the shutter (effect baked into music?)')
    sd = out / 'stems'; sd.mkdir(exist_ok=True)
    for name, x in (('Direction-Cut-17-Music-bed.flac', bed), ('Direction-Cut-17-Effects.flac', fx), ('Direction-Cut-17-Voice-PRIVATE.flac', voice)):
        sf.write(sd / name, np.clip(x, -1, 1), R, subtype='PCM_24')
    (sd / 'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.name}\n' for f in sorted(sd.glob('*.flac'))))
    log(rep, 'audio', flacs=len(spec['mix']), pcm_sha256=spec['pcm_sha256'], film_sha256=spec['film_sha256'],
        prefix_sha256=spec['prefix_sha256'], prefix_matches_cut16=spec['prefix_sha256'] == c16['prefix_sha256'],
        effects=placed, effect_proofs=proofs, stems=str(sd),
        note='Voice stem is an isolated recording: Drive Audio folder (private) only, never the public package')
    need(spec['prefix_sha256'] == c16['prefix_sha256'], 'Unit 1 picture prefix differs from Cut 16 (locked unit changed!)')


def step_master(cfg, out, pkg, rep, final):
    env = dict(os.environ, PATH=str(Path(BLENDER).parent) + ':' + os.environ['PATH'])
    a = sp.run([BLENDER, '--factory-startup', '-b', '-t', '1', '--app-template', 'Video_Editing', '-Y', '--python-exit-code', '1',
                '-P', str(pkg / 'assemble_picture.py')], cwd=pkg, capture_output=True, text=True, env=env, timeout=900)
    (out / 'master.log').write_text(a.stdout + a.stderr)
    need(a.returncode == 0 and (pkg / 'Direction-Cut-17.blend').is_file(), 'master timeline build failed, see master.log: ' + a.stdout[-500:])
    c = sp.run([BLENDER, '--factory-startup', '-b', '-t', '1', '-Y', str(pkg / 'Direction-Cut-17.blend'), '--python-exit-code', '1',
                '-P', str(pkg / 'assemble_picture.py'), '--', 'check'], cwd=pkg, capture_output=True, text=True, env=env, timeout=900)
    need(c.returncode == 0, 'master timeline check failed: ' + (c.stdout + c.stderr)[-500:])
    log(rep, 'master', built='Direction-Cut-17.blend', check='pass',
        summary=[l for l in a.stdout.splitlines() if l.startswith(('LINK OK', 'Verified'))])


def step_sums(cfg, out, pkg, rep, final):
    if final:
        for f in ('README.md', 'AGENTS.md'):
            need('Cut 17' in (pkg / f).read_text(encoding='utf-8'), f'{f} has no Cut 17 handoff yet (write it by hand, then rerun sums)')
    r = sp.run([sys.executable, '-c', 'import deliver as d;from pathlib import Path;r=Path(".").resolve();'
                'f=d.inventory(r);d.checksums(r,f,write=True);print(len(f))'], cwd=pkg, capture_output=True, text=True)
    need(r.returncode == 0, 'SHA256SUMS: ' + (r.stderr or r.stdout)[-400:])
    log(rep, 'sums', files=int(r.stdout.strip().splitlines()[-1]),
        readme_mentions_cut17='Cut 17' in (pkg / 'README.md').read_text(encoding='utf-8'))


def step_verify(cfg, out, pkg, rep, final):
    film = json.load(open(out / 'report.json'))['film']['path']
    env = dict(os.environ, PATH=str(Path(BLENDER).parent) + ':' + os.environ['PATH'])
    r = sp.run([sys.executable, 'verify.py', '--film', film], cwd=pkg, capture_output=True, text=True, env=env, timeout=1800)
    (out / 'verify.log').write_text(r.stdout + r.stderr)
    need(r.returncode == 0, 'verify.py failed: ' + (r.stdout + r.stderr)[-600:])
    log(rep, 'verify', result=[l for l in r.stdout.splitlines() if l.startswith('Verified')])


STEPS = dict(package=step_package, production=step_production, guides=step_guides, transcript=step_transcript,
             audio=step_audio, master=step_master, sums=step_sums, verify=step_verify)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; final = '--final' in sys.argv
    cfg = json.load(open(args[0])); out = Path(args[1]).resolve(); pkg = out / 'package'
    rp = out / 'steps-report.json'; rep = json.load(open(rp)) if rp.exists() else {}
    rep['mode'] = 'final' if final else 'dry-run'
    for s in args[2:]:
        need(s in STEPS, f'unknown step {s}')
        try:
            STEPS[s](cfg, out, pkg, rep, final)
        finally:
            json.dump(rep, open(rp, 'w'), indent=1, default=str)
