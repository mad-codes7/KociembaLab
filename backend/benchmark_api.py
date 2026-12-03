import asyncio
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from uuid import uuid4
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import Literal
from cube import cubies
from search import Limits
from benchmarks import stress, compare, summarize, export_csv, run_isolated

router=APIRouter(prefix="/api")
Algorithm=Literal["bfs","iddfs","bidirectional","ida_star","kociemba"]
class Config(BaseModel):
    algorithms: list[Algorithm]=Field(default_factory=lambda:["bfs","iddfs","bidirectional","ida_star","kociemba"],min_length=1,max_length=5)
    seconds: float=Field(default=2,gt=0,le=30)
    nodes: int=Field(default=100000,gt=0,le=1000000)
    max_depth: int=Field(default=24,ge=1,le=40)
    memory_mb: float=Field(default=128,gt=0,le=512)
    heuristic: Literal["pattern","misplaced"]="pattern"
    pruning: bool=True
    def limits(self):
        return Limits(seconds=self.seconds,nodes=self.nodes,depth=self.max_depth,memory_mb=self.memory_mb,heuristic=self.heuristic,pruning=self.pruning)
class Comparison(Config):
    state: str
class Stress(Config):
    depths: list[int]=Field(default_factory=lambda:[1,2,3],min_length=1,max_length=20)
    count: int=Field(default=50,ge=1,le=100)
    seed: int=42

jobs={}
lock=Lock()
pool=ThreadPoolExecutor(max_workers=1)

def get_job(job_id):
    with lock:
        if job_id not in jobs: raise HTTPException(404,"Unknown benchmark job")
        j=jobs[job_id]
        return {**j,"rows":list(j["rows"])}

def execute(job_id,request,mode):
    with lock: jobs[job_id]["status"]="running"
    try:
        if mode=="compare":
            rows=(run_isolated(request.state,a,request.limits()) for a in request.algorithms)
        else:
            rows=stress(request.depths,request.count,request.seed,request.algorithms,request.limits())
        for row in rows:
            with lock:
                j=jobs[job_id]
                if j["cancel_requested"]: break
                j["rows"].append(row)
        with lock:
            j=jobs[job_id]
            j["summary"]=summarize(j["rows"])
            j["status"]="cancelled" if j["cancel_requested"] else "completed"
    except Exception as exc:
        with lock:
            jobs[job_id]["status"]="failed"
            jobs[job_id]["error"]=str(exc)

def submit(request,mode,total):
    if len(set(request.algorithms))!=len(request.algorithms):
        raise HTTPException(422,"Duplicate algorithms")
    with lock:
        if sum(j["status"] in ("queued","running") for j in jobs.values())>=4:
            raise HTTPException(429,"Benchmark queue full")
        while len(jobs)>=20:
            finished=next((k for k,v in jobs.items() if v["status"] not in ("queued","running")),None)
            if finished is None: raise HTTPException(429,"Benchmark storage full")
            del jobs[finished]
        job_id=uuid4().hex
        jobs[job_id]=dict(id=job_id,status="queued",mode=mode,total=total,rows=[],summary=[],cancel_requested=False)
    pool.submit(execute,job_id,request,mode)
    return {"id":job_id,"status":"queued","total":total}

@router.post("/benchmarks/compare",status_code=202)
def comparison(request:Comparison):
    try: cubies(request.state)
    except ValueError as e: raise HTTPException(422,str(e))
    return submit(request,"compare",len(request.algorithms))

@router.post("/benchmarks/stress",status_code=202)
def stress_job(request:Stress):
    if any(not 0<=d<=40 for d in request.depths) or len(set(request.depths))!=len(request.depths):
        raise HTTPException(422,"Depths must be unique and between 0 and 40")
    total=len(request.depths)*request.count*len(request.algorithms)
    if total>5000: raise HTTPException(422,"Maximum 5000 solver trials per job")
    return submit(request,"stress",total)

@router.get("/benchmarks/{job_id}")
def status(job_id:str):
    return get_job(job_id)

@router.post("/benchmarks/{job_id}/cancel")
def cancel(job_id:str):
    with lock:
        if job_id not in jobs: raise HTTPException(404,"Unknown benchmark job")
        jobs[job_id]["cancel_requested"]=True
    return {"cancel_requested":True}

@router.get("/benchmarks/{job_id}/csv")
def download(job_id:str):
    return Response(export_csv(get_job(job_id)["rows"]),media_type="text/csv",
                    headers={"Content-Disposition":f'attachment; filename="benchmark-{job_id}.csv"'})

@router.websocket("/benchmarks/{job_id}/stream")
async def stream(ws:WebSocket,job_id:str):
    await ws.accept()
    sent=0
    try:
        while True:
            try: j=get_job(job_id)
            except HTTPException:
                await ws.send_json({"status":"not_found"});return
            await ws.send_json({"id":job_id,"status":j["status"],"completed":len(j["rows"]),
                                "total":j["total"],"new_rows":j["rows"][sent:],"summary":j["summary"]})
            sent=len(j["rows"])
            if j["status"] in ("completed","failed","cancelled"): return
            await asyncio.sleep(0.3)
    except WebSocketDisconnect: pass
    finally:
        try: await ws.close()
        except RuntimeError: pass
