import pytest
import kl_native as native
import cube
import coordinates

def test_native_crosscheck():
    for seed in range(100):
        _,s=cube.scramble(30,seed)
        assert native.compact(s)==cube.compact(s)
        assert native.cubies(s)==cube.cubies(s)
        assert native.coordinates(s)==coordinates.coordinates(s)
        assert native.from_compact(native.compact(s))==s
        for m in cube.MOVES:
            assert native.apply(s,m)==cube.apply(s,m)
            assert native.compact_turn(native.compact(s),m)==coordinates.compact_turn(cube.compact(s),m)

def test_native_scramble():
    for i in range(20):
        moves,s=native.scramble(30,i)
        assert native.sequence(cube.SOLVED,moves)==s
        assert native.scramble(30,i)==(moves,s)
        assert all(cube.allowed(a,b) for a,b in zip(moves,moves[1:]))
        native.cubies(s)

def test_native_invalid():
    s=list(cube.SOLVED)
    s[5],s[10]=s[10],s[5]
    with pytest.raises(ValueError): native.compact("".join(s))

@pytest.mark.parametrize("algorithm",["bfs","dfs","astar","ida_star"])
def test_native_solver(algorithm):
    from search import solve, Limits
    for seed in range(8):
        _,s=cube.scramble(3,seed)
        reference=solve(s,"bfs",Limits(seconds=10,depth=4,nodes=1000000))
        r=native.solve(s,algorithm,seconds=10,depth=4,nodes=1000000,trace=True)
        assert r["verified"] and r["engine"]=="C++20"
        assert r["solution_length"]>=reference["solution_length"]
        assert r["optimal"]==(algorithm!="dfs")
        if algorithm!="dfs": assert r["solution_length"]==reference["solution_length"]
        assert cube.sequence(s,r["moves"])==cube.SOLVED
        for edge in r["trace"]:
            assert native.compact_turn(bytes.fromhex(edge["parent"]),edge["move"]).hex()==edge["child"]

def test_pattern_tables():
    from heuristics import heuristic
    assert native.pattern_sizes()==[9072,9072,10560,10560]
    for seed in range(40):
        depth=seed%8
        _,s=cube.scramble(depth,seed)
        assert native.heuristic(s)==heuristic(cube.compact(s))
        assert native.heuristic(s)<=depth

def test_native_limits():
    _,s=cube.scramble(10,42)
    r=native.solve(s,"bfs",nodes=1)
    assert r["status"]=="node_limit" and not r["verified"]

@pytest.mark.parametrize("seed",[7,42,99])
def test_native_two_phase_deep(seed):
    _,s=cube.scramble(20,seed)
    r=native.solve(s,"kociemba",seconds=30,nodes=10000000,depth=30)
    assert r["verified"],r
    assert not r["optimal"]
    assert cube.sequence(s,r["moves"])==cube.SOLVED
    split=r["phase_boundary"]
    assert 0<=split<=len(r["moves"])
    c=cube.cubies(cube.sequence(s,r["moves"][:split]))
    assert not any(c["co"]) and not any(c["eo"])
    assert set(c["ep"][8:])==set(range(8,12))
    assert all(m in {"U","U2","U'","D","D2","D'","R2","L2","F2","B2"} for m in r["moves"][split:])

def test_production_dispatch():
    from fastapi.testclient import TestClient
    from main import app
    with TestClient(app) as c:
        assert c.get("/api/health").json()["engine"]=="C++20"
        s=cube.sequence(cube.SOLVED,["R","U"])
        for a in ["bfs","dfs","astar","ida_star","kociemba"]:
            r=c.post("/api/solve",json={"state":s,"algorithm":a,"seconds":10,"nodes":1000000,"depth":3 if a=="dfs" else 24}).json()
            assert r["verified"] and r["engine"]=="C++20",r
            assert cube.sequence(s,r["moves"])==cube.SOLVED
