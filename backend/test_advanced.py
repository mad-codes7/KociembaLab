import pytest
from cube import SOLVED, sequence, compact, scramble
from search import solve, Limits
from heuristics import heuristic, warm_patterns
from two_phase import solve_two_phase
from fastapi.testclient import TestClient
from main import app

def test_pattern_tables():
    assert warm_patterns()==[9072,9072,10560,10560]
    assert heuristic(compact(SOLVED))==0
    for seed in range(10):
        for depth in range(1,5):
            _,state=scramble(depth,seed)
            assert heuristic(compact(state))<=depth

@pytest.mark.parametrize("kind",["pattern","misplaced"])
def test_ida(kind):
    state=sequence(SOLVED,["R","U","F"])
    result=solve(state,"ida_star",Limits(seconds=20,depth=3,heuristic=kind))
    assert result["verified"] and result["solution_length"]==3
    assert sequence(state,result["moves"])==SOLVED

def test_native():
    _,state=scramble(20,42)
    result=solve_two_phase(state,Limits(seconds=30,depth=24))
    assert result["verified"]
    assert sequence(state,result["moves"])==SOLVED
    assert result["nodes_expanded"] is None

def test_api():
    client=TestClient(app)
    assert len(client.get("/api/algorithms").json()["algorithms"])==5
    state=sequence(SOLVED,["R"])
    r=client.post("/api/solve",json={"state":state,"algorithm":"ida_star","depth":1})
    assert r.status_code==200 and r.json()["verified"]
    assert client.post("/api/solve",json={"state":"invalid"}).status_code==422
    assert client.post("/api/solve",json={"state":state,"nodes":0}).status_code==422
    assert "coordinates" in client.post("/api/validate",json={"state":state}).json()
