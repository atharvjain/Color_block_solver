import argparse
import os
import sys
import time

from solver.level_parser import parse_level
from solver.simulator import Game
from solver.complete import solve_complete
from solver.fast import solve_fast

SOLVERS = {"complete": solve_complete, "fast": solve_fast}


def main():
    ap = argparse.ArgumentParser(description="Color Block Crush solver")
    ap.add_argument("level", help="path to a level in the ASCII format")
    ap.add_argument("--solver", choices=sorted(SOLVERS), default="complete")
    ap.add_argument("--verbose", action="store_true", help="debug info to stderr")
    ap.add_argument("--time-limit", type=float, default=50.0,
                    help="seconds before giving up (default 50)")
    ap.add_argument("--save", metavar="DIR",
                    help="also write the output to DIR/<level>_<solver>.txt")
    args = ap.parse_args()

    def log(msg):
        if args.verbose:
            print(msg, file=sys.stderr)

    with open(args.level, encoding="utf-8-sig") as f:
        level = parse_level(f.read())
    game = Game(level)

    t0 = time.time()
    status, moves = SOLVERS[args.solver](game, time_limit=args.time_limit, log=log)
    log(f"{args.solver}: {status} in {time.time() - t0:.2f}s")

    out = [f"STATUS: {status}", f"MOVES: {len(moves) if moves else 0}"]
    if status == "SOLVED":
        out += [f"{bid} {x} {y}" for bid, x, y in moves]
    text = "\n".join(out) + "\n"
    sys.stdout.write(text)

    if args.save:
        os.makedirs(args.save, exist_ok=True)
        name = os.path.splitext(os.path.basename(args.level))[0]
        path = os.path.join(args.save, f"{name}_{args.solver}.txt")
        with open(path, "w", newline="\n") as f:
            f.write(text)


if __name__ == "__main__":
    main()