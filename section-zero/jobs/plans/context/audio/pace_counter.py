#!/usr/bin/env python3
"""Settled syllable counter for narration pace (row 24682 AUDIO-PACE-LATE, 2026-12-13).

ONE counter, used by every pace claim: hand/dictionary syllables (CMU citation
form) over speech-only seconds (silences >=0.05 s below -35 dBFS removed, the
audit/mk.py definition). Band 4.8-5.4 syl/s (VOICE_FAL.md, Hadi-approved takes).

Citation-form choices, fixed here so counts never drift between workers:
toward=2, idea=3, usually=4, direction=3, every=2, different=3, AI=2 (A-I),
ChatGPT=4 (chat-G-P-T), boatness/houseness = 2 by parts. Compressed speech
forms (toward->1, idea->2) are NOT used; where a verdict would flip under
compression, the report says so instead of silently switching counters.
The vowel-group heuristic (work/audio-layer/syl.py) is retired for pace:
it counted B103.7 as 37 syl (5.84) where the hand count is 34 (5.37, in band).

usage: pace_counter.py "<line text>" [take.wav]   -> syl [speech_s pace verdict]
       pace_counter.py --selftest
"""
import re, subprocess, sys

MULTI = {'closer': 2, 'likely': 2, 'usually': 4, 'nearest': 2, 'sometimes': 2,
         'beside': 2, 'picture': 2, 'pattern': 2, 'houseboat': 2, 'houseboats': 2,
         'cutter': 2, 'cutters': 2, 'patrols': 2, 'patrol': 2, 'history': 3,
         'designed': 2, 'purpose': 2, 'arrow': 2, 'direction': 3,
         'perpendicular': 5, 'toward': 2, 'idea': 3, 'pointed': 2, 'others': 2,
         'transport': 2, 'single': 2, 'reaches': 2, 'surface': 2, 'seeing': 2,
         'inside': 2, 'looking': 2, 'later': 2, 'calculator': 4, 'any': 2,
         'pieces': 2, 'boatness': 2, 'houseness': 2, 'different': 3, 'added': 2,
         'vessel': 2, 'travel': 2, 'water': 2, 'assistant': 3, 'models': 2,
         'model': 2, 'context': 2, 'window': 2, 'everything': 3, 'reading': 2,
         'ai': 2, 'every': 2, 'before': 2, 'meaning': 2, 'faces': 2, 'after': 2,
         'borrowing': 3, 'ahead': 2, 'bias': 2, 'sentence': 2, 'again': 2,
         'borrows': 2, 'somewhere': 2, 'episodes': 3, 'follow': 2, 'paper': 2,
         'chatgpt': 4, 'language': 2, 'other': 2, 'repeat': 2,
         'houses': 2, 'plurality': 4, 'people': 2, 'also': 2,
         'calculators': 4, 'chatbot': 2, 'chatbots': 2}  # L-798 exec1241-1214

def syl(text):
    """Hand/dictionary syllable count; unlisted words count 1 (verify new
    multisyllabic words by dictionary and add them here, never guess)."""
    ws = re.findall(r"[A-Za-z']+", text.lower().replace('’', "'"))
    return sum(MULTI.get(w.replace("'", ""), 1) for w in ws)

def speech_s(path):
    e = subprocess.run(['ffmpeg', '-v', 'info', '-i', path, '-af',
                        'silencedetect=noise=-35dB:d=0.05', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.e-]+)', e)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.e-]+)', e)]
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                'format=duration', '-of', 'csv=p=0', path],
                               capture_output=True, text=True).stdout)
    if len(en) < len(st):
        en.append(dur)
    return dur - sum(b - a for a, b in zip(st, en))

def pace(text, path):
    n, s = syl(text), speech_s(path)
    return n, s, n / s

SELFTEST = [
    ("The closer a word is, the more likely it is to be picked. Usually it's the nearest. Sometimes, the one just beside it. This time, town.", 34),  # B103.7
    ("Let's keep a picture of this pattern, too.", 10),  # B040
    ("Where could its arrow go? There's no direction left in this room that's perpendicular to all three.", 24),  # B047
    ("Boatness, houseness: different words, the same kind of idea.", 15),  # B091.2
    ("In the next episodes, we'll follow that one paper all the way to ChatGPT, and see how language models grew so far, so fast, in less than ten years.", 38),  # B107.1
    ("Most people first met language models as chatbots. We can also see them as text calculators: keep the meaning, change the language.", 32),  # B086.4 hand count exec1231, L-798
    ("Other steps repeat too. Boat to boats, house to houses: one direction, toward plurality.", 23),  # B082.2
]

if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        bad = [(t, syl(t), want) for t, want in SELFTEST if syl(t) != want]
        print('selftest', 'FAIL ' + str(bad) if bad else f'PASS {len(SELFTEST)}/{len(SELFTEST)}')
        sys.exit(1 if bad else 0)
    text = sys.argv[1]
    if len(sys.argv) > 2:
        n, s, p = pace(text, sys.argv[2])
        print(f'syl {n} speech {s:.3f} pace {p:.3f} {"IN" if 4.8 <= p <= 5.4 else "OUT"} (band 4.8-5.4)')
    else:
        print(f'syl {syl(text)}')
