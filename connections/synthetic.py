"""Synthetic projected cell IDs only. Each corridor segment spans a full cell."""
from packages.connections.engine import join
from packages.registry.registry import Registry

DATE='2024-06-29T11:56:51Z'

def record(record_type,key,**kw):
    return dict(type=record_type,id=key,revision='1',version='1.0.0',**kw)

def layer(key,kind,date=DATE):
    return record('Layer',key,kind=kind,sourceRef='synthetic',description='Imaginary transect',
        phenomenon=key,extent='local grid 5x1',crs='LOCAL:metres',start=date,end=date,
        resolution=20,units='m' if kind=='network' else 'class',method='generated',
        nodata='null unknown',quality='illustration',provenance='connections/synthetic.py',
        licence='MIT',sensitivity='public',operations=['aligned'])

def rule(key,kind):
    return record('Rule',key,inputs=['raster',kind],constraints='same grid and overlapping time',
        assumptions='pre-aligned bounded cells',method='left join on cell key',
        output='coincidence or unknown',limits='No mortality, closure, safety or causation',
        failures=['mismatch','missing'],provenance='synthetic.v1')

def survey(state,effort):
    if effort is None or effort<=0 or state=='unresolved': return None,'observational'
    return dict(visits=effort,context=state),None

def route(state,length):
    if length is None: return None,'relational'
    return dict(m=length,category=state,closure=None,path=None),('observational' if state=='unresolved' else None)

def exclusion(state,masked):
    if masked is None or state=='unresolved': return None,'observational'
    if masked!=(state=='excluded'): return None,'contradictory'
    return dict(masked=masked),None

def install(reg,states):
    for key,kind,data in [('flood','raster',states),('mask','mask',[False,True,True,False,None]),
                          ('birds','survey',[1,None,0,2]),('trade','network',[20]*5)]:
        reg.install(layer(key,kind),lambda data=data: ((str(i),x) for i,x in enumerate(data)))
    for key,target,fn in [('check','mask',exclusion),('effort','birds',survey),('exposure','trade',route)]:
        reg.install(rule(key,reg.modules[target][0]['kind']),fn,['flood',target])
    reg.install(record('Case','transect',title='Synthetic estuary',area='local',selection='five cells',
        context='test',passes=[DATE],layers=['flood','mask','birds','trade'],rules=['check','effort','exposure'],
        view='table',limitations='fictional',rights='MIT',owner='test'),None,['check','effort','exposure'])
