import sys
from .level_parser import parse_level
from .simulator import Game, IllegalMove


def parse_output(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    status = lines[0].split(":", 1)[1].strip()
    if status != "SOLVED":
        return status, []
    n = int(lines[1].split(":", 1)[1])
    moves = []
    for line in lines[2:]:
        bid, x, y = line.split()
        moves.append((bid, int(x), int(y)))
    if len(moves) != n:
        raise ValueError("MOVES count does not match the lines given")
    return status, moves


def validate(level, moves):
    game = Game(level)
    state = game.initial_state()
    for step, (bid, x, y) in enumerate(moves, 1):
        try:
            state = game.apply_move(state, bid, x, y)
        except IllegalMove as e:
            return False, f"move {step} ({bid} {x} {y}): {e}"
    if not game.is_won(state):
        return False, "moves are legal but the level is not solved"
    return True, f"valid, {len(moves)} moves"


if __name__ == "__main__":
    level = parse_level(open(sys.argv[1]).read())
    status, moves = parse_output(open(sys.argv[2]).read())
    if status != "SOLVED":
        print(f"nothing to check, status is {status}")
    else:
        print(validate(level, moves)[1])