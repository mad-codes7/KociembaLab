from fastapi.testclient import TestClient
from main import app
from cube import SOLVED, sequence
from search import solve, Limits
from coordinates import compact_turn
def test_trace():
    state=sequence(SOLVED,["R","U"])
    for algorithm in ("bfs","iddfs","bidirectional","ida_star"):
        r=solve(state,algorithm,Limits(trace=True,depth=3,seconds=10))
        assert r["verified"] and 0<len(r["trace"])<=240
        for e in r["trace"]:
            assert compact_turn(bytes.fromhex(e["parent"]),e["move"]).hex()==e["child"]
def test_analysis_replay():
    with TestClient(app) as c:
        state=sequence(SOLVED,["R"])
        a=c.post("/api/analyze",json={"state":state}).json()
        assert a["pattern_lower_bound"]==1
        r=c.post("/api/phase-replay",json={"state":state,"moves":["R'"]}).json()
        assert r["verified"] and r["observed_boundary"]==1
        assert r["frames"][-1]["state"]==SOLVED
