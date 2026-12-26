"""Canonical ordered scene inventory for the renderer, timeline and delivery tests."""
from pathlib import Path
import json
import re

BASE = Path(__file__).resolve().parent

def require(test, message):
    if not test:
        raise ValueError(message)

def relative(name):
    path = Path(name)
    require(name and not path.is_absolute() and '..' not in path.parts and
            path.as_posix() == name and '\\' not in name, f'Invalid project path {name}')
    return name

def validate(spec):
    require(spec['fps'] == 30 and spec['sample_rate'] == 48000, 'Use 30 fps and 48 kHz stereo')
    units = spec['units']
    require(units and re.fullmatch(r'[0-9]{2,}',spec['cut']), 'Missing units or invalid cut')
    for key in ('film_sha256','pcm_sha256'):
        require(re.fullmatch('[a-f0-9]{64}',spec[key]), 'Invalid digest ' + key)
    for i,u in enumerate(units,1):
        require(u['number'] == i, f'Missing or misordered unit at {i}')
        require(all(type(u[k]) is int and u[k]>0 for k in ('frames','cues')), f'Bad clock on unit {i}')
        require(relative(u['scene']).endswith('.blend') and u['title'] and u['owner_title']
                and re.fullmatch('[A-Za-z0-9_-]+', u['stem']), f'Invalid scene for unit {i}')
        require(u['renderer'] in ('workshop','tabletop','export','native'), f'Unknown renderer for unit {i}')
        if u['renderer']=='native':
            require(u['script']=='', 'Native mode uses the scene camera')
        else:
            require(relative(u['script']).endswith('.py'), f'Missing render script for unit {i}')
        if u['renderer']=='tabletop':
            require(u['tabletop'] in (2,3,4), 'Unknown original tabletop backdrop')
    for k in ('scene','stem'):
        require(len(set(u[k] for u in units))==len(units), 'Duplicate '+k)
    total = sum(u['frames'] for u in units)
    cues = sum(u['cues'] for u in units)
    require(len(spec['mix'])==len(set(spec['mix']))==len(spec['mix_frames']) and
            all(relative(f).endswith('.flac') for f in spec['mix']) and
            all(type(n) is int and n>0 for n in spec['mix_frames']) and sum(spec['mix_frames'])==total,
            'Mix segments must span the full picture exactly')
    cut = spec['cut']
    require(spec['timeline']==f'Direction-Cut-{cut}.blend' and
            spec['movie']==f'Direction-Units-01-{len(units):02}-Cut-{cut}.mp4',
            'Wrong master or cut number')
    return dict(spec, frames=total, cues=cues)

def load(path=BASE/'production.json'):
    return validate(json.loads(Path(path).read_text(encoding='utf-8')))

def spans(spec):
    first=1
    for u in spec['units']:
        yield u,first,first+u['frames']-1
        first+=u['frames']

def check_rows(spec, rows, private=False):
    require(len(rows)==spec['cues'] and len(set(r['Marker'] for r in rows))==len(rows),
            'Missing or duplicate cue')
    index=0
    for u,first,last in spans(spec):
        cursor=first
        path='Scenes/'+u['stem']+'.blend' if private else u['scene']
        for row in rows[index:index+u['cues']]:
            end=int(row['Master last'])
            require(int(row['Unit'])==u['number'] and row['Picture']==path and
                    row['Marker']==f"{u['number']:02}  {row['Cue']}" and
                    int(row['Master first'])==cursor and cursor<=end<=last and
                    int(row['Local first'])==cursor-first+1 and int(row['Local last'])==end-first+1,
                    'Bad cue or scene at '+row['Marker'])
            cursor=end+1
        require(cursor==last+1, f'Missing frames in {path}')
        index+=u['cues']
