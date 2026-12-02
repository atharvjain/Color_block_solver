import argparse
import sys
import time

from solver.level_parser import parse_level
from solver.simulator import Game
from solver.complete import solve_complete

SOLVERS = {"complete": solve_complete}


def main():
    ap = argparse.ArgumentParser(description="Color Block Crush solver")
    ap.add_argument("level", help="path to a level in the ASCII format")
    ap.add_argument("--solver", choices=sorted(SOLVERS), default="complete")
    ap.add_argument("--verbose", action="store_true", help="debug info to stderr")
    args = ap.parse_args()

    def log(msg):
        if args.verbose:
            print(msg, file=sys.stderr)

    with open(args.level) as f:
        level = parse_level(f.read())
    game = Game(level)

    t0 = time.time()
    status, moves = SOLVERS[args.solver](game, log=log)
    log(f"{args.solver}: {status} in {time.time() - t0:.2f}s")

    print(f"STATUS: {status}")
    if status == "SOLVED":
        print(f"MOVES: {len(moves)}")
        for bid, x, y in moves:
            print(f"{bid} {x} {y}")


if __name__ == "__main__":
    main()