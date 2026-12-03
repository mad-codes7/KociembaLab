from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from cube import SOLVED, MOVES, scramble, sequence, cubies, compact
from coordinates import coordinates
from search import solve, Limits
from two_phase import solve_two_phase
app=FastAPI(title="KociembaLab")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173"],allow_methods=["*"],allow_headers=["*"])
class State(BaseModel):
    state: str
class Turns(State):
    moves: list[str]=Field(max_length=1000)
@app.get("/api/health")
def health(): return {"status":"ok","phase":4}
@app.get("/api/cube")
def cube(): return {"state":SOLVED,"moves":list(MOVES)}
@app.get("/api/scramble")
def random_cube(depth:int=20,seed:int|None=None):
    try:
        moves,state=scramble(depth,seed)
        return {"moves":moves,"state":state}
    except ValueError as e: raise HTTPException(422,str(e))
@app.post("/api/validate")
def validate(body:State):
    try: return {"valid":True,"cubies":cubies(body.state),"compact":compact(body.state).hex(),"coordinates":coordinates(body.state)}
    except ValueError as e: return {"valid":False,"reason":str(e)}
@app.post("/api/turn")
def turn(body:Turns):
    try:
        cubies(body.state)
        state=sequence(body.state,body.moves)
        return {"state":state}
    except ValueError as e: raise HTTPException(422,str(e))

from typing import Literal
class SolveRequest(State):
    algorithm: Literal["bfs","iddfs","bidirectional","ida_star","kociemba"]="kociemba"
    seconds: float=Field(default=5,gt=0,le=120)
    nodes: int=Field(default=100000,gt=0,le=10000000)
    depth: int=Field(default=24,ge=0,le=40)
    memory_mb: float=Field(default=128,gt=0,le=1024)
    heuristic: Literal["pattern","misplaced"]="pattern"
    pruning: bool=True
    trace: bool=False

@app.get("/api/algorithms")
def algorithms():
    return {"algorithms":[{"id":a,"optimal":a!="kociemba"} for a in ("bfs","iddfs","bidirectional","ida_star","kociemba")]}

@app.post("/api/solve")
def solve_request(body:SolveRequest):
    try:
        limits=Limits(seconds=body.seconds,nodes=body.nodes,depth=body.depth,memory_mb=body.memory_mb,heuristic=body.heuristic,pruning=body.pruning,trace=body.trace)
        if body.algorithm=="kociemba":
            return solve_two_phase(body.state,limits)
        return solve(body.state,body.algorithm,limits)
    except ValueError as e: raise HTTPException(422,str(e))

from benchmark_api import router as benchmark_router
app.include_router(benchmark_router)

@app.post("/api/analyze")
def analyze(body:State):
    from heuristics import heuristic, warm_patterns
    try:
        c=cubies(body.state)
        h=heuristic(compact(body.state))
        return {"coordinates":coordinates(body.state),"cubies":c,"compact":compact(body.state).hex(),
                "pattern_lower_bound":h,"misplaced_lower_bound":heuristic(compact(body.state),"misplaced"),
                "pattern_sizes":warm_patterns(),
                "recommended":"bidirectional" if h<=3 else "ida_star" if h<=5 else "kociemba",
                "recommendation_basis":"Heuristic lower bound only; not an exact distance or runtime prediction"}
    except ValueError as e: raise HTTPException(422,str(e))

@app.post("/api/phase-replay")
def phase_replay(body:Turns):
    try:
        state=body.state
        cubies(state)
        frames=[]
        for i in range(len(body.moves)+1):
            if i: state=sequence(state,[body.moves[i-1]])
            c=cubies(state)
            oriented_corners=sum(x==0 for x in c["co"])
            oriented_edges=sum(x==0 for x in c["eo"])
            slice_edges=sum(x>=8 for x in c["ep"][8:])
            frames.append(dict(step=i,state=state,oriented_corners=oriented_corners,
                oriented_edges=oriented_edges,slice_edges=slice_edges,
                subgroup=oriented_corners==8 and oriented_edges==12 and slice_edges==4))
        restricted={"U","U'","U2","D","D'","D2","R2","L2","F2","B2"}
        boundary=next((f["step"] for f in frames if f["subgroup"] and all(m in restricted for m in body.moves[f["step"]:])),None)
        return {"frames":frames,"observed_boundary":boundary,"verified":state==SOLVED,
                "note":"Reconstructed from returned moves; not native internal phase events."}
    except ValueError as e: raise HTTPException(422,str(e))

# Register static assets after API routes; hash navigation does not need SPA rewrites.
import os
from pathlib import Path
from fastapi.staticfiles import StaticFiles
web_dir=Path(os.environ.get("KOCIEMBA_WEB_DIR","web"))
if web_dir.is_dir():
    app.mount("/",StaticFiles(directory=web_dir,html=True),name="frontend")
