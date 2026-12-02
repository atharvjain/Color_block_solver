import pytest
from solver.level_parser import parse_level
from solver.simulator import Game, IllegalMove


def load(name):
    return Game(parse_level(open(f"levels/{name}.txt").read()))


def test_level1_hand_solution():
    g = load("test1")
    s = g.initial_state()
    s = g.apply_move(s, "1", 2, 0)          # green goes up and exits
    assert s[g.index["1"]] is None
    assert not g.is_won(s)
    s = g.apply_move(s, "0", 0, 3)          # pink goes down and exits
    assert g.is_won(s)


def test_illegal_moves_rejected():
    g = load("test1")
    s = g.initial_state()
    with pytest.raises(IllegalMove):
        g.apply_move(s, "1", 1, 0)          # diagonal
    with pytest.raises(IllegalMove):
        g.apply_move(s, "1", 2, 1)          # not a move


def test_ice_block_frozen_at_start():
    g = load("test5")
    s = g.initial_state()
    moved = {g.blocks[i].id for i, _, _, _ in g.moves(s)}
    assert "9" not in moved
    with pytest.raises(IllegalMove):
        g.apply_move(s, "9", 1, 0)


def test_directional_and_ice_in_level4():
    g = load("test4")
    s = g.initial_state()
    moves = list(g.moves(s))
    moved = {g.blocks[i].id for i, _, _, _ in moves}
    assert "C" not in moved and "D" not in moved
    for i, nx, ny, _ in moves:
        if g.blocks[i].axis == "h":
            assert ny == s[i][1]