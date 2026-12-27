"""Verify a localized Unit 7 revision using two checked sets of native frames.

python revision07.py /path/to/previous-author-package
The incoming and outgoing scene states and unchanged RGB renders must match.
The short audio rewrite is checked independently by audio-work/check07.py.
"""
from pathlib import Path
import hashlib, json, sys

def read(p):
    return json.loads(p.read_text())

def span(nums):
    rows=[]
    for i in nums:
        if not rows or rows[-1][1]!=i-1:rows.append([i,i])
        else:rows[-1][1]=i
    return rows

def verify(old,new):
    name='filmwork/unit7-build/continuity.json'
    a=(old/name).read_bytes()
    assert a==(new/name).read_bytes(),'Changed B079 entrance'
    timeline=read(new/'checks/visible-state.json')
    changes={}
    for category,path,key in [('scene','visible-state.json','evaluated'),('picture','rendered-poses.json','rgb24_sha256')]:
        before,after=[read(p/'checks'/path)[key] for p in (old,new)]
        assert list(before)==list(after)==[str(i)for i in range(1,2561)]
        changed=[int(i)for i in before if before[i]!=after[i]]
        assert changed, 'No change in '+category
        assert min(changed)>=241 and max(changed)<=1095,(category,changed[0],changed[-1])
        assert all(timeline['rendered'][0]<=i<=timeline['rendered'][1] for i in changed)
        changes[category]=dict(changed=len(changed),unchanged=2560-len(changed),ranges=span(changed))
    assert changes['scene']['ranges']==[[241,1095]]
    b=read(new/'checks/balance.json')
    assert all(b['checks'].values()) and not read(new/'checks/labels.json')['hits']
    text=lambda p:(p/'audio-work/Unit-07.txt').read_text().strip().split('\n\n')
    voice_a,voice_b=text(old),text(new)
    assert len(voice_a)==len(voice_b)==13
    assert [i for i,(x,y)in enumerate(zip(voice_a,voice_b)) if x!=y]==[1,2]
    assert 'Speed helped us tell boats apart.' in voice_b[1]
    assert all(w in voice_b[2] for w in ('material','third number','price','durability'))
    changes['B079_identical_sha256']=hashlib.sha256(a).hexdigest()
    changes['audio_changes']=['B067','B068']
    changes['first_frame']=1
    changes['last_frame']=2560
    return changes

if __name__=='__main__':
    here=Path(__file__).resolve().parents[1]
    report=verify(Path(sys.argv[1]),here)
    (here/'checks/revision.json').write_text(json.dumps(report,indent=1)+'\n')
    print('Revision protected before frame 241 and after 1095',report['picture']['changed'])
