import secrets
from dataclasses import dataclass
import kl_native as native
SOLVED="".join(f*9 for f in "URFDLB")
MOVES=[f+s for f in "URFDLB" for s in ("","2","'")]
cubies=native.cubies
compact=native.compact
coordinates=native.coordinates
sequence=native.sequence
def scramble(depth,seed=None):
    return native.scramble(depth,(secrets.randbits(64) if seed is None else seed%(2**64)))
@dataclass
class Limits:
    seconds:float=5
    nodes:int=100000
    depth:int=24
    memory_mb:float=128
    heuristic:str="pattern"
    pruning:bool=True
    trace:bool=False
def solve(state,algorithm,limits):
    return native.solve(state,algorithm,limits.seconds,limits.nodes,limits.depth,limits.memory_mb,limits.pruning,limits.heuristic=="pattern",limits.trace)
