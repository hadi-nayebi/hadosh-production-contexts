"""Verify the private R5 and R6 roots against their edited voice, score and registered exit."""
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
    assert len(old)==22 and sum(len(r['text'].split()) for r in old)==264
    assert old_cue['frames']==3340 and cue['frames']==3160
    assert old_cue['samples_per_channel']==5344000
    assert cue['samples_per_channel']==5056000
    assert heads(old)[:2]==['B065.1','B065.2']
    assert heads(new)==['B066','B066.1','B066.2','B067','B067.2','B067.1',
        'B068','B068.1','B068.2','B068.3','B070','B076','B071','B071.1',
        'B073','B074','B078','B078.1','B081','B081.1','B081.2','B081.3','B082','B079']
    same=[b['id'] for b in new if b['id'] in before and before[b['id']]['sha256']==b['sha256']]
    reads=[b['id'] for b in new if b['text']==before.get(b['id'],{}).get('text')]
    assert same==reads==['B066.1','B066.2','B067.1','B071.1','B073','B074','B079'],(same,reads)
    added=[k for k in heads(new) if k not in before]
    retired=[k for k in heads(old) if k not in heads(new)]
    assert retired==['B065.1','B065.2']
    spoken={b['id']:b['text'] for b in new}
    # Keep production directions out of the opening. Compare the actual
    # words and their recorded performances as well as each cue ID.
    assert spoken['B066']=='Which words live in this neighborhood? Cabin. Cottage. Mansion.'
    lesson_text=" ".join(spoken.values()).lower()
    assert not any(k in lesson_text for k in ('defense','army','pull back','now go the other way','houseness'))
    assert 'how strongly does it suggest wood?' in lesson_text
    # December 13 A5. Four shorter cue files preserve the whole B081 sentence sequence.
    a5={
        'B078':'Size, age, and speed join them, each with a direction of its own.',
        'B081':'Now the directions regroup. Wood and stone come from nature. Boats, houses, and bricks are things people make. Size, age, and speed are how we describe them.',
        'B082':"Patrol, sport, and transport gather too. They're things people do.",
        'B079':"Together, these directions make our concept space. And there's room for many more."}
    for k,expected in a5.items():
        joined=' '.join(v for n,v in spoken.items() if n==k or (k=='B081' and n.startswith('B081.')))
        assert joined.replace('’',"'")==expected,(k,joined)
    assert spoken['B078.1']=='Think of the water under a boat, or the glass in a window.'
    assert cue['beats'][-1]['start_sample']-old_cue['beats'][-1]['start_sample']==-288000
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
    assert d['axes'] == ['era', 'size', 'wood'] and len(d['rows']) == 12
    previous_spec = previous/'filmwork/unit7-build/spec'
    assert d['xy']==read(previous_spec/'homes.json')['xy']
    assert (rev/'entrance.json').read_bytes()==(previous_spec/'entrance.json').read_bytes()
    assert d['xy'][0]==d['xy'][2] and d['xyz'][0][2]!=d['xyz'][2][2]
    assert d['rows'][7]['wood']==9 and d['rows'][11]['wood']==1
    assert receipts['camera_hold_test_through_frame']>=950
    assert receipts['max_pre_tilt_screen_shift_px']<.15 and receipts['max_local_xy_error']<3e-6
    entrance = read(rev/'entrance.json')['next_entrance']['homes']
    for r,x,t in zip(entrance,d['xy'],d['rows'],strict=True):
        assert r['xy'] == x and r['word'] == t['word']
    assert all(bed[k]==old_bed[k] for k in ('source_sha256','source_first_sample','gain_db','fade_in','fade_out'))
    assert bed['used_last_sample_exclusive']-old_bed['used_last_sample_exclusive']==-288000
    prior = score(previous)
    current_bed = score(current)
    assert len(prior)==5440000*4 and len(current_bed)>=cue['samples_per_channel']*4
    common = min(len(prior),len(current_bed))
    assert current_bed[:common]==prior[:common]
    return dict(compared='R5 to R6',unchanged_readings=same,revised=[k for k in heads(new) if k not in same],
        prior_cues_folded_or_retired=retired,new_cue_ids=added,same_score_source=True,
        restored_A5=list(a5), spoken_words=len(lesson_text.split()),cue_count=len(new),
        identical_music_prefix_per_channel=common//4,removed_samples_per_channel=288000,
        unchanged_entrance=True,same_registered_exit=True,
        voice_and_timing_sha256=digest(current / 'audio-work/cues07.json'),
        homes_sha256=receipts['homes_sha256'])

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous',type=Path,help='Root folder of Unit 7 R5')
    parser.add_argument('--lesson',type=Path)
    parser.add_argument('--out',type=Path,default=root/'checks/revision.json')
    options = parser.parse_args()
    report = verify(options.previous.resolve(),root,options.lesson)
    options.out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['compared'],report['unchanged_readings'],len(report['revised']))
