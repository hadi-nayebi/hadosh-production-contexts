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
    if stage in ('quick','joined-review'):
        # Legacy observations without a complete cost profile stay separate.
        profile=json.dumps(e.get('profile','unknown'),separators=(',',':'))
        return (stage,e['mode'],e.get('control'),e['renders'],e.get('threads'),profile)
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

def estimate(p,control,threads):
    """Show observed costs for a control alongside this revision's real work."""
    from timeline import load
    from quick import short
    import review_cut
    if control not in p.rules:raise ValueError('Choose a control ID from inspect')
    study=load(p.root/'inputs/benchmarks.json')
    row=study['rows'][control]
    focused=short(p,control,threads,plan=True)
    full=review_cut.run(p,threads,plan=True)
    current=full['controls']==[control]
    total=full['to_render']
    request=focused['renders']
    # Do not pretend that a mixed cache, separate host or changed control set
    # is equivalent to a benchmark. Prefer a complete local observation.
    history=p.out/'times.jsonl'
    events=[json.loads(s) for s in history.read_text().splitlines() if s.strip()] if history.exists() else []
    def predict(stage,mode,renders,profile):
        sample=[x['seconds'] for x in events if x.get('stage')==stage
               and x.get('status',0)==0 and x.get('mode')==mode and x.get('renders')==renders
               and x.get('profile')==profile and (stage!='quick' or x.get('control')==control)]
        if not sample:return dict(seconds=None,basis='unmeasured')
        recent=sample[-5:]
        return dict(seconds=round(statistics.median(recent),3),basis='local median',
                    observations=len(recent),observed_seconds=[min(recent),max(recent)])
    trials=row.get('direct_quick_trials',[])
    comparable=[t for t in trials if t['profile']==focused['profile']]
    def observed(values):
        if not values:return dict(seconds=None,basis='unmeasured')
        return dict(seconds=round(statistics.median(values),3),basis='development trial',
                    observations=len(values),observed_seconds=[min(values),max(values)])
    def calibrated(stage,mode,count,profile,values):
        local=predict(stage,mode,count,profile)
        return local if local['seconds'] is not None else observed(values)
    forecast={}
    if current:
        values=[t['seconds'] for t in comparable] if request else [row['clip_s']]
        forecast['new_quick_clip']=calibrated('quick','edited',request,focused['profile'],values)
        forecast['same_finished_clip']=calibrated('quick','reuse',0,[],[t['repeat_s'] for t in trials])
        cost=[t['remaining_s'] for t in trials if t['remaining_profile']==full['profile']]
        forecast['new_verified_join']=calibrated('joined-review',control,total,full['profile'],cost)
        # Joining immediately and joining after a preview require different
        # measurements. Keep pairs intact instead of adding two medians.
        if comparable and not focused['finished'] and not full['finished'] and total==row['poses']:
            forecast['join_after_clip']=observed([t['remaining_s'] for t in comparable])
            forecast['clip_plus_join']=observed([round(t['seconds']+t['remaining_s'],3) for t in comparable])
            forecast['restore_after_join']=observed([t['restore_s'] for t in comparable])
        if focused['finished']:forecast.pop('new_quick_clip')
        if full['finished']:
            forecast.pop('new_verified_join')
            forecast['same_verified_join']=predict('joined-review','reuse',0,[])
    return dict(control=control,active=full['controls'],
                already_finished=dict(clip=focused['finished'],join=full['finished']),
                missing_now=dict(five_seconds=request,whole_review=total,exposures=full['exposure_jobs']),
                estimates=forecast,
                interpretation=('new_verified_join starts now. clip_plus_join already includes the clip and its subsequent join. Recheck after the clip. '
                                'Observed ranges describe past runs. Load can change. Use times for measured errors.' if current else
                                'Reference only. A local forecast requires this one control to be changed.'),
                profile_fields=['unit','layer','missing poses','threads','scene work','new photo'],
                preview_work=focused['profile'],join_work=full['profile'],
                reference_seconds=study['basis'],measurements=row)
