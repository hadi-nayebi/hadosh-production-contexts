"""Read the frozen input structure and check this revision's derived receipts."""
from pathlib import Path
import json,hashlib,sys
root=Path(__file__).resolve().parents[1]
def get(f):return json.loads((root/f).read_text())
def inspect():
    release=get('release.json')
    a=get('proof/stage.json')
    assert release['scene']==a['exit']['scene_sha256']
    assert (a['scenes'],a['cameras'],a['picture_strips'],a['missing'],a['bad_drivers'])==(1,1,0,[],[])
    assert a['seek_count']>=89 and a['exit']['next_program_frame']==21759
    delta=get('proof/change-report.json')
    assert not delta['unpredicted'] and delta['new']['Chapter-2.blend']==release['scene']
    assert delta['all_frames']==11608 and delta['changed']+delta['exact_matches']==11608
    assert [v['expected']for v in delta['ranges']]==[[1711,1899],[6334,6485],[6783,6958],[9379,9519],[9814,10272],[10326,10557]]
    for group in delta['ranges']:
        assert group['expected'][0]<=group['first']<=group['last']<=group['expected'][1]
    maps=get('proof/maps.json')
    assert len(maps['comparisons'])==5 and len(maps['interior'])==2
    for f in maps['comparisons']:
        assert f['spokes']==13 and len(f['named'])==5 and all(70<=angle<=110 for angle in f['bend_degrees'])
    for f in maps['interior']:
        assert f['count']==13 and len(f['labeled'])==3 and f['max_gap']<.000003
    sweep=get('proof/labels.json')
    assert sweep['heads']==91 and sweep['labels']==31 and not sweep['contacts']
    assert not get('proof/depth.json')['plane_contacts']
    assert 'checks 11728 9' in (root/'proof/camera.txt').read_text()
    music=get('sound/continuity.json')
    assert music['source'][1]-music['source'][0]==music['sample_frames']==18572800
    assert music['stem_sum_exact'] and music['master']==release['sound']!=get('proof/records/clock.json')['reference_pcm_s16le_sha256']
    assert music['dialogue_cues']==95 and len(music['inspected_200ms_sides'])==15
    assert music['quarter_second_windows']>=1500 and music['worst']['coherence']>.998
    assert music['max_adjacent_gain_change_db']<1 and music['quietest_50ms_dbfs']>-65
    full=get('proof/Direction-Chapter-02-Lossless-Audio-R2-proof.json')
    film=get('proof/Direction-Chapter-02-Concept-Space-R2-proof.json')
    assert full['mix']['changed_stereo_samples']==0 and film['mix']['snr_db']>40
    for v in [full,film]:assert v['evaluations']==11608 and v['mix']['samples_per_channel']==18572800
    assert get('proof/film.json')['reference_hashes_verified']==11618
    assert get('proof/edits/export.json')['raw_changed']==list(range(4182,4197))
    assert get('proof/edits/undo.json')['sha256']==film['sha256']
    warm=get('proof/edits/warm.json')
    assert warm['sha256']==get('proof/edits/export.json')['sha256'] and warm['windows'][0][2:4]==[0,240]
    assert get('proof/phone.json')['pictures']==11608 and get('proof/phone.json')['size']==[480,270]
    assert get('proof/joins.json')['compact_scene_pcm']=='SHA256='+music['master']
    stream=dict(row.split('=',1)for row in (root/'proof/playback.txt').read_text().splitlines() if '='in row)
    assert stream['progress']=='end' and int(stream['frame'])==11608
    assert int(stream['dup_frames'])==0 and int(stream['drop_frames'])==0
    print('Revision 2 pictures, maps, continuity, mix and undo verified')
if __name__=='__main__':inspect()
