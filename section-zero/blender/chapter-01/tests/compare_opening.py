"""Independent R5 compositor audit. Reference-only. Never populates production caches.

Pass the extracted Direction-01-04-R5 directory. Tests actual encoding, not generation.
"""
from pathlib import Path
import argparse, sys, json, tempfile, time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import Production, digest
import media

def main(root):
    base=root/'audio-work/Opening-R3.mp4'
    target=root/'audio-work/Opening-picture.mp4'
    if digest(base)!='ac8314477466f575afe737139f28b81f0b912b9948be8bca28251f3777f08ea0' or digest(target)!='6249acffca28676146dcecf9e402e4ecb482b58f81ac42fbc0bac1ad7406e80f':
        raise ValueError('Unexpected historical opening')
    class Comparator(Production):
        def pose(self,i,c,layer,f):
            assert i==2 and layer=='strip'
            return (root/'filmwork/strip5'/f'b{f:05d}.png').resolve(strict=True)
    p=Comparator()
    t=time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp); first=d/'first.mp4'; second=d/'second.mp4'; edited=d/'edited.mp4'
        paths=[first,second]
        for i,path in enumerate(paths,1):
            media.ff('-threads','1','-ss',str(p.offset[i]/p.fps),'-i',base,'-map','0:v:0',
                     '-frames:v',p.units[i]['frames'],'-an','-c:v','copy',*media.MUX,path)
        media.composite(p,2,p.layers(2,p.controls(2))['strip'],second,1,2748,d,edited)
        movie=d/'checked.mp4'
        media.merge(p,[first,edited],[1356,2748],movie)
        a=media.vcl(target);b=media.vcl(movie)
        diff=[k for k,(x,y) in enumerate(zip(a,b,strict=True),1) if x!=y]
        print(json.dumps(dict(stage='independent opening compositor replay',seconds=round(time.monotonic()-t,3),
              pictures=len(b),different_packets=len(diff),first_difference=diff[:1],reference=digest(target),actual=digest(movie)),indent=2))
        assert not diff and len(b)==4104
if __name__=='__main__':
    if not __debug__:sys.exit('Assertions required')
    par=argparse.ArgumentParser();par.add_argument('archive',type=Path)
    main(par.parse_args().archive.resolve())
