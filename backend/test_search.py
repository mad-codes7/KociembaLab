import pytest
from cube import SOLVED,sequence,scramble
from search import solve,Limits
@pytest.mark.parametrize("algorithm",["bfs","iddfs","bidirectional"])
@pytest.mark.parametrize("moves,depth",[([],0),(["R"],1),(["R","U"],2),(["R","U","F"],3)])
def test_known_depth(algorithm,moves,depth):
    state=sequence(SOLVED,moves)
    result=solve(state,algorithm,Limits(seconds=15,nodes=100000,depth=depth))
    assert result["status"]=="solved"
    assert result["solution_length"]==depth
    assert sequence(state,result["moves"])==SOLVED
@pytest.mark.parametrize("algorithm",["bfs","iddfs","bidirectional"])
def test_limits(algorithm):
    state=sequence(SOLVED,["R","U","F"])
    assert solve(state,algorithm,Limits(nodes=1))["status"]=="node_limit"
    assert solve(state,algorithm,Limits(depth=0))["status"]=="depth_limit"
def test_comparison():
    for seed in range(5):
        _,state=scramble(3,seed)
        results=[solve(state,a,Limits(seconds=15,nodes=100000,depth=3)) for a in ["bfs","iddfs","bidirectional"]]
        assert all(r["verified"] for r in results)
        assert len({r["solution_length"] for r in results})==1
