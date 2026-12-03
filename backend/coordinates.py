from cube import MOVES, SOLVED, apply, cubies, CORNERS, EDGES, CC, EC
TRANSITIONS={m:cubies(apply(SOLVED,m)) for m in MOVES}

def compact_turn(state,move):
    if len(state)!=40 or move not in TRANSITIONS:
        raise ValueError("Invalid compact state or move")
    t=TRANSITIONS[move]
    return bytes([state[j] for j in t["cp"]]+
                 [(state[8+j]+o)%3 for j,o in zip(t["cp"],t["co"])]+
                 [state[16+j] for j in t["ep"]]+
                 [(state[28+j]+o)%2 for j,o in zip(t["ep"],t["eo"])])

def from_compact(state):
    if len(state)!=40: raise ValueError("Invalid compact length")
    cp,co,ep,eo=state[:8],state[8:16],state[16:28],state[28:]
    if sorted(cp)!=list(range(8)) or sorted(ep)!=list(range(12)) or any(x>2 for x in co) or any(x>1 for x in eo):
        raise ValueError("Invalid compact cubies")
    out=list(SOLVED)
    for group,j,o in zip(CORNERS,cp,co):
        for k,i in enumerate(group): out[i]=CC[j][(k-o)%3]
    for group,j,o in zip(EDGES,ep,eo):
        for k,i in enumerate(group): out[i]=EC[j][(k-o)%2]
    result="".join(out)
    cubies(result)
    return result

def permutation_rank(p):
    rank=0
    for i,a in enumerate(p):
        rank=rank*(len(p)-i)+sum(b<a for b in p[i+1:])
    return rank

def orientation_rank(p,base):
    rank=0
    for v in p[:-1]: rank=rank*base+v
    return rank

def coordinates(state):
    c=cubies(state)
    return {"corner_permutation":permutation_rank(c["cp"]),
            "edge_permutation":permutation_rank(c["ep"]),
            "corner_twist":orientation_rank(c["co"],3),
            "edge_flip":orientation_rank(c["eo"],2)}
