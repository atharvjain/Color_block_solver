from .model import Block, Gate, Level

SECTIONS = ("COLOR", "ID", "MODIFIERS", "BLOCKS", "EXITS")

def parse_level(text: str) -> Level:
    w = h = None
    sections, current = {}, None
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("w="):
            w = int(s[2:]); continue
        if s.startswith("h="):
            h = int(s[2:]); continue
        if s.endswith(":") and s[:-1] in SECTIONS:
            current = s[:-1]; sections[current] = []; continue
        if current:
            sections[current].append(s.split())

    color, ids, mods = sections["COLOR"], sections["ID"], sections["MODIFIERS"]
    # Grids include the border, so they are (h+2) rows by (w+2) columns.
    assert w is not None and h is not None, "missing w= or h= line"
    for name, g in (("COLOR", color), ("ID", ids), ("MODIFIERS", mods)):
        assert len(g) == h + 2 and all(len(r) == w + 2 for r in g), (
            f"{name}: expected {h + 2} rows x {w + 2} cols, "
            f"got {len(g)} rows, column counts {sorted({len(r) for r in g})}"
        )

    walls, cells_by_id, mod_by_id = set(), {}, {}
    for r in range(1, h + 1):
        for c in range(1, w + 1):
            x, y = c - 1, r - 1          # border offset removed here
            if color[r][c] == "#":
                walls.add((x, y)); continue
            bid = ids[r][c]
            if bid == ".":
                continue
            cells_by_id.setdefault(bid, []).append((x, y, color[r][c]))
            if mods[r][c] != ".":        # tag cell is not always the box corner
                mod_by_id[bid] = mods[r][c]

    blocks = []
    for bid, cells in cells_by_id.items():
        x0 = min(x for x, _, _ in cells)
        y0 = min(y for _, y, _ in cells)
        offsets = tuple(sorted((x - x0, y - y0) for x, y, _ in cells))
        m = mod_by_id.get(bid, "")
        ice = int(m[1:]) if m.startswith("i") else 0
        axis = "h" if m == "-" else "v" if m == "|" else ""
        blocks.append(Block(bid, cells[0][2], offsets, x0, y0, ice, axis))

    sides = {
        "t": [(c, 0) for c in range(1, w + 1)],
        "b": [(c, h + 1) for c in range(1, w + 1)],
        "l": [(0, r) for r in range(1, h + 1)],
        "r": [(w + 1, r) for r in range(1, h + 1)],
    }
    gates = []
    for side, border in sides.items():
        found = {}
        for c, r in border:
            if ids[r][c] != ".":
                found.setdefault(ids[r][c], []).append((c, r))
        for gid, pos in found.items():
            along = [c - 1 if side in "tb" else r - 1 for c, r in pos]
            c0, r0 = pos[0]
            gates.append(Gate(gid, color[r0][c0], side, min(along), len(pos)))

    return Level(w, h, frozenset(walls), tuple(blocks), tuple(gates))