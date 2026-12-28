"""Verify the private R6 and R7 roots against their edited voice, score and registered exit."""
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
    assert len(old)==len(new)==24
    assert old_cue['frames']==cue['frames']==3160
    assert old_cue['samples_per_channel']==cue['samples_per_channel']==5056000
    assert old_cue['fps']==cue['fps']==30 and old_cue['rate']==cue['rate']==48000
    for a,b in zip(old_cue['beats'],cue['beats'],strict=True):
        assert all(a[k]==b[k] for k in ('id','start_frame','start_sample')), (a['id'],b['id'])
    assert heads(old)==heads(new)==['B066','B066.1','B066.2','B067','B067.2','B067.1',
        'B068','B068.1','B068.2','B068.3','B070','B076','B071','B071.1',
        'B073','B074','B078','B078.1','B081','B081.1','B081.2','B081.3','B082','B079']
    revised=['B068.2','B068.3','B070','B076','B071','B071.1']
    same=[b['id'] for b in new if before[b['id']]['sha256']==b['sha256']]
    reads=[b['id'] for b in new if b['text']==before[b['id']]['text']]
    assert same==reads==[k for k in heads(new) if k not in revised],(same,reads)
    assert cue['sha256'] != old_cue['sha256']
    spoken={b['id']:b['text'] for b in new}
    # Keep production directions out of the opening. Compare the actual
    # words and their recorded performances as well as each cue ID.
    assert spoken['B066']=='Which words live in this neighborhood? Cabin. Cottage. Mansion.'
    lesson_text=" ".join(spoken.values()).lower()
    assert not any(k in lesson_text for k in ('defense','army','pull back','now go the other way','houseness'))
    for key,required in {
        'B068.2':['zero','ten','wood'], 'B068.3':['cabin','nine','high-rise','one'],
        'B070':['size','era','stone','brick'], 'B076':['cabin','hut','wood'],
        'B071':['center','wood'], 'B071.1':['stone','brick']}.items():
        assert all(token in spoken[key].lower().replace('‑','-') for token in required), (key,spoken[key])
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
    assert cue['beats'][-1]['end_sample_exclusive']==old_cue['beats'][-1]['end_sample_exclusive']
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
    assert receipts['camera_hold_test_through_frame']>=974
    trace=receipts['persistent']
    assert trace['word_count']==trace['head_count']==trace['shaft_count']==trace['return_curves']==12
    assert trace['stroke_count']==48 and trace['all_visible'][0]==1 and trace['all_visible'][1]>=1619
    assert trace['max_target_error']<3e-6 and trace['max_wood_drift']<3e-6
    assert trace['material_sha256']==digest(rev/'material-examples.json')
    assert receipts['max_pre_tilt_screen_shift_px']<.15 and receipts['max_local_xy_error']<3e-6
    entrance = read(rev/'entrance.json')['next_entrance']['homes']
    for r,x,t in zip(entrance,d['xy'],d['rows'],strict=True):
        assert r['xy'] == x and r['word'] == t['word']
    assert all(bed[k]==old_bed[k] for k in ('source_sha256','source_first_sample','gain_db','fade_in','fade_out'))
    assert bed['used_last_sample_exclusive']==old_bed['used_last_sample_exclusive']
    prior = score(previous)
    current_bed = score(current)
    assert len(current_bed)==len(prior)>=cue['samples_per_channel']*4
    common = min(len(prior),len(current_bed))
    assert current_bed[:common]==prior[:common]
    return dict(compared='R6 to R7',unchanged_readings=same,revised=[k for k in heads(new) if k not in same],
        prior_cues_folded_or_retired=[],new_cue_ids=[],same_score_source=True,
        restored_A5=list(a5), spoken_words=len(lesson_text.split()),cue_count=len(new),
        identical_music_prefix_per_channel=common//4,removed_samples_per_channel=0,
        all_twelve_continuous_through=trace['all_visible'][1],original_drawing_parts=trace['stroke_count'],
        unchanged_entrance=True,same_registered_exit=True,
        voice_and_timing_sha256=digest(current / 'audio-work/cues07.json'),
        homes_sha256=receipts['homes_sha256'])

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous',type=Path,help='Root folder of Unit 7 R6')
    parser.add_argument('--lesson',type=Path)
    parser.add_argument('--out',type=Path,default=root/'checks/revision.json')
    options = parser.parse_args()
    report = verify(options.previous.resolve(),root,options.lesson)
    options.out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['compared'],report['unchanged_readings'],len(report['revised']))
