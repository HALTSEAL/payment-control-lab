"""Rebuild the self-contained, offline research demonstration from scored callbacks."""
from pathlib import Path
import sys
import json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
from notice.run import fixtures, episode, shortcut, refresh

def read(name):
    return json.loads((root/name).read_text(encoding="utf-8"))

def build():
    records={}
    for job in fixtures('crossed'):
        cid,state,task,saved,alert,current,expected=job
        checks=[episode(rule,job) for rule in (shortcut,refresh)]
        records.setdefault(cid,{})[state+str(int(alert))]=dict(
            owner=current['owner'] if current else None, expected=expected,
            policies=[dict(event=r['events'][0],reads=len(r['read_results']),
                           supported=r['supported']) for r in checks])
    rows=[]
    for line in (root/'refresh/observations.jsonl').read_text().splitlines():
        row=json.loads(line)
        rows.append(dict(id=row['id'],task_id=row['task_id'],history=row['history'],
                         initial_record=row['initial_record'],snapshot_bytes=row['snapshot_bytes'],
                         snapshot_sha256=row['snapshot_sha256'],trials=records[row['id']]))
    assert len(rows)==96 and all(len(x['trials'])==6 for x in rows)
    archive=dict(tasks=read('data/source.json'),obs=rows,
                 stats=read('notice/results.json')['suites'])
    page=(root/'tools/page.tpl').read_text(encoding="utf-8")
    data=json.dumps(archive,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    return page.replace('@@DATA@@',data).replace('@@LICENSE@@',(root/'LICENSE').read_text().strip())

if __name__=='__main__':
    (root/'index.html').write_text(build(),encoding='utf-8')
