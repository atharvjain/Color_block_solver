import pytest
from solver.level_parser import parse_level
from solver.simulator import Game
from solver.complete import solve_complete
from solver.fast import solve_fast


@pytest.mark.parametrize("solver", [solve_complete, solve_fast])
@pytest.mark.parametrize("name", ["unsolvable1", "unsolvable2"])
def test_unsolvable_levels(solver, name):
    level = parse_level(open(f"levels/{name}.txt").read())
    status, moves = solver(Game(level), time_limit=10)
    assert status == "UNSOLVABLE"
    assert moves is None