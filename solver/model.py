from dataclasses import dataclass

@dataclass(frozen=True)
class Block:
    id: str
    color: str
    cells: tuple      # (dx, dy) offsets from the bounding box top left
    x: int            # starting top left position, board coordinates
    y: int
    ice: int = 0      # 0 means no ice
    axis: str = ""    # "h", "v" or "" for free

@dataclass(frozen=True)
class Gate:
    id: str
    color: str
    side: str         # "t", "b", "l", "r"
    start: int        # board x for t/b, board y for l/r
    length: int

@dataclass(frozen=True)
class Level:
    w: int
    h: int
    walls: frozenset  # (x, y) cells
    blocks: tuple
    gates: tuple