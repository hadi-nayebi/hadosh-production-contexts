"""Calibrate future waits against comparable completed work on this host."""
import json, statistics
from collections import defaultdict

def group(e):
    stage=e['stage']
    if stage in ('render-plan','pictures','linked-master','scene-restore','mux','plan'):return
    if stage=='scene':return (stage,e['unit'],e['base'],e['exposure'])
    if stage=='render':return (stage,e['unit'],e['layer'],e.get('threads'),e['count'])
    if stage in ('preview','build'):
        # A cache hit for every pose can still cost a full movie encode.
        work=(','.join(e['media_work']) or 'reuse') if 'media_work' in e else 'unclassified'
        return (stage,e.get('window'),e['renders'],work,str(e.get('threads')),
                ','.join(e.get('layers',[])),','.join(e.get('exposures',[])))
    if stage=='encode':return (stage,e['unit'],e['frames'])
    if stage=='verify':return (stage,e.get('reference'))
    if stage=='quick':return (stage,e['mode'],e['control'],e['renders'],e.get('threads'))
    if stage=='joined-review':return (stage,e['mode'],e['renders'])
    if stage in ('master','check','verify_master','composite'):return (stage,e.get('unit'))

def compare(events):
    """Last 5 runs of the *same* trial. Never add nested wall intervals."""
    data=defaultdict(list)
    for item in events:
        if item.get('status',0) or 'seconds' not in item:continue
        label=group(item)
        if label is not None:data[label].append(float(item['seconds']))
    result=[]
    for label,series in data.items():
        expected=statistics.median(series[-6:-1]) if len(series)>1 else None
        actual=series[-1]
        result.append(dict(group=list(label),observations=len(series),previous_estimate_s=expected,
             measured_s=actual,error_percent=round(100*(actual/expected-1),1) if expected else None,
             next_estimate_s=round(statistics.median(series[-5:]),3)))
    return result

def report(p):
    path=p.out/'times.jsonl'
    events=[json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
    return {'basis':'Wall seconds per comparable trial. Positive error means slower. Nested stages overlap.',
            'groups':compare(events),'recent':events[-10:]}
