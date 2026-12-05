from .model import Level

DIRS_ALL = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIRS_H = ((1, 0), (-1, 0))
DIRS_V = ((0, 1), (0, -1))


class IllegalMove(Exception):
    pass


class Game:
    """Rules of the puzzle. A state is a tuple with one entry per block:
    (x, y) of its top left corner, or None once the block has left."""

    def __init__(self, level: Level):
        self.level = level
        self.w, self.h = level.w, level.h
        self.walls = level.walls
        self.blocks = level.blocks
        self.index = {b.id: i for i, b in enumerate(self.blocks)}
        self.size = [
            (max(dx for dx, _ in b.cells) + 1, max(dy for _, dy in b.cells) + 1)
            for b in self.blocks
        ]
        self.dirs = [
            DIRS_H if b.axis == "h" else DIRS_V if b.axis == "v" else DIRS_ALL
            for b in self.blocks
        ]
        self.gates_by_color = {}
        for g in level.gates:
            self.gates_by_color.setdefault(g.color, []).append(g)
        # Only blocks whose color has a gate must leave. The rest are obstacles.
        self.targets = tuple(
            i for i, b in enumerate(self.blocks) if b.color in self.gates_by_color
        )
        # Speed tables
        self.wallmask = 0
        for x, y in self.walls:
            self.wallmask |= 1 << (y * self.w + x)
        self.masks, self.ready = [], []
        for i, b in enumerate(self.blocks):
            bw, bh = self.size[i]
            table = {}
            for y in range(self.h - bh + 1):
                for x in range(self.w - bw + 1):
                    m = 0
                    for dx, dy in b.cells:
                        m |= 1 << ((y + dy) * self.w + x + dx)
                    if not m & self.wallmask:
                        table[(x, y)] = m
            self.masks.append(table)
            self.ready.append({p for p in table if self._can_exit(i, *p)})
        self._build_dist()

        # Identical blocks are interchangeable, so group them
        groups = {}
        for i, b in enumerate(self.blocks):
            groups.setdefault((b.color, b.cells, b.ice, b.axis), []).append(i)
        self.groups = [tuple(g) for g in groups.values() if len(g) > 1]

    def initial_state(self):
        return tuple((b.x, b.y) for b in self.blocks)

    def is_won(self, state):
        return all(state[i] is None for i in self.targets)

    def _occupancy(self, state):
        occ = {}
        for i, pos in enumerate(state):
            if pos is None:
                continue
            x, y = pos
            for dx, dy in self.blocks[i].cells:
                occ[(x + dx, y + dy)] = i
        return occ

    def _fits(self, i, x, y, occ):
        for dx, dy in self.blocks[i].cells:
            cx, cy = x + dx, y + dy
            if not (0 <= cx < self.w and 0 <= cy < self.h):
                return False
            if (cx, cy) in self.walls:
                return False
            if occ.get((cx, cy), i) != i:
                return False
        return True

    def _can_exit(self, i, x, y):
        bw, bh = self.size[i]
        x1, y1 = x + bw - 1, y + bh - 1
        for g in self.gates_by_color.get(self.blocks[i].color, ()):
            end = g.start + g.length
            if g.side == "t" and y == 0 and g.start <= x and x1 < end:
                return True
            if g.side == "b" and y1 == self.h - 1 and g.start <= x and x1 < end:
                return True
            if g.side == "l" and x == 0 and g.start <= y and y1 < end:
                return True
            if g.side == "r" and x1 == self.w - 1 and g.start <= y and y1 < end:
                return True
        return False

    def _settle(self, state):
        ready = self.ready
        if not any(p is not None and p in ready[i] for i, p in enumerate(state)):
            return state
        state = list(state)
        changed = True
        while changed:
            changed = False
            exits = state.count(None)
            for i, pos in enumerate(state):
                if pos is None or self.blocks[i].ice > exits:
                    continue
                if pos in ready[i]:
                    state[i] = None
                    exits += 1
                    changed = True
        return tuple(state)

    def moves(self, state, ends_only=False):
        """Yield (block_index, new_x, new_y, new_state) for every legal stop.
        With ends_only, keep only the final stop of each slide and stops
        that sit on a gate position."""
        exits = state.count(None)
        occ = 0
        for i, pos in enumerate(state):
            if pos is not None:
                occ |= self.masks[i][pos]
        for i, pos in enumerate(state):
            if pos is None or self.blocks[i].ice > exits:
                continue
            table = self.masks[i]
            others = occ ^ table[pos]
            for ddx, ddy in self.dirs[i]:
                stops = []
                nx, ny = pos[0] + ddx, pos[1] + ddy
                while True:
                    m = table.get((nx, ny))
                    if m is None or m & others:
                        break
                    stops.append((nx, ny))
                    nx += ddx
                    ny += ddy
                if ends_only and stops:
                    keep = [s for s in stops[:-1] if s in self.ready[i]]
                    stops = keep + [stops[-1]]
                for sx, sy in stops:
                    new = state[:i] + ((sx, sy),) + state[i + 1:]
                    yield i, sx, sy, self._settle(new)

    def apply_move(self, state, block_id, x, y):
        """Check one move from an output file and return the new state."""
        if block_id not in self.index:
            raise IllegalMove(f"unknown block {block_id}")
        i = self.index[block_id]
        if state[i] is None:
            raise IllegalMove("block has already left")
        if self.blocks[i].ice > state.count(None):
            raise IllegalMove("block is frozen")
        x0, y0 = state[i]
        dx, dy = x - x0, y - y0
        if (dx != 0) == (dy != 0):
            raise IllegalMove("must slide along one straight line")
        step = ((dx > 0) - (dx < 0), (dy > 0) - (dy < 0))
        if step not in self.dirs[i]:
            raise IllegalMove("direction not allowed for this block")
        occ = self._occupancy(state)
        for k in range(1, abs(dx) + abs(dy) + 1):
            if not self._fits(i, x0 + step[0] * k, y0 + step[1] * k, occ):
                raise IllegalMove("path is blocked")
        return self._settle(state[:i] + ((x, y),) + state[i + 1:])
    
    def _build_dist(self):
        """For each block, fewest own moves to reach a gate position,
        on an empty board. Slides are reversible, so search outward from
        the gate positions."""
        self.dist = []
        for i in range(len(self.blocks)):
            table = self.masks[i]
            d = {p: 0 for p in self.ready[i]}
            frontier = list(d)
            while frontier:
                nxt = []
                for p in frontier:
                    for ddx, ddy in self.dirs[i]:
                        q = (p[0] + ddx, p[1] + ddy)
                        while q in table:
                            if q not in d:
                                d[q] = d[p] + 1
                                nxt.append(q)
                            q = (q[0] + ddx, q[1] + ddy)
                frontier = nxt
            self.dist.append(d)

    def heuristic(self, state):
        """Lower bound on moves left, or None if some block can never leave."""
        h = 0
        for i in self.targets:
            pos = state[i]
            if pos is not None:
                d = self.dist[i].get(pos)
                if d is None:
                    return None
                h += d
        return h

    def key(self, state):
        """Canonical form: identical blocks sorted, so swaps are not new states."""
        if not self.groups:
            return state
        s = list(state)
        for g in self.groups:
            vals = sorted((state[i] for i in g),
                        key=lambda p: (-1, -1) if p is None else p)
            for i, v in zip(g, vals):
                s[i] = v
        return tuple(s)