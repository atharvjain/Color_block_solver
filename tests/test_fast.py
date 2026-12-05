import pytest
from solver.level_parser import parse_level
from solver.simulator import Game
from solver.fast import solve_fast
from solver.validate import validate


@pytest.mark.parametrize("name", ["big1","big2","big3","test1", "test2", "test3", "test4", "test5"])
def test_fast_solves_and_validates(name):
    level = parse_level(open(f"levels/{name}.txt").read())
    status, moves = solve_fast(Game(level), time_limit=50)
    assert status == "SOLVED"
    ok, msg = validate(level, moves)
    assert ok, msg