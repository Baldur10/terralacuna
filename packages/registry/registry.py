from packages.contracts.contracts import check

class Registry:
    def __init__(self):
        self.modules={}
        self.history=[]

    def install(self,record,handler,needs=()):
        if check([record]) or record['id'] in self.modules:
            raise ValueError('invalid_or_duplicate')
        if any(k not in self.modules for k in needs):
            raise ValueError('missing_dependency')
        if record['type']=='Layer' and record['sensitivity']!='public':
            raise ValueError('restricted')
        self.modules[record['id']]=(record,handler,tuple(needs))

    def remove(self,key):
        if any(key in deps for _,_,deps in self.modules.values()):
            raise ValueError('in_use')
        del self.modules[key]
