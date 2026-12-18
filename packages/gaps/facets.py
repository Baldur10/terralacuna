NEXT = dict(spatial='Map the missing footprint', temporal='Repeat in the same interval',
    resolution='Acquire comparable native evidence', observational='Collect an independent observation',
    semantic='Check the measurement definitions', provenance='Recover the source record',
    representational='Ask whose knowledge is missing', institutional='Review consent and access',
    relational='Document the missing link', contradictory='Resolve the competing observations')

def gap(edge,facet,time):
    return dict(id='gap.'+edge['id'],version='1.0.0',revision='1',type='Gap',
        subjectRef=edge['id'],facet=facet,reason=edge['reason'],time=time,where=edge['anchor'],
        status='review' if facet in ('representational','institutional') else 'detected',
        evidence=edge['evidence'],next=NEXT[facet],supported='Input records and their reported coverage',
        prohibited=edge['limits'],impact='Comparison is incomplete for this anchor')
