"""Exact distances on projected cubie spaces; max preserves admissibility."""
from collections import deque
from functools import lru_cache
from cube import MOVES, allowed
from coordinates import TRANSITIONS

def project(state, pieces, corners):
    perm=state[:8] if corners else state[16:28]
    ori=state[8:16] if corners else state[28:40]
    return tuple((perm.index(p),ori[perm.index(p)]) for p in pieces)

@lru_cache(maxsize=4)
def pattern_database(pieces, corners):
    base=3 if corners else 2
    pk,ok=("cp","co") if corners else ("ep","eo")
    transitions=[]
    for move in MOVES:
        t=TRANSITIONS[move]
        dest=[t[pk].index(i) for i in range(len(t[pk]))]
        transitions.append((dest,t[ok]))
    goal=tuple((p,0) for p in pieces)
    distances={goal:0}
    q=deque([goal])
    while q:
        s=q.popleft()
        for dest,orientation in transitions:
            n=tuple((dest[p],(o+orientation[dest[p]])%base) for p,o in s)
            if n not in distances:
                distances[n]=distances[s]+1
                q.append(n)
    return distances

PATTERNS=(((0,1,2),True),((4,5,6),True),((0,1,2),False),((8,9,10),False))

def misplaced(state):
    cp,co,ep,eo=state[:8],state[8:16],state[16:28],state[28:]
    c=sum(p!=i or o!=0 for i,(p,o) in enumerate(zip(cp,co)))
    e=sum(p!=i or o!=0 for i,(p,o) in enumerate(zip(ep,eo)))
    return max((c+3)//4,(e+3)//4)

def heuristic(state,kind="pattern"):
    if kind=="misplaced": return misplaced(state)
    if kind!="pattern": raise ValueError("Unknown heuristic")
    return max(misplaced(state),*(pattern_database(p,c)[project(state,p,c)] for p,c in PATTERNS))

def warm_patterns():
    return [len(pattern_database(p,c)) for p,c in PATTERNS]

def ida_star(start,meter,turn,goal):
    path=[]
    ancestors={start}
    bound=heuristic(start,meter.limits.heuristic)
    def visit(state,g,threshold,prev):
        meter.check(len(path)+len(ancestors))
        f=g+heuristic(state,meter.limits.heuristic)
        if f>threshold: return f
        if state==goal: return list(path)
        meter.expanded+=1
        next_bound=float("inf")
        for move in MOVES:
            if meter.limits.pruning and not allowed(prev,move): continue
            meter.generate(len(path)+len(ancestors))
            nxt=turn(state,move)
            if nxt in ancestors: continue
            meter.edge(state,nxt,move)
            ancestors.add(nxt);path.append(move)
            result=visit(nxt,g+1,threshold,move)
            path.pop();ancestors.remove(nxt)
            if isinstance(result,list): return result
            next_bound=min(next_bound,result)
        return next_bound
    while bound<=meter.limits.depth:
        result=visit(start,0,bound,None)
        if isinstance(result,list): return result
        bound=result
    return None
