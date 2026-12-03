import asyncio
import json
import os
import sqlite3
from pathlib import Path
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

DB=Path(os.environ.get("KOCIEMBA_BENCHMARK_DB","benchmark-history.sqlite3"))
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    return sqlite3.connect(DB)
def restore():
    with connect() as db:
        db.execute("CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, data TEXT NOT NULL)")
        rows=db.execute("SELECT id,data FROM jobs ORDER BY rowid").fetchall()
        result={}
        for key,value in rows:
            j=json.loads(value)
            if j["status"] in ("queued","running"):
                j["status"]="failed";j["error"]="Server restarted"
                db.execute("UPDATE jobs SET data=? WHERE id=?",(json.dumps(j),key))
            result[key]=j
        return result
def persist(j):
    with connect() as db:
        db.execute("INSERT INTO jobs VALUES (?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data",(j["id"],json.dumps(j)))
jobs=restore()
lock=Lock()
pool=ThreadPoolExecutor(max_workers=1)

def get_job(job_id):
    with lock:
        if job_id not in jobs: raise HTTPException(404,"Unknown benchmark job")
        j=jobs[job_id]
        return {**j,"rows":list(j["rows"])}

def execute(job_id,request,mode):
    with lock:
        jobs[job_id]["status"]="running"
        persist(jobs[job_id])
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
                persist(j)
        with lock:
            j=jobs[job_id]
            j["summary"]=summarize(j["rows"])
            j["status"]="cancelled" if j["cancel_requested"] else "completed"
            persist(j)
    except Exception as exc:
        with lock:
            jobs[job_id]["status"]="failed"
            jobs[job_id]["error"]=str(exc)
            persist(jobs[job_id])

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
            with connect() as db: db.execute("DELETE FROM jobs WHERE id=?",(finished,))
        job_id=uuid4().hex
        jobs[job_id]=dict(id=job_id,status="queued",mode=mode,total=total,rows=[],summary=[],cancel_requested=False)
        persist(jobs[job_id])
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

@router.get("/benchmarks")
def history():
    with lock:
        return [{k:v for k,v in j.items() if k!="rows"} | {"completed":len(j["rows"])} for j in reversed(list(jobs.values()))]

@router.get("/benchmarks/{job_id}")
def status(job_id:str):
    return get_job(job_id)

@router.post("/benchmarks/{job_id}/cancel")
def cancel(job_id:str):
    with lock:
        if job_id not in jobs: raise HTTPException(404,"Unknown benchmark job")
        jobs[job_id]["cancel_requested"]=True
        persist(jobs[job_id])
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
