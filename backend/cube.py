"""URFDLB facelets, integer geometry and precomputed turn permutations."""
import random

FACES = "URFDLB"
SOLVED = "".join(f*9 for f in FACES)
NORMALS = [(0,1,0),(1,0,0),(0,0,1),(0,-1,0),(-1,0,0),(0,0,-1)]
RIGHT = [(1,0,0),(0,0,-1),(1,0,0),(1,0,0),(0,0,1),(-1,0,0)]
DOWN = [(0,0,1),(0,-1,0),(0,-1,0),(0,0,-1),(0,-1,0),(0,-1,0)]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def rotate(v,n):
    c=cross(n,v)
    return tuple(dot(v,n)*n[i]-c[i] for i in range(3))
GEOMETRY=[]
for n,r,d in zip(NORMALS,RIGHT,DOWN):
    for row in range(3):
        for col in range(3):
            GEOMETRY.append((tuple(n[i]+(col-1)*r[i]+(row-1)*d[i] for i in range(3)),n))
INDEX={g:i for i,g in enumerate(GEOMETRY)}
MOVES={}
for f,n in zip(FACES,NORMALS):
    p=tuple(INDEX[(rotate(v,n),rotate(s,n))] if dot(v,n)==1 else i for i,(v,s) in enumerate(GEOMETRY))
    MOVES[f]=p
    MOVES[f+"2"]=tuple(p[p[i]] for i in range(54))
    MOVES[f+"'"]=tuple(p[p[p[i]]] for i in range(54))
def apply(state,move):
    if len(state)!=54 or move not in MOVES: raise ValueError("Invalid state length or move")
    out=list(state)
    for i,j in enumerate(MOVES[move]): out[j]=state[i]
    return "".join(out)
def sequence(state,moves):
    for move in moves: state=apply(state,move)
    return state
def allowed(previous,move):
    if not previous: return True
    a,b=previous[0],move[0]
    return a!=b and not ((a,b) in {("D","U"),("L","R"),("B","F")})
def scramble(depth,seed=None):
    if not 0<=depth<=100: raise ValueError("Depth must be 0–100")
    rng=random.Random(seed); moves=[]
    for _ in range(depth):
        moves.append(rng.choice([m for m in MOVES if allowed(moves[-1] if moves else None,m)]))
    return moves,sequence(SOLVED,moves)
# Standard ordered cubie facelets, zero-indexed.
CORNERS=[(8,9,20),(6,18,38),(0,36,47),(2,45,11),(29,26,15),(27,44,24),(33,53,42),(35,17,51)]
EDGES=[(5,10),(7,19),(3,37),(1,46),(32,16),(28,25),(30,43),(34,52),(23,12),(21,41),(50,39),(48,14)]
CC=[tuple(SOLVED[i] for i in group) for group in CORNERS]
EC=[tuple(SOLVED[i] for i in group) for group in EDGES]
def parity(p): return sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2
def cubies(state):
    if len(state)!=54 or any(state.count(f)!=9 for f in FACES) or any(state[i*9+4]!=f for i,f in enumerate(FACES)):
        raise ValueError("Invalid color counts or centers")
    cp=[];co=[];ep=[];eo=[]
    for group in CORNERS:
        colors=tuple(state[i] for i in group)
        matches=[(j,k) for j,c in enumerate(CC) for k in range(3) if colors[k:]+colors[:k]==c]
        if len(matches)!=1: raise ValueError("Invalid corner")
        j,k=matches[0];cp.append(j);co.append(k)
    for group in EDGES:
        colors=tuple(state[i] for i in group)
        matches=[(j,k) for j,c in enumerate(EC) for k in range(2) if colors==c[::1 if k==0 else -1]]
        if len(matches)!=1: raise ValueError("Invalid edge")
        j,k=matches[0];ep.append(j);eo.append(k)
    if len(set(cp))!=8 or len(set(ep))!=12: raise ValueError("Duplicate cubie")
    if sum(co)%3 or sum(eo)%2 or parity(cp)!=parity(ep): raise ValueError("Unsolvable orientation or parity")
    return dict(cp=cp,co=co,ep=ep,eo=eo)
def compact(state):
    c=cubies(state)
    return bytes(c["cp"]+c["co"]+c["ep"]+c["eo"])
