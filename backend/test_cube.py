import pytest
from cube import *
@pytest.mark.parametrize("move",MOVES)
def test_turn(move):
    inverse=move if move.endswith("2") else move[0] if move.endswith("'") else move+"'"
    state=apply(SOLVED,move)
    assert state!=SOLVED
    assert apply(state,inverse)==SOLVED
    cubies(state)
def test_random():
    for seed in range(100):
        moves,state=scramble(30,seed)
        assert len(compact(state))==40
        assert all(allowed(a,b) for a,b in zip(moves,moves[1:]))
def test_edge_flip():
    s=list(SOLVED);a,b=EDGES[0];s[a],s[b]=s[b],s[a]
    with pytest.raises(ValueError): cubies("".join(s))
def test_corner_twist():
    s=list(SOLVED);a,b,c=CORNERS[0];s[a],s[b],s[c]=s[c],s[a],s[b]
    with pytest.raises(ValueError): cubies("".join(s))
