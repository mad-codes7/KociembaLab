"""Sequential, reproducible benchmarks with per-solver process RSS measurement."""
import csv
import io
import multiprocessing as mp
import os
import sys
from queue import Empty
from time import perf_counter
from cube import scramble, cubies
from search import solve, Limits
from two_phase import solve_two_phase

ALGORITHMS=("bfs","iddfs","bidirectional","ida_star","kociemba")

def worker(state,algorithm,limits,q):
    try:
        import resource
        if algorithm=="kociemba":
            # Run native solver directly so its memory belongs to this worker.
            from cube import SOLVED, sequence
            import kociemba
            started=perf_counter()
            moves=[] if state==SOLVED else kociemba.solve(state,max_depth=limits.depth).split()
            verified=sequence(state,moves)==SOLVED
            if not verified: raise RuntimeError("Invalid native solution")
            result=dict(algorithm=algorithm,status="solved",moves=moves,verified=True,
                        optimal=False,solution_length=len(moves),
                        elapsed_ms=(perf_counter()-started)*1000,
                        nodes_expanded=None,nodes_generated=None)
        else:
            result=solve(state,algorithm,limits)
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        result["peak_rss_mb"]=rss/(1024**2 if sys.platform=="darwin" else 1024)
        result["memory_measurement"]="worker peak RSS, includes interpreter and tables"
        q.put(result)
    except Exception as exc:
        q.put(dict(algorithm=algorithm,status="solver_error",error=str(exc),verified=False))

def run_isolated(state,algorithm,limits):
    cubies(state)
    if algorithm not in ALGORITHMS: raise ValueError("Unknown algorithm")
    ctx=mp.get_context("spawn")
    q=ctx.Queue()
    p=ctx.Process(target=worker,args=(state,algorithm,limits,q))
    started=perf_counter()
    p.start()
    try:
        try:
            result=q.get(timeout=limits.seconds+2)
        except Empty:
            result=dict(algorithm=algorithm,status="worker_timeout",verified=False,
                        elapsed_ms=None,peak_rss_mb=None)
    finally:
        if p.is_alive(): p.terminate()
        p.join()
        q.close();q.join_thread()
    result["wall_ms"]=(perf_counter()-started)*1000
    return result

def compare(state,algorithms,limits):
    return [run_isolated(state,a,limits) for a in algorithms]

def stress(depths,count,seed,algorithms,limits):
    for depth in depths:
        for trial in range(count):
            case_seed=seed+depth*1000003+trial
            moves,state=scramble(depth,case_seed)
            for algorithm in algorithms:
                yield dict(run_isolated(state,algorithm,limits),depth=depth,trial=trial,
                           seed=case_seed,scramble=" ".join(moves),state=state)

def summarize(rows):
    groups={}
    for row in rows:
        key=(row.get("depth"),row["algorithm"])
        groups.setdefault(key,[]).append(row)
    output=[]
    for (depth,algorithm),items in groups.items():
        solved=[r for r in items if r.get("verified")]
        record=dict(depth=depth,algorithm=algorithm,trials=len(items),solved=len(solved),
                    success_rate=len(solved)/len(items))
        for metric in ("elapsed_ms","nodes_expanded","nodes_generated","peak_rss_mb","solution_length"):
            values=[r[metric] for r in solved if r.get(metric) is not None]
            record["avg_"+metric]=sum(values)/len(values) if values else None
            record["max_"+metric]=max(values) if values else None
        output.append(record)
    return output

CSV_FIELDS=("depth","trial","seed","scramble","state","algorithm","status","verified","optimal",
            "elapsed_ms","wall_ms","nodes_expanded","nodes_generated","solution_length","peak_rss_mb",
            "estimated_search_memory_mb","moves","error")
def export_csv(rows):
    stream=io.StringIO()
    writer=csv.DictWriter(stream,fieldnames=CSV_FIELDS,extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        row=dict(row)
        if isinstance(row.get("moves"),list): row["moves"]=" ".join(row["moves"])
        writer.writerow(row)
    return stream.getvalue()
