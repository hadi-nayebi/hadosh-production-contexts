"""Verify the private R4 and R5 roots against their edited voice, score and registered exit."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

def read(p):
    return json.loads(p.read_text())

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def heads(rows):
    return [row['id'] for row in rows]

def beats(root):
    a = root / 'audio-work'
    sp = read(a / 'speech.json')
    rows = sp['beats']
    cue = read(a / 'cues07.json')
    assert [b['text'] for b in rows] == (a/'Unit-07.txt').read_text().strip().split('\n\n')
    for b in rows:
        assert digest(a / b['path']) == b['sha256']
    assert heads(cue['beats']) == heads(rows)
    assert cue['sha256'] == digest(a / 'Unit-07.wav')
    assert digest(a / 'music07.flac') == sp['music']['sha256']
    return rows, cue, sp['music']

def score(root):
    return subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',
        str(root / 'audio-work/music07.flac'), '-ar','48000','-ac','2','-f','s16le','-'])

def verify(previous, current, lesson=None):
    old, old_cue, old_bed = beats(previous)
    new, cue, bed = beats(current)
    before = {b['id']:b for b in old}
    assert len(old) == 13 and len(new) == 22
    assert sum(len(b['text'].split()) for b in old) == 246
    assert sum(len(b['text'].split()) for b in new) == 264
    assert old_cue['frames'] == 2560 and cue['frames'] == 3340
    assert old_cue['samples_per_channel'] + 26*48000 == cue['samples_per_channel'] == 5344000
    reads = [b['id'] for b in new if b['text'] == before.get(b['id'],{}).get('text')]
    same = [b['id'] for b in new if b['id'] in before and before[b['id']]['sha256'] == b['sha256']]
    assert same == reads == ['B079'], (same,reads)
    assert heads(new) == ['B065.1','B065.2','B066','B066.1','B066.2','B067','B067.1',
        'B068','B068.1','B068.2','B068.3','B070','B076','B071','B071.1','B073','B074','B078','B081','B081.1','B082','B079']
    assert not set(heads(old))-set(heads(new))
    added = [k for k in heads(new) if k not in before]
    assert added == ['B065.1','B065.2','B066.1','B066.2','B067.1','B068.3','B070','B071.1','B081.1']
    assert cue['beats'][-1]['start_sample'] - old_cue['beats'][-1]['start_sample'] == 1248000
    def exit_data(root, clock):
        d = read(root/'filmwork/unit7-build/continuity.json')['next_entrance']
        assert d['frame'] == clock['frames'] and d['last_voice_end_s'] == clock['beats'][-1]['end']
        assert all(r['camera']==d['camera'] for r in d['last_cameras'][-4:])
        return {k:v for k,v in d.items() if k not in ('last_cameras','last_voice_end_s','frame')}
    assert exit_data(previous,old_cue) == exit_data(current,cue)
    rev = current / 'filmwork/unit7-build/spec'
    d = read(rev / 'homes.json')
    receipts = read(lesson if lesson else current / 'checks/lesson.json')
    assert receipts['homes_sha256'] == digest(rev / 'homes.json')
    assert receipts['audio_sha256'] == cue['sha256']
    assert read(rev / 'map.json')['cues'] == {b['id']:b['start'] for b in cue['beats']}
    assert d['axes'] == ['era', 'size', 'defense'] and len(d['rows']) == 12
    assert d['xy'][0] == d['xy'][2] and d['xyz'][0][2] > d['xyz'][2][2]
    entrance = read(rev/'entrance.json')['next_entrance']['homes']
    for r,x,t in zip(entrance,d['xy'],d['rows'],strict=True):
        assert r['xy'] == x and r['word'] == t['word']
    assert all(bed[k]==old_bed[k] for k in ('source_sha256','source_first_sample','gain_db','fade_in','fade_out'))
    assert bed['used_last_sample_exclusive'] - old_bed['used_last_sample_exclusive'] == 1248000
    prior = score(previous)
    extended = score(current)
    assert len(prior)==4192000*4 and len(extended)==5440000*4 and extended.startswith(prior)
    return dict(compared='R4 to R5',unchanged_readings=same,revised=[k for k in heads(new) if k not in same],
        prior_cues_folded_or_retired=[],new_cue_ids=added,same_score_source=True,
        identical_music_prefix_per_channel=len(prior)//4,added_samples_per_channel=1248000,
        same_registered_exit=True,voice_and_timing_sha256=digest(current / 'audio-work/cues07.json'),
        homes_sha256=receipts['homes_sha256'])

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous',type=Path,help='Root folder of Unit 7 R4')
    parser.add_argument('--lesson',type=Path)
    parser.add_argument('--out',type=Path,default=root/'checks/revision.json')
    options = parser.parse_args()
    report = verify(options.previous.resolve(),root,options.lesson)
    options.out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['compared'],report['unchanged_readings'],len(report['revised']))
