"""Inspect the illustrative many-axis tree underlying the 3D camera study.
One orthogonal coordinate per actual edge. This is constructed geometry.
Its dot products describe shared ancestry only, never a model prediction.
"""
import json, math, hashlib, sys
from pathlib import Path
import word_sphere as ws

def sparse(graph):
    axes=sorted(set(graph['nodes'])-{'origin'})
    rows={}
    for word in graph['index']:
        path=ws.physical_route(graph,word)
        row={}
        for u,v in zip(path,path[1:]):
            a,b=(math.dist(graph['nodes'][k]['xyz'],(0,0,0)) for k in (u,v))
            assert b>a
            row[v]=math.sqrt((b-a)/graph['radius'])
        assert abs(inner(row,row)-1.)<1.e-10
        rows[word]=row
    return {'basis':axes,'vectors':rows,
            'meaning':'Illustrative path coordinates. The overlap equals the fraction of radius shared.',
            'reference':graph['geometry_sha256']}

def inner(u,v):
    return math.fsum(value*v.get(key,0.) for key,value in u.items())

def select(graph, ids):
    """The order of input words and repeated occurrences are never discarded."""
    return dict(occurrences=[{'word':w,'route':ws.physical_route(graph,w)} for w in ids],
                illuminated_edges=ws.physical_union(graph,ids))

def verify(g,words,table):
    assert set(g['index'])=={x['word'].casefold() for x in words['words']}
    assert len(table['basis'])==647 and len(table['vectors'])==500
    assert len(set(table['basis']))==len(table['basis'])
    rows=table['vectors']
    assert len(set(k for r in rows.values() for k in r))==len(table['basis'])
    # Cross-check dot products for every unordered pair against actual shared path.
    paths={w:ws.physical_route(g,w) for w in rows}
    comparisons=0
    for i,u in enumerate(rows):
        for v in list(rows)[i+1:]:
            junction='origin'
            for k,j in zip(paths[u],paths[v]):
                if k!=j:break
                junction=k
            target=math.dist(g['nodes'][junction]['xyz'],(0,0,0))/g['radius']
            assert abs(inner(rows[u],rows[v])-target)<1.e-10
            comparisons+=1
    assert comparisons==124750
    examples=[dict(cue=item['cue'],**select(g,item['ids'])) for item in words['examples']]
    assert all([t['word'] for t in ex['occurrences']]==raw['ids'] for raw,ex in zip(words['examples'],examples))
    overlaps={w:round(inner(rows[w],rows['boat']),6) for w in ('house','idea','invention','canoe','kayak','useful','boat')}
    assert overlaps['canoe']>overlaps['house']>overlaps['idea']>overlaps['useful']
    return dict(pair_count=comparisons,feature_count=len(table['basis']),boat_overlap=overlaps,
                phrases=len(examples),occurrences=sum(len(e['occurrences']) for e in examples))
if __name__=='__main__':
    d=Path(__file__).resolve().parent.parent/'unit10-build/spec'
    words=json.loads((d/'words.json').read_text())
    g=json.loads((d/'sphere.json').read_text())
    assert ws.solve(words,g['radius'])==g
    feature_table=sparse(g)
    report=verify(g,words,feature_table)
    print(json.dumps(report,indent=2))
    if '--write' in sys.argv:
        (d/'coordinates.json').write_text(json.dumps(feature_table,indent=1,ensure_ascii=False)+'\n')
        (d.parents[2]/'checks/coordinates.json').write_text(json.dumps(report,indent=1)+'\n')
    else:assert feature_table==json.loads((d/'coordinates.json').read_text())
