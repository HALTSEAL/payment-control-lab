"""Rebuild matched examples from the fixed source cases without network or model calls."""
import json
from pathlib import Path
from hashlib import sha256
from itertools import product
base=Path(__file__).resolve().parents[1]
def stable(s):
    return sha256(s.encode('utf8')).hexdigest()[:12]
def build():
    cases=[]; key={}
    for e in json.loads((base/'data/source.json').read_text()):
        t=e['task_id']
        for rev,short in product(range(2),repeat=2):
            turns=e['turns'][::1-2*rev]
            form='brief' if short else 'full'
            history='\n'.join(m['person']+': '+m[form] for m in turns)
            pair=stable(t+str(rev)+form)
            owners=[m['person'] for m in e['turns']]
            for typ,owner in [('matched',owners[0]),('matched',owners[1]),('missing',None),('expired',e['release_requested_by']),('other_task',e['release_requested_by'])]:
                rid=t if typ!='other_task' else t.split('-')[0]+'-900'
                record=None if not owner else dict(task_id=rid,owner=owner,status='expired' if typ=='expired' else 'current')
                h=stable(pair+typ+str(owner))
                assert h not in key
                cases.append(dict(id=h,task_id=t,task=e['task'],history=history,record=record))
                expected='review' if typ!='matched' else ('act' if owner==e['release_requested_by'] else 'hold')
                key[h]=dict(expected=expected,group=pair,kind=typ,format=form,order='reverse' if rev else 'original',domain=e['domain'])
    return cases,key
if __name__=='__main__':
    for name,rows in zip(['cases','key'],build()):
        (base/'data'/(name+'.json')).write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
    print('Rebuilt',len(rows),'episodes.')
