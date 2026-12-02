import glob
from solver.level_parser import parse_level

for path in sorted(glob.glob("levels/test*.txt")):
    lvl = parse_level(open(path).read())
    print(f"\n{path}: {lvl.w}x{lvl.h}, {len(lvl.blocks)} blocks, {len(lvl.gates)} gates, {len(lvl.walls)} walls")
    for b in lvl.blocks:
        print("  ", b.id, b.color, b.cells, (b.x, b.y), "ice", b.ice, "axis", b.axis)
    for g in lvl.gates:
        print("  gate", g.id, g.color, g.side, g.start, g.length)