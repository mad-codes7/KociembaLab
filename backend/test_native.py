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
