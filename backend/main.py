from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from cube import SOLVED, MOVES, scramble, sequence, cubies, compact
app=FastAPI(title="KociembaLab")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173"],allow_methods=["*"],allow_headers=["*"])
class State(BaseModel):
    state: str
class Turns(State):
    moves: list[str]=Field(max_length=1000)
@app.get("/api/health")
def health(): return {"status":"ok","phase":1}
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
    try: return {"valid":True,"cubies":cubies(body.state),"compact":compact(body.state).hex()}
    except ValueError as e: return {"valid":False,"reason":str(e)}
@app.post("/api/turn")
def turn(body:Turns):
    try:
        cubies(body.state)
        state=sequence(body.state,body.moves)
        return {"state":state}
    except ValueError as e: raise HTTPException(422,str(e))
