"""Optimal HTM baseline solvers. All returned paths are independently verified."""
from collections import deque
from dataclasses import dataclass, asdict
from time import perf_counter
from cube import MOVES, SOLVED, compact, allowed
from coordinates import compact_turn
from heuristics import ida_star, warm_patterns

GOAL=compact(SOLVED)
def inverse(m):
    return m if m.endswith("2") else m[0] if m.endswith("'") else m+"'"

@dataclass
class Limits:
    seconds: float=5.0
    nodes: int=100000
    depth: int=20
    memory_mb: float=128.0
    heuristic: str='pattern'
    pruning: bool=True
    trace: bool=False

class SearchLimit(Exception): pass

class Meter:
    def __init__(self,limits):
        self.limits=limits
        self.start=perf_counter()
        self.expanded=0
        self.generated=0
        self.peak_states=0
        self.trace=[]
        self.samples=[]
    def edge(self,parent,child,move,side='start'):
        if self.limits.trace and len(self.trace)<240:
            self.trace.append(dict(parent=parent.hex(),child=child.hex(),move=move,side=side))
    def check(self,states=0):
        self.peak_states=max(self.peak_states,states)
        if perf_counter()-self.start>=self.limits.seconds: raise SearchLimit("time_limit")
        if self.generated>=self.limits.nodes: raise SearchLimit("node_limit")
        # Conservative estimated search-storage guard, not measured process memory.
        if states*512>self.limits.memory_mb*1024*1024: raise SearchLimit("estimated_memory_limit")
    def generate(self,states=0):
        self.check(states)
        self.generated+=1
        if self.limits.trace and len(self.samples)<200 and (self.generated==1 or self.generated%max(100,self.limits.nodes//200)==0):
            self.samples.append(dict(generated=self.generated,expanded=self.expanded,elapsed_ms=(perf_counter()-self.start)*1000))

def path_to(parents,state):
    out=[]
    while parents[state] is not None:
        state,m=parents[state]
        out.append(m)
    return out[::-1]

def bfs(start,meter):
    parents={start:None}
    q=deque([(start,0)])
    while q:
        meter.check(len(parents)+len(q))
        state,d=q.popleft()
        if state==GOAL: return path_to(parents,state)
        if d>=meter.limits.depth: continue
        meter.expanded+=1
        for m in MOVES:
            meter.generate(len(parents)+len(q))
            nxt=compact_turn(state,m)
            if nxt not in parents:
                meter.edge(state,nxt,m)
                parents[nxt]=(state,m)
                q.append((nxt,d+1))
                meter.check(len(parents)+len(q))
    return None

def iddfs(start,meter):
    path=[]
    ancestors={start}
    def dfs(state,left,prev):
        meter.check(len(ancestors)+len(path))
        if state==GOAL: return list(path)
        if not left: return None
        meter.expanded+=1
        for m in MOVES:
            if meter.limits.pruning and not allowed(prev,m): continue
            meter.generate(len(ancestors)+len(path))
            nxt=compact_turn(state,m)
            if nxt in ancestors: continue
            meter.edge(state,nxt,m)
            ancestors.add(nxt);path.append(m)
            result=dfs(nxt,left-1,m)
            path.pop();ancestors.remove(nxt)
            if result is not None: return result
        return None
    for depth in range(meter.limits.depth+1):
        result=dfs(start,depth,None)
        if result is not None: return result
    return None

def bidirectional(start,meter):
    if start==GOAL: return []
    a,b={start:None},{GOAL:None}
    fa,fb=[start],[GOAL]
    da=db=0
    while fa and fb and da+db<meter.limits.depth:
        forward=len(fa)<=len(fb)
        own,other,front=(a,b,fa) if forward else (b,a,fb)
        nxt_front=[]
        # Expand a complete breadth-first layer; choose shortest meeting path.
        best=None
        for state in front:
            meter.check(len(a)+len(b)+len(fa)+len(fb)+len(nxt_front))
            meter.expanded+=1
            for m in MOVES:
                meter.generate(len(a)+len(b)+len(fa)+len(fb)+len(nxt_front))
                nxt=compact_turn(state,m)
                if nxt in own: continue
                meter.edge(state,nxt,m,'start' if forward else 'goal')
                own[nxt]=(state,m);nxt_front.append(nxt)
                if nxt in other:
                    candidate=path_to(a,nxt)+[inverse(v) for v in reversed(path_to(b,nxt))]
                    if best is None or len(candidate)<len(best): best=candidate
        if best is not None: return best
        if forward: fa=nxt_front;da+=1
        else: fb=nxt_front;db+=1
    return None

def ida(start,meter):
    return ida_star(start,meter,compact_turn,GOAL)

ALGORITHMS={"bfs":bfs,"iddfs":iddfs,"bidirectional":bidirectional,"ida_star":ida}

def solve(state,algorithm,limits=None):
    start=compact(state)
    limits=limits or Limits()
    if algorithm not in ALGORITHMS: raise ValueError("Unknown algorithm")
    if not 0<limits.seconds<=120 or not 0<limits.nodes<=10000000 or not 0<=limits.depth<=40 or not 0<limits.memory_mb<=1024:
        raise ValueError("Invalid search limits")
    if limits.heuristic not in ('pattern','misplaced'): raise ValueError('Unknown heuristic')
    if algorithm=='ida_star' and limits.heuristic=='pattern': warm_patterns()
    meter=Meter(limits)
    result=None
    status="depth_limit"
    try:
        result=ALGORITHMS[algorithm](start,meter)
        if result is not None:
            check=start
            for m in result: check=compact_turn(check,m)
            if check!=GOAL: raise RuntimeError("Invalid solver output")
            status="solved"
    except SearchLimit as exc: status=str(exc)
    return {"algorithm":algorithm,"status":status,"moves":result,
            "solution_length":len(result) if result is not None else None,
            "verified":status=="solved","optimal":status=="solved",
            "elapsed_ms":(perf_counter()-meter.start)*1000,
            "nodes_expanded":meter.expanded,"nodes_generated":meter.generated,
            "peak_search_states":meter.peak_states,
            "estimated_search_memory_mb":meter.peak_states*512/1024**2,
            "limits":asdict(limits),"trace":meter.trace,"samples":meter.samples}
