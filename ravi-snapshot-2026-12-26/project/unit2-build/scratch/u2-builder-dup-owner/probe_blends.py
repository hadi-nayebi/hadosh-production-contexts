"""Plain-Python probe: object names, collection membership, parents in .blend libraries.
Uses unit2-build/blendread.py SDNA reader; decompresses zstd to scratch first (shell)."""
import sys, os, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from blendread import Blend

def id_name(B, at):
    # ID embedded at offset 0 of Object/Collection; name field inside ID
    nf = B.field('ID', 'name')
    return B.cstr(at + nf['off'])[2:]  # strip 2-char ID type prefix (OB/GR/...)

def walk_list(B, at):
    # ListBase {first,last}
    p = B.ptr(at)
    seen = set()
    while p and p in B.byptr and p not in seen:
        seen.add(p)
        yield B.byptr[p]['data']
        p = B.ptr(B.byptr[p]['data'])  # next is first field
    # note: node structs may be in DATA blocks, byptr maps block ptr

def probe(path):
    B = Blend(path)
    print('==', path, 'blocks', len(B.blocks))
    objs = {}
    for at in B.of_struct('Object'):
        nm = id_name(B, at)
        objs.setdefault(nm, []).append(at)
    print('objects total', sum(len(v) for v in objs.values()), 'unique names', len(objs))
    dup = {k: len(v) for k, v in objs.items() if len(v) > 1}
    print('duplicate object names in file:', dup)
    # collections + membership
    colls = {}
    member_of = collections.defaultdict(list)
    children_of = collections.defaultdict(list)
    go = B.field('Collection', 'gobject')
    ch = B.field('Collection', 'children')
    co_ob = B.field('CollectionObject', 'ob')
    cc_col = B.field('CollectionChild', 'collection')
    for at in B.of_struct('Collection'):
        nm = id_name(B, at)
        colls[nm] = at
        for node in walk_list(B, at + go['off']):
            obp = B.ptr(node + co_ob['off'])
            if obp in B.byptr:
                member_of[id_name(B, B.byptr[obp]['data'])].append(nm)
        for node in walk_list(B, at + ch['off']):
            cp = B.ptr(node + cc_col['off'])
            if cp in B.byptr:
                children_of[nm].append(id_name(B, B.byptr[cp]['data']))
    print('collections:', sorted(colls))
    for nm, kids in sorted(children_of.items()):
        if kids: print('  children of', repr(nm), kids)
    multi = {k: v for k, v in member_of.items() if len(v) > 1}
    print('objects in >1 collection:', len(multi))
    for k, v in list(multi.items())[:20]:
        print('  ', repr(k), v)
    tgt = 'Assignment | canoe'
    print('target', repr(tgt), 'object blocks', len(objs.get(tgt, [])), 'collections', member_of.get(tgt))
    # parent of target
    pf = B.field('Object', 'parent')
    for at in objs.get(tgt, []):
        pp = B.ptr(at + pf['off'])
        print('  parent ptr', pp, id_name(B, B.byptr[pp]['data']) if pp in B.byptr else None)
    return B, objs, member_of, children_of

if __name__ == '__main__':
    for p in sys.argv[1:]:
        probe(p)
