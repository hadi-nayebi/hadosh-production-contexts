"""Read-only verification with Python 3.11. Run after unzip, before creating local edits."""
import argparse,hashlib,json,sys
from pathlib import Path
import edits,sound
root=Path(__file__).resolve().parent
def check(cond,why):
    if not cond:raise ValueError(why)
def verify(film=None):
    lock=edits.read('release.json')
    for line in (root/'SHA256SUMS').read_text().splitlines():
        h,k=line.split('  ',1)
        path=(root/k).resolve()
        check(path.is_relative_to(root.resolve()) and path.is_file(),k)
        check(edits.sha(path)==h,'Packet checksum error '+k)
    check(lock['scene']==edits.sha(root/'Chapter-2.blend'),'Scene version')
    check(lock['picture']==edits.picture_source(),'Source lock')
    check(lock['sound']==sound.wav_hash(root/'sound/Chapter2.wav'),'Mix version')
    from proof.verify_revision import inspect
    inspect()
    test=edits.read('proof/edits/tests.json')
    check((test['source'],test['scene'])==(lock['picture'],lock['scene']),'Edit proof')
    check(len(test['checks'])==8 and all(r['clean_matches_incremental'] and r['undo_matches_baseline'] and 'error' not in r for r in test['checks'].values()),'Edit results')
    runs=edits.read('proof/exposures.json')
    check([v[0] for v in runs['frames']]==list(range(1,11609)),'Frame continuity')
    for e in edits.read('proof/relocation.json')['rgb']:
        check(e['rgb']==runs['frames'][e['frame']-1][1],'Relocation picture mismatch')
    for key in ['stage','independent-stage','portable-stage']:
        d=edits.read('proof/'+key+'.json')
        check(d['seek_hash']==edits.read('proof/relocation.json')['stage_hash'],'Stage mismatch')
        check((d['scenes'],d['cameras'],d['picture_strips'],d['bad_drivers'],d['missing'])==(1,1,0,[],[]),'Resources')
    check(edits.read('proof/film.json')['frame_csv_sha256']==edits.sha(root/'proof/film.csv'),'Picture report')
    if film:
        check(edits.sha(film)==edits.read('proof/Direction-Chapter-02-Concept-Space-R2-proof.json')['sha256'],'Viewing version')
    print('Verified packet, scene, mix, raw frame ledger and recorded checks. See README for live Blender tests.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--view',type=Path)
    verify(p.parse_args().view)
