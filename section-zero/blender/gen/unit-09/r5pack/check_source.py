"""Offline side-by-side comparison. Run in a checkout at the release revision."""
import argparse
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def check(package):
    with (package/'source09.json').open() as f:
        record=json.load(f)
    checked=set()
    for key in ['files','supplement']:
        for rel,expected in record[key].items():
            if Path(rel).is_absolute() or '..' in Path(rel).parts:
                raise ValueError('Unsafe path in inventory')
            source=ROOT/rel
            if rel=='assemble_r4.py':
                source=ROOT/'r4tools'/rel
            elif (HERE/rel).is_file():
                source=HERE/rel
            dest=package/rel
            for path,root in [(source,ROOT),(dest,package)]:
                if path.resolve()!=path.absolute() or not path.is_relative_to(root) or digest(path)!=expected:
                    raise ValueError('Check source at '+str(path))
            checked.add(rel)
    require={'README.md','assemble_r5.py','verify.py','test_languages09.py','filmwork/kit/atlas09.py',
             'filmwork/kit/clock09.py','filmwork/unit9-build/spec/map.json','filmwork/audio/pickup09.py'}
    if not require<=checked:
        raise ValueError('Incomplete source list')
    print('Matched',len(checked),'production files against checkout. Run verify.py separately on media.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    check(parser.parse_args().package.resolve())
