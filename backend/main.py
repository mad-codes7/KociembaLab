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
def health(): return {"status":"ok","phase":2}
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

@app.get("/api/algorithms")
def algorithms():
    return {"algorithms":[{"id":a,"optimal":a!="kociemba"} for a in ("bfs","iddfs","bidirectional","ida_star","kociemba")]}

@app.post("/api/solve")
def solve_request(body:SolveRequest):
    try:
        limits=Limits(seconds=body.seconds,nodes=body.nodes,depth=body.depth,memory_mb=body.memory_mb,heuristic=body.heuristic,pruning=body.pruning)
        if body.algorithm=="kociemba":
            return solve_two_phase(body.state,limits)
        return solve(body.state,body.algorithm,limits)
    except ValueError as e: raise HTTPException(422,str(e))

from benchmark_api import router as benchmark_router
app.include_router(benchmark_router)
