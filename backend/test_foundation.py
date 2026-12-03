import pytest
from cube import *
from coordinates import *
@pytest.mark.parametrize("face",FACES)
def test_group_laws(face):
    assert sequence(SOLVED,[face]*4)==SOLVED
    assert sequence(SOLVED,[face+"2"]*2)==SOLVED
    assert sequence(SOLVED,[face]*2)==apply(SOLVED,face+"2")
def test_compact_transitions():
    for seed in range(30):
        _,s=scramble(25,seed)
        c=compact(s)
        assert from_compact(c)==s
        for m in MOVES:
            assert compact_turn(c,m)==compact(apply(s,m))
def test_parity_mismatch():
    s=list(SOLVED)
    for a,b in zip(EDGES[0],EDGES[1]): s[a],s[b]=s[b],s[a]
    with pytest.raises(ValueError): cubies("".join(s))
def test_color_count_and_centers():
    with pytest.raises(ValueError): cubies("U"*54)
    s=list(SOLVED);s[4],s[13]=s[13],s[4]
    with pytest.raises(ValueError): cubies("".join(s))
def test_coordinates():
    assert all(v==0 for v in coordinates(SOLVED).values())
    for seed in range(30):
        _,s=scramble(25,seed)
        c=coordinates(s)
        assert 0<=c["corner_permutation"]<40320
        assert 0<=c["edge_permutation"]<479001600
        assert 0<=c["corner_twist"]<2187
        assert 0<=c["edge_flip"]<2048
def test_seed_and_limits():
    assert scramble(20,7)==scramble(20,7)
    assert scramble(0)==([],SOLVED)
    with pytest.raises(ValueError): scramble(101)
