"""E09 event schedules. Random draws first, followed only by count-preserving swaps."""
import random
from collections import Counter


def draw(items,per_step,seed,forbidden=None):
    rng = random.Random(seed)
    n = len(items)
    assert n>=per_step+2 and len({q["id"] for q in items})==n
    indices = []
    while len(indices)<120*per_step:
        indices.extend(rng.sample(range(n),n))
    batches = [indices[i:i+per_step] for i in range(0,120*per_step,per_step)]
    before = Counter(indices[:120*per_step])
    banned = forbidden if forbidden is not None else [set() for _ in batches]
    # No replacement after the draw. Only swap placements between steps.
    def fits(step,pos,value):
        row = batches[step]
        return items[value]["id"] not in banned[step] and value not in row[:pos]+row[pos+1:]
    for step,row in enumerate(batches):
        for pos,i in enumerate(row):
            if fits(step,pos,i):
                continue
            candidates = [(u,k) for u,other in enumerate(batches) if u!=step for k,j in enumerate(other)
                          if fits(step,pos,j) and fits(u,k,i)]
            assert candidates
            u,k = rng.choice(candidates)
            row[pos],batches[u][k] = batches[u][k],i
    assert all(len(set(b))==per_step and not {items[i]["id"] for i in b}&banned[t] for t,b in enumerate(batches))
    assert Counter(sum(batches,[]))==before
    counts = [before[i] for i in range(n)]
    assert max(counts)-min(counts)<=1
    return batches


def mix_indices(sets,seed):
    core = draw(sets["core"],6,seed)
    blocked = [{sets["core"][i]["id"] for i in b} for b in core]
    result = {}
    for arm in ("M","K"):
        side = draw(sets[arm],2,seed+10000,blocked)
        selected = sorted(set(sum(side,[])))
        indices = {k:len(sets["core"])+j for j,k in enumerate(selected)}
        batches = [b+[indices[k] for k in s] for b,s in zip(core,side,strict=True)]
        result[arm] = (selected,batches)
    return result
