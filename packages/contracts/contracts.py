import json, re
from pathlib import Path
from jsonschema import Draft7Validator

FIELDS = {
'Case':'title area selection context passes layers rules view limitations rights owner',
'Source':'publisher url retrievedAt validity licence notice checksum access contact productVersion',
'Layer':'sourceRef description kind phenomenon extent crs start end resolution units method nodata quality provenance licence sensitivity operations',
'Observation':'layerRef featureRef time geometryRef raw unit value flags reason uncertainty lineage access tag',
'Coverage':'targetRef scope method opportunity numerator denominator exclusions reason',
'Rule':'inputs constraints assumptions method output limits failures provenance',
'Edge':'ruleRef endpoints anchor status metrics numerator denominator reason evidence runRef limits',
'Gap':'subjectRef facet status reason evidence next time where supported prohibited impact',
'Contribution':'targetRef tag text alias consent attribution precision rights visibility review',
'Review':'contributionRef role decision reason rationale appeal time supersedes',
'Run':'code environment inputsHash parameters rules outputHash warnings time'}
TAGS = ['Data','Interpretation','Situated knowledge','Speculation']
LISTS = 'passes layers rules operations flags lineage exclusions inputs failures endpoints evidence warnings'.split()
def prop(key):
    if key=='tag': return {'enum':TAGS}
    if key in LISTS:
        return {'type':'array','items':{'type':'string','minLength':1},
                'minItems':0 if key in ('warnings','flags','exclusions') else 1}
    if key in ('raw','value','opportunity','metrics'):
        return {'type':['number','null','string','object','array','boolean']}
    if key in ('numerator','denominator','resolution'):
        return {'type':['number','null'],'minimum':0}
    if key=='id': return {'type':'string','pattern':'^[a-z][a-z0-9._-]*$'}
    if key=='version': return {'type':'string','pattern':r'^1\.[0-9]+\.[0-9]+$'}
    return {'type':'string','minLength':1}

def build():
    choices=[]
    for kind, fields in FIELDS.items():
        props={k:prop(k) for k in ('id revision version '+fields).split()}
        props['type']={'const':kind}
        choices.append(dict(type='object',required=list(props),properties=props))
    return {'$schema':'http://json-schema.org/draft-07/schema#','oneOf':choices}

SCHEMA = build()
validator = Draft7Validator(SCHEMA)

def check(records):
    seen=set()
    for i,r in enumerate(records):
        try:
            json.dumps(r,allow_nan=False)
            if not validator.is_valid(r) or r['id'] in seen: raise ValueError()
            seen.add(r['id'])
        except (ValueError,TypeError):
            return dict(code='invalid_record',index=i)
    return None

if __name__=='__main__':
    root=Path(__file__).parent
    (root/'v1.json').write_text(json.dumps(SCHEMA,sort_keys=True)+'\n')
    cases=[]
    for kind,s in zip(FIELDS,SCHEMA['oneOf']):
        r={k: (['sample'] if k in LISTS else 1 if k in ['numerator','denominator','resolution'] else 'sample')
           for k in s['required']}
        r.update(type=kind,id=kind.lower(),version='1.0.0',revision='1')
        if 'tag' in r: r['tag']='Data'
        cases.extend([[r],[dict(r,version='2.0.0')],[dict(r,extra=True)],[r,r],
                      [{k:v for k,v in r.items() if k!=s['required'][-2]}]])
    (root/'vectors.json').write_text(json.dumps(cases)+'\n')
