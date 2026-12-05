import time
from solver.level_parser import parse_level
from solver.simulator import Game
from solver.complete import solve_complete
from solver.fast import solve_fast
from solver.validate import validate

NAMES = ["test1", "test2", "test3", "test4", "test5", "big1", "big2", "big3"]

print(f"{'level':8}{'solver':10}{'status':9}{'moves':7}{'seconds':8}  check")
for name_ in NAMES:
    level = parse_level(open(f"levels/{name_}.txt").read())
    for name, fn in (("complete", solve_complete), ("fast", solve_fast)):
        t0 = time.time()
        status, moves = fn(Game(level), time_limit=50)
        secs = time.time() - t0
        ok = validate(level, moves)[1] if status == "SOLVED" else "-"
        print(f"{name_:8}{name:10}{status:9}{len(moves) if moves else 0:<7}{secs:<8.2f}  {ok}", flush=True)