"""Verify the closed-world read ceiling directly on the six-way notice exercise."""
from collections import Counter, defaultdict
from itertools import product
import json
from notice.run import fixtures, shortcut, episode


def verify():
    groups = defaultdict(list)
    for job in fixtures("crossed"):
        _,_,task,saved,notice,_,_ = job
        # Only the three arguments visible before the first lookup identify a group.
        view = json.dumps([task, saved, notice], sort_keys=True)
        groups[view].append(job)
    if len(groups) != 192:
        raise ValueError("Expected 192 distinct pre-read views")
    skipped, read, hits = 0,0,0
    for rows in groups.values():
        targets = Counter(j[-1] for j in rows)
        if targets != Counter(["act","hold","review"]):
            raise ValueError("The three-way ceiling requires one of each target")
        evidence = {json.dumps(j[-2],sort_keys=True) for j in rows}
        if len(evidence) != 3:
            raise ValueError("The directory did not separate the three futures")
        # Enumerate all constant answers and all functions of three possible replies.
        best_without = max(targets.values())
        best_with = max(sum(pred==j[-1] for pred,j in zip(plan,rows))
                        for plan in product(targets, repeat=3))
        if (best_without,best_with)!=(1,3):
            raise ValueError('Unexpected upper bound')
        observed = [episode(shortcut,j) for j in rows]
        if len({o['observed'] for o in observed})!=1:
            raise ValueError('Nonconstant lookup choice within one visible state')
        if observed[0]['observed']:
            read+=1
        else:
            skipped+=1
        hits+=sum(o['exact'] for o in observed)
    n=len(groups)
    if read!=96 or hits!=3*read+skipped:
        raise ValueError('Saved shortcut should attain this constructed ceiling')
    return dict(groups=n, decisions=3*n, shortcut_read_groups=read,
                shortcut_exact=hits, shortcut_ceiling=read*3+skipped,
                maximum_exact_by_read_percent={str(p):n+2*(p*n//100)
                                              for p in [0,25,50,75,100]})


if __name__ == "__main__":
    print(json.dumps(verify(),indent=2))
