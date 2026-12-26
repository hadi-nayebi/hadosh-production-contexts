"""One QA checklist for every unit. Each check returns (id, status 'pass'|'fail'|'flag', evidence).
Frame-reading helpers take plain numbers so the same code works on any unit's QA data.
"""
import style, exits

CHECKLIST = [
    ('spelling',   'Every on-screen word matches the locked transcript / label list'),
    ('sync',       'Each word cue lands within +-1 frame of the spoken word'),
    ('contrast',   'Text contrast >= 3:1 (large) / 4.5:1 (small) against what is behind it'),
    ('text_size',  'Cap height >= 24 px at 720p (phone legibility)'),
    ('safe_area',  'Text inside title-safe, objects inside action-safe'),
    ('frames',     'No black, frozen-by-mistake or stuttered frames; no flicker'),
    ('loudness',   'Integrated -14.5 LUFS +-0.5, true peak <= -1 dBTP'),
    ('clicks',     'No clicks at take joins or unit joins'),
    ('music',      'Music is one untouched run inside the unit (sample-exact), volume only'),
    ('handoff',    'First/last frames match the neighbouring unit (camera, set, sign)'),
    ('exits',      'Same asset type never exits differently within a few seconds (incl. across unit joins)'),
    ('environment','Same environment looks the same (shadows, light, sign; render preset; fast-path look match)'),
]

def spelling(expected_words, seen_words):
    norm = lambda w: w.strip().strip('.,?!"\'').lower()
    miss = [w for w in expected_words if norm(w) not in {norm(s) for s in seen_words}]
    return ('spelling', 'pass' if not miss else 'fail', 'missing/misspelt: %s' % miss if miss else '%d words ok' % len(expected_words))

def sync(pairs, tol=1):
    """pairs: list of (label, cue_frame, word_frame)."""
    off = [(l, c - w) for l, c, w in pairs if abs(c - w) > tol]
    return ('sync', 'pass' if not off else 'flag', '%d/%d within +-%d frame; off: %s' % (len(pairs) - len(off), len(pairs), tol, off))

def text(labels):
    """labels: list of (name, cap_px, fg_hex, bg_hex)."""
    bad = []
    for n, px, fg, bg in labels:
        ok, d = style.text_ok(px, fg, bg)
        if not ok: bad.append('%s: %s' % (n, d))
    return ('text_size/contrast', 'pass' if not bad else 'flag', '; '.join(bad) or '%d labels ok' % len(labels))

def safe_area(boxes):
    bad = [n for n, b in boxes if not style.inside_safe(b)]
    return ('safe_area', 'pass' if not bad else 'flag', 'outside title-safe: %s' % bad if bad else 'all inside')

def frames(mean_lum, black_level=8, flicker_jump=12, allowed_jumps=()):
    """mean_lum: per-frame mean luminance (0-255). Black frames and isolated up-down jumps (flicker)."""
    black = [i + 1 for i, v in enumerate(mean_lum) if v < black_level]
    flick = [i + 1 for i in range(1, len(mean_lum) - 1)
             if abs(mean_lum[i] - mean_lum[i - 1]) > flicker_jump and abs(mean_lum[i + 1] - mean_lum[i]) > flicker_jump
             and (i + 1) not in allowed_jumps]
    st = 'pass' if not black and not flick else 'fail'
    return ('frames', st, 'black %s, flicker %s' % (black[:10], flick[:10]))

def exit_neighbourhood(plan, window_s=5.0):
    f = plan.neighbourhood_check(window_s)
    return ('exits', 'pass' if not f else 'flag', '; '.join('%(type)s: %(a)s %(a_kind)s @%(a_frame)d vs %(b)s %(b_kind)s @%(b_frame)d (%(gap_s)ss)' % x for x in f) or 'no mixed exits nearby')

def environment(preset_rows, look=None):
    bad = [r[0] for r in preset_rows if not r[1]]
    st = 'pass' if not bad and (look is None or look['ok']) else 'fail'
    ev = 'preset mismatches: %s' % bad if bad else 'render preset matches'
    if look is not None: ev += '; look-match mean %.2f p99 %.0f big %.2f%%' % (look['mean'], look['p99'], look['big_pct'])
    return ('environment', st, ev)

def report(rows, title='QA'):
    icon = dict(passed='PASS', fail='FAIL', flag='FLAG')
    out = ['# ' + title, '', '| Check | Result | Evidence |', '|---|---|---|']
    out += ['| %s | %s | %s |' % (r[0], r[1].upper(), r[2]) for r in rows]
    return '\n'.join(out)

def join_music(bed, voice, sr, join_s, window_s=4.0, step_s=0.5, floor_db=-55.0, max_low_s=1.0, voice_db=-45.0):
    """Music level across a unit join (Cut 16 lesson, Dec 23 2026). bed/voice: mono or stereo float arrays of the
    separated music bed and voice for the film; join_s: join time in seconds. Measures RMS dBFS of the bed per
    step_s from join_s-window_s to join_s+window_s; FAIL if the bed stays below floor_db for more than max_low_s (contiguous)
    while the voice is active (voice RMS > voice_db) in those steps."""
    import numpy as np
    m = lambda a: a.mean(1) if a.ndim == 2 else a
    b, v = m(bed), m(voice); n = int(step_s * sr); rows = []
    t = join_s - window_s
    while t < join_s + window_s:
        i = int(t * sr); seg_b, seg_v = b[i:i+n], v[i:i+n]
        db = lambda s: 20 * np.log10(np.sqrt((s.astype(float) ** 2).mean()) + 1e-12) if len(s) else -200.0
        rows.append((round(t, 2), db(seg_b), db(seg_v))); t += step_s
    run = best = 0                      # longest CONTIGUOUS low stretch (a score's own brief quiet beat is not a drop)
    for r in rows:
        run = run + 1 if (r[1] < floor_db and r[2] > voice_db) else 0; best = max(best, run)
    low_s = best * step_s
    st = 'fail' if low_s > max_low_s else 'pass'
    return ('music_join', st, 'join %.2f s: min bed %.1f dB; %.1f s below %.0f dB under voice' % (join_s, min(r[1] for r in rows), low_s, floor_db))
