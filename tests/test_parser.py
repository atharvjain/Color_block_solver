import pytest
from solver.level_parser import parse_level

EXPECTED = {
    "test1": (2, 2),
    "test2": (8, 6),
    "test3": (10, 6),
    "test4": (14, 4),
    "test5": (14, 2),
}

@pytest.mark.parametrize("name,counts", EXPECTED.items())
def test_counts(name, counts):
    lvl = parse_level(open(f"levels/{name}.txt").read())
    assert (len(lvl.blocks), len(lvl.gates)) == counts

def test_modifiers():
    t4 = {b.id: b for b in parse_level(open("levels/test4.txt").read()).blocks}
    assert t4["C"].ice == 2 and t4["D"].ice == 2
    assert all(t4[i].axis == "h" for i in "0123")
    t5 = {b.id: b for b in parse_level(open("levels/test5.txt").read()).blocks}
    assert t5["9"].ice == 1