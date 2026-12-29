"""Map dialogue, object and material names to their editable owners without Blender."""
from collections import defaultdict
from pathlib import Path
from timeline import load

def dialogue(p, query, unit=None):
    path=p.root/'inputs/spoken.json'
    if not path.exists():return []
    phrases=load(path)
    matches=[]
    for cue in p.cues:
        if unit is not None and cue['unit']!=unit:continue
        phrase=phrases.get(cue['cue'],'')
        if not phrase or query.casefold() not in phrase.casefold():continue
        ids=[k for k,v in p.rules.items() if v['unit']==cue['unit'] and v['cue']==cue['cue']]
        speech=p.offset[cue['unit']]+cue['local']
        matches.append({**cue,'phrase':phrase,'joined':speech,'speech_window':p.window(speech),
            'controls':ids,'edit_focus':{k:dict(joined_window=p.lookup(k)[0]['review'],
                command='python3 studio.py quick '+k) for k in ids}})
    return matches

def owners(p,query,unit=None):
    q=query.casefold().strip()
    results=[]
    for u,section in p.units.items():
        if unit is not None and u!=unit:continue
        base=Path(section['controls']).parent/'spec'
        index=defaultdict(lambda:defaultdict(list))
        for name in ('layout','layout-exact','anim','motion','vectors','pigment','labels','camera','optics'):
            src=base/(name+'.json')
            if not (p.root/src).exists():continue
            data=load(p.root/src)
            if not isinstance(data,dict):continue
            if name=='anim':
                for ch in data.get('channels',[]):
                    owner=ch.get('owner','')
                    if q in owner.casefold():index[owner][str(src)].append(ch['path'])
                continue
            records=data.get('objects',data)
            if not isinstance(records,dict):continue
            for owner,record in records.items():
                if q not in owner.casefold():continue
                if name.startswith('layout') and isinstance(record,dict):
                    index[owner][str(src)].append('placement')
                elif isinstance(record,list):
                    for ch in record:
                        if isinstance(ch,dict) and 'path' in ch:index[owner][str(src)].append(ch['path'])
        for owner,files in index.items():
            matches=[k for k,v in p.rules.items() if v['unit']==u and v['object']==owner]
            results.append(dict(unit=u,object=owner,scene=section['scene'],controls=matches,
                sources={k:sorted(set(v)) for k,v in files.items()},
                scope='control' if matches else 'Direct source edits rebuild the consuming unit. Check procedural hooks.'))
    return sorted(results,key=lambda x:(x['object'].casefold()!=q,x['object'],x['unit']))
