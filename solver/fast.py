import heapq
import itertools
import time

INF = 10 ** 9


def _next_exit_h(game, state):
    """Lower bound on moves until the next block exits."""
    best = INF
    for i in game.targets:
        pos = state[i]
        if pos is None:
            continue
        d = game.dist[i].get(pos)
        if d is None:
            return INF              # this block can never leave
        if d < best:
            best = d
    return best


def _next_exit(game, start, deadline):
    """Shortest move sequence after which at least one more block has left."""
    exits0 = start.count(None)
    h0 = _next_exit_h(game, start)
    if h0 >= INF:
        return "EXHAUSTED", None, None
    k0 = game.key(start)
    best_g = {k0: 0}
    parent = {k0: None}
    tie = itertools.count()
    heap = [(h0, next(tie), 0, start, k0)]
    expanded = 0
    while heap:
        _, _, g, state, key = heapq.heappop(heap)
        if g > best_g[key]:
            continue
        if state.count(None) > exits0:
            moves = []
            k = key
            while parent[k] is not None:
                k, mv = parent[k]
                moves.append(mv)
            return "FOUND", moves[::-1], state
        expanded += 1
        if expanded % 200 == 0 and time.time() > deadline:
            return "TIMEOUT", None, None
        for i, nx, ny, new in game.moves(state):
            ng = g + 1
            nk = game.key(new)
            if ng >= best_g.get(nk, INF):
                continue
            h = 0 if new.count(None) > exits0 else _next_exit_h(game, new)
            if h >= INF:
                continue
            best_g[nk] = ng
            parent[nk] = (key, (game.blocks[i].id, nx, ny))
            heapq.heappush(heap, (ng + h, next(tie), ng, new, nk))
    return "EXHAUSTED", None, None


def solve_fast(game, time_limit=55.0, log=None):
    """Staged search: repeatedly find the shortest way to get one more
    block out. Quick, always makes progress, not shortest overall."""
    deadline = time.time() + time_limit
    state = game.initial_state()
    if game.heuristic(state) is None:
        return "UNSOLVABLE", None
    plan, stage = [], 0
    while not game.is_won(state):
        status, moves, after = _next_exit(game, state, deadline)
        if status == "TIMEOUT":
            if log:
                log(f"  timeout during stage {stage + 1}")
            return "TIMEOUT", None
        if status == "EXHAUSTED":
            return "UNSOLVABLE", None
        stage += 1
        plan.extend(moves)
        state = after
        if log:
            log(f"  stage {stage}: {len(moves)} moves, {state.count(None)} blocks gone")
    return "SOLVED", plan