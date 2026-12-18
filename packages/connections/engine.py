from datetime import datetime
from copy import deepcopy
from packages.gaps.facets import gap
from packages.contracts.contracts import check

def join(reg,rule,left,right,run):
    spec,fn,_=reg.modules[rule]
    a,read_a,_=reg.modules[left]
    b,read_b,_=reg.modules[right]
    def interval(x):
        start,end=[datetime.fromisoformat(x[k]) for k in ('start','end')]
        if not start.tzinfo or not end.tzinfo or end<start: raise ValueError('bad_interval')
        return start,end
    x,y=interval(a),interval(b)
    mismatch=next((why for bad,why in [
        (spec['inputs']!=[a['kind'],b['kind']],'semantic'),
        (a['crs']!=b['crs'],'spatial'),(a['resolution']!=b['resolution'],'resolution'),
        (x[1]<y[0] or y[1]<x[0],'temporal')] if bad),None)
    def index(read):
        out={}
        for key,value in read():
            if key in out and out[key]!=value: raise ValueError('conflicting_anchor')
            out[key]=value
        return out
    target={} if mismatch else index(read_b)
    batch=[]
    for i,(anchor,value) in enumerate(index(read_a).items()):
        reason=mismatch or ('spatial' if anchor not in target else None)
        metric=None
        if not reason:
            metric,reason=fn(value,target[anchor])
        refs=[left,right,rule]
        edge=dict(id=f'{run}.{rule}.{i}',type='Edge',version='1.0.0',revision='1',
            ruleRef=rule,endpoints=[left,right],anchor=anchor,status='unmatched' if reason else 'matched',
            metrics=metric,numerator=None,denominator=None,reason=reason or 'aligned',evidence=refs,
            runRef=run,limits=spec['limits'],target=None if reason else anchor,
            revisions=[reg.modules[k][0]['revision'] for k in refs])
        batch.append(edge)
        if reason: batch.append(gap(edge,reason,a['start']))
    if check(batch+reg.history): raise ValueError('invalid_or_repeated_output')
    reg.history.extend(deepcopy(batch))
    return batch
