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

@pytest.mark.parametrize("algorithm",["bfs","iddfs","bidirectional","ida_star"])
def test_native_solver(algorithm):
    from search import solve, Limits
    for seed in range(8):
        _,s=cube.scramble(3,seed)
        reference=solve(s,algorithm,Limits(seconds=10,depth=4,nodes=1000000))
        r=native.solve(s,algorithm,seconds=10,depth=4,nodes=1000000,trace=True)
        assert r["verified"] and r["engine"]=="C++20"
        assert r["solution_length"]==reference["solution_length"]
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
