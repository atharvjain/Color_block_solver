import heapq
import itertools
import time


def _path(parent, key):
    moves = []
    while parent[key] is not None:
        key, mv = parent[key]
        moves.append(mv)
    return moves[::-1]


def solve_complete(game, time_limit=55.0, log=None):
    """A* with an admissible, consistent heuristic. Returns a shortest
    solution, and UNSOLVABLE only when the search space is exhausted."""
    start = game.initial_state()
    h0 = game.heuristic(start)
    if h0 is None:
        return "UNSOLVABLE", None
    t0 = time.time()
    k0 = game.key(start)
    best_g = {k0: 0}
    parent = {k0: None}
    tie = itertools.count()
    heap = [(h0, h0, next(tie), 0, start, k0)]
    expanded = 0

    while heap:
        _, _, _, g, state, key = heapq.heappop(heap)
        if g > best_g[key]:
            continue
        if game.is_won(state):
            if log:
                log(f"solved: {expanded} expansions, {len(best_g)} states seen")
            return "SOLVED", _path(parent, key)
        expanded += 1
        if expanded % 500 == 0 and time.time() - t0 > time_limit:
            if log:
                log(f"timeout: {expanded} expansions, {len(best_g)} states seen")
            return "TIMEOUT", None
        for i, nx, ny, new in game.moves(state):
            ng = g + 1
            nk = game.key(new)
            if ng >= best_g.get(nk, 10 ** 9):
                continue
            h = game.heuristic(new)
            if h is None:
                continue
            best_g[nk] = ng
            parent[nk] = (key, (game.blocks[i].id, nx, ny))
            heapq.heappush(heap, (ng + h, h, next(tie), ng, new, nk))

    if log:
        log(f"exhausted: {expanded} expansions, {len(best_g)} states seen")
    return "UNSOLVABLE", None