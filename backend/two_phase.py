"""Native two-phase solver. Internal node counts are not exposed by its API."""
import multiprocessing as mp
from time import perf_counter
from cube import SOLVED, cubies, sequence

def worker(state,depth,queue):
    try:
        import kociemba
        queue.put(("solved",kociemba.solve(state,max_depth=depth).split()))
    except Exception as exc:
        queue.put(("solver_error",str(exc)))

def solve_two_phase(state,limits):
    cubies(state)
    start=perf_counter()
    status="solved";moves=[];error=None
    if state!=SOLVED:
        if limits.depth==0:
            status="depth_limit";moves=None
        else:
            ctx=mp.get_context("spawn")
            q=ctx.Queue()
            p=ctx.Process(target=worker,args=(state,limits.depth,q))
            p.start()
            try:
                from queue import Empty
                try: status,value=q.get(timeout=limits.seconds)
                except Empty: status,value="time_limit",None
                moves=value if status=="solved" else None
                if status=="solver_error": error=value
            finally:
                if p.is_alive(): p.terminate()
                p.join()
                q.close();q.join_thread()
    if status=="solved" and sequence(state,moves)!=SOLVED:
        raise RuntimeError("Invalid two-phase solution")
    return {"algorithm":"kociemba","status":status,"moves":moves,
            "solution_length":len(moves) if moves is not None else None,
            "verified":status=="solved","optimal":False,
            "elapsed_ms":(perf_counter()-start)*1000,
            "nodes_expanded":None,"nodes_generated":None,
            "peak_search_states":None,"estimated_search_memory_mb":None,
            "error":error,"limitations":"Native API does not expose node counts, memory limits or phase events."}
