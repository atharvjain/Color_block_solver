import pytest
from solver.level_parser import parse_level
from solver.simulator import Game
from solver.complete import solve_complete
from solver.validate import validate


@pytest.mark.parametrize("name", ["test1", "test2", "test3"])
def test_complete_solves_and_validates(name):
    level = parse_level(open(f"levels/{name}.txt").read())
    status, moves = solve_complete(Game(level), time_limit=30)
    assert status == "SOLVED"
    ok, msg = validate(level, moves)
    assert ok, msg


def test_level1_is_two_moves():
    level = parse_level(open("levels/test1.txt").read())
    status, moves = solve_complete(Game(level), time_limit=10)
    assert len(moves) == 2