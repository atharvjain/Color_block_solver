import time
from collections import deque


def _path(parent, state):
    moves = []
    while parent[state] is not None:
        state, move = parent[state]
        moves.append(move)
    return moves[::-1]


def solve_bsf(game, time_limit=55.0, log=None):
    """Breadth first search. Finds a shortest solution, and can prove
    UNSOLVABLE because it only stops early on a timeout."""
    start = game.initial_state()
    if game.is_won(start):
        return "SOLVED", []

    t0 = time.time()
    parent = {start: None}
    queue = deque([start])
    expanded = 0

    while queue:
        state = queue.popleft()
        expanded += 1
        if expanded % 200 == 0 and time.time() - t0 > time_limit:
            if log:
                log(f"timeout after {expanded} expansions, {len(parent)} states seen")
            return "TIMEOUT", None
        for i, nx, ny, new in game.moves(state):
            if new in parent:
                continue
            parent[new] = (state, (game.blocks[i].id, nx, ny))
            if game.is_won(new):
                if log:
                    log(f"solved after {expanded} expansions, {len(parent)} states seen")
                return "SOLVED", _path(parent, new)
            queue.append(new)

    if log:
        log(f"search exhausted, {len(parent)} states seen")
    return "UNSOLVABLE", None