# Authoring aid (not part of the film): writes the round 4 sound (plan/SOFT.md, "Sound") into scratch.video.json, then makes
# video.json the deliverable: an exact copy of scratch.video.json. Run last, after grammar_v4.py. Every value has its reason.
# Measurements behind the values (tools run Dec 15, recorded here so they can be re-checked):
#  - score stems (keys, pad, pulse; 150 s each): bar lines at 0.56 + 3.62k s; the score's own full stop is silent from
#    80.5 to 81.5 s (keys and pad both under -120 dB); its last chord decays out by 149.5 s; the pulse plays 42-80 and 126-146 s
#  - onset rate (spectral-flux peaks per second): Section Zero's score 1.77/s; keys 4.35/s; pad 2.69/s; pulse 3.49/s
#  - long-term voice spectrum, relative to its own 300-3000 Hz level: take01 is within 0.6 dB of the master recording
#    from 300 Hz to 6 kHz and from 8 to 16 kHz (-3.1 dB at 6-8 kHz); the older cloned lines were 5-16 dB darker above 4 kHz
#  - harmony match for each splice (12-bin chroma, cosine, half-bar windows of keys+pad): 47.62 -> 33.14: 0.92;
#    116.40 -> 129.07: 0.97
import json
ROOT = '/home/claude/q4/wt/'
V = json.load(open(ROOT + 'scratch.video.json'))
cues = json.load(open(ROOT + 'cues.json'))
LEAD = 1.6
W = {L['id']: L for L in cues['lines']}
def first(i): return W[i]['words'][0]['s'] + LEAD
def last(i): return W[i]['words'][-1]['e'] + LEAD

for k in ('keys', 'pad'):
    V['assets'][k] = {"kind": "audio", "src": f"assets/audio/score/{k}.flac", "why": "score stem (CREDITS.md)"}
V['assets'].pop('pulse', None)

XF = 0.04
P1 = [0.56, 47.62]            # bars 0-12 of the score
P2 = [33.14, 116.40]          # repeats bars 9-12 (harmony match 0.92), then runs through the score's own stop to bar 32
P3 = [129.07, 150.0]          # skips 3.5 bars (harmony match 0.97) into the score's last section
START = -0.72
# where things land in the film (each splice overlaps the previous piece by the crossfade)
off2 = START + (P1[1] - P1[0]) - XF - P2[0]
off3 = off2 + P2[1] - XF - P3[0]
stop_film = [80.5 + off2, 81.5 + off2]
pause = [last('tryit'), first('dock')]
assert pause[0] - 0.05 <= stop_film[0] and stop_film[1] <= pause[1], (stop_film, pause)
end_film = 149.5 + off3
assert V['duration'] - 0.6 <= end_film <= V['duration'], end_film

V['audio'] = {
  "sampleRate": 48000,
  "why": ("Soft sound (plan/SOFT.md): the voice, one continuous take, carries the film; under it a warm sustained bed and nothing "
          "else. explainer-audio-mix: music 22 dB under the voice, gentle ducking, -14 LUFS, -1 dBTP, no noise bed."),
  "voice": {"lufs": -16, "eq": {},
            "eq_why": ("no tone change: take01's long-term spectrum is within 0.6 dB of Hadi's master recording from 300 Hz to 6 kHz "
                       "and from 8 to 16 kHz, so the presence lift the older cloned lines needed (+9 dB at 7.5 kHz) would only "
                       "make this take hiss and sound sharp")},
  "music": {
    "stems": [{"asset": "pad", "gain_db": 0,
               "why": "the pad is the bed: sustained chords, no attacks, centred at 250 Hz, below the voice's presence range"},
              {"asset": "keys", "gain_db": -6,
               "why": ("the piano carries the harmony and the melody, so it stays, a step behind the pad: its notes (4.35 onsets a second, "
                       "against 1.77 in Section Zero's score) are what can make the bed feel busy")}],
    "stems_why": ("the pulse stem is left out: it is a low beat (3.5 hits a second, crest 21 dB), and a beat under a calm explanation "
                  "tells the viewer to hurry, which is the sharpness Hadi asked us to remove"),
    "edit": {"start": START, "pieces": [P1, P2, P3], "xfade": XF,
             "why": (f"The score is placed so that its own full stop (source 80.5-81.5 s) falls at {stop_film[0]:.2f}-{stop_film[1]:.2f} s, "
                     f"inside the pause after 'I tied my boat at the...' ({pause[0]:.2f}-{pause[1]:.2f} s): the music goes quiet exactly "
                     "while the viewer is invited to answer, and comes back with 'You probably thought dock'. To get there, bars 9-12 "
                     "play twice (spliced on a bar line where the harmony matches, 0.92). After the stop, 3.5 bars are skipped "
                     f"(116.40 -> 129.07, harmony match 0.97) so the score's last section, the brightest one, begins at {P2[1]+off2:.2f} s, "
                     f"at the end of the series promise, carries the invitation, and its last chord dies away at {end_film:.2f} s, as the "
                     f"film ends ({V['duration']} s). The film starts 0.72 s into the score; the fade-in covers that.")},
    "under_voice_db": 22,
    "duck": {"depth": 6, "attack": 0.05, "release": 0.7,
             "why": ("6 dB, the gentle end of the 6-12 dB range, and a slow 0.7 s release: the music barely rises in the 0.6 s gaps "
                     "between sentences, so it never pumps; the 22 dB separation is set on the line with the least margin")},
    "automation": [[0, -60], [1.4, 0], [round(V['duration'] - 0.8, 2), 0], [V['duration'], -40]],
    "automation_why": ("only two moves: the bed fades in under the first token, before the first word (1.6 s), and fades out over the "
                       "last 0.8 s of the end title as the score's last chord ends; every other change in the music is the score's own")
  },
  "effects": [],
  "effects_why": ("no sound effects: in the soft film nothing lands, hits or clicks; motes drift and settle, words fade in, the camera "
                  "glides. An effect would be a sound with no visible cause, and the score's own stop is the one designed moment"),
  "master": {"lufs": -14, "true_peak": -1}
}
json.dump(V, open(ROOT + 'scratch.video.json', 'w'), indent=1, ensure_ascii=False)
json.dump(V, open(ROOT + 'video.json', 'w'), indent=1, ensure_ascii=False)
print(f"stop {stop_film[0]:.2f}-{stop_film[1]:.2f} in pause {pause[0]:.2f}-{pause[1]:.2f}; last section from {P2[1]+off2:.2f}; end {end_film:.2f}")
