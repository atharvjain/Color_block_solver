# Color Block Crush Solver

Two solvers for the Color Block Crush sliding block puzzle, written in Python. You give it a level file in the ASCII format from the brief and it prints the moves that get every block out through a gate of its color, or tells you the level can't be solved.

The complete solver (`--solver complete`) uses A star search. When it finishes, its answer is a shortest one, and it can prove that a level has no solution. The fast solver (`--solver fast`) gets one block out at a time. That is much quicker on big levels, but it doesn't promise the shortest answer.

## Setup

You need Python 3.10 or newer (I used 3.13). The only package is pytest, and only the tests use it.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On Mac or Linux the activate line is `source .venv/bin/activate`.

## Running a level

```
python solve.py levels/test1.txt --solver fast
```

This prints:

```
STATUS: SOLVED
MOVES: 2
1 2 0
0 0 3
```

The first line is SOLVED, UNSOLVABLE or TIMEOUT. If the level is solved, the next line is the number of moves, followed by one line per move: the block id, then the new x and y of the block's top left corner. Positions are board coordinates with (0, 0) at the top left cell of the board, not counting the border. Only this output goes to stdout. Anything else goes to stderr.

You can also use `--solver complete` (the default), `--time-limit 30` to change the 50 second limit, `--verbose` to print search details to stderr, and `--save result_output` to also write the output to a file named after the level and the solver.

UNSOLVABLE is only printed when the search finished without finding a solution. If time runs out first, it prints TIMEOUT.

## Saved results

The `result_output` folder has the output of both solvers for every level, for example `test2_fast.txt` and `big1_complete.txt`. Each file is exactly what `solve.py` printed. The TIMEOUT and UNSOLVABLE files are just the one status line. To make them again on Windows PowerShell:

```
foreach ($f in Get-ChildItem levels\*.txt) { foreach ($s in "complete","fast") { python solve.py $f.FullName --solver $s --save result_output | Out-Null } }
```

On Mac or Linux:

```
for f in levels/*.txt; do for s in complete fast; do python solve.py "$f" --solver $s --save result_output > /dev/null; done; done
```

It takes 4 to 5 minutes, because the complete solver uses its whole time limit on big1 and big3.

To check a saved answer, the validator replays every move with its own simple slide checking code:

```
python -m solver.validate levels/test2.txt result_output/test2_fast.txt
```

It prints something like `valid, 13 moves`, or says which move was illegal.

## Trying your own level

Save it in the same format as the PDF: a `w=` line, an `h=` line, then the COLOR, ID and MODIFIERS grids. The grids include the border, so a 6 by 6 board is 8 rows of 8 columns. The BLOCKS and EXITS tables are ignored. Then run `solve.py` on the file as above.

## Tests

`python -m pytest` runs 26 tests and takes about a minute. `test_parser.py` checks the level reader on the five given levels: how many blocks and gates it finds, and that it reads the ice values and horizontal only blocks on levels 4 and 5. `test_simulator.py` checks the rules: a hand played solution of level 1 wins, illegal moves are rejected, ice blocks can't move at the start, and directional blocks stay in their row. `test_complete.py` and `test_fast.py` run each solver on levels and replay every answer through the validator. The fast solver is tested on all eight solvable levels. The complete solver is tested on levels 1 to 3, and level 1 must take exactly 2 moves. `test_unsolvable.py` checks that both solvers print UNSOLVABLE on the two levels that have no solution.

The `levels` folder has the five levels from the brief, two levels with no solution, and three bigger ones I made myself (`big1` to `big3`, up to 12x12 and 25 blocks). For those I started from a solved board and scrambled it with random reverse slides, so they are solvable by construction. They only use the basic rules. Ice and directional blocks are covered by levels 4 and 5.

## Layout

```
solve.py             the command line tool
requirements.txt
solver/
    model.py         Block, Gate and Level data classes
    level_parser.py  reads the three ASCII layers and the border
    simulator.py     moves, auto exit, ice, directional blocks, win check
    complete.py      the complete solver
    fast.py          the fast solver
    validate.py      replays an output file and checks it
levels/              the level files
tests/               the automated tests
result_output/       saved output for every level and solver
compare.py           runs both solvers on every level and prints a table
docs/writeup.pdf     short write up of the design
```

## How it works

A state is a tuple with one entry per block: the (x, y) of its top left corner, or None once the block has left. Ice needs no extra state, because a frozen block unlocks once enough entries are None. Blocks with the same color, shape and modifiers are interchangeable, so their positions are sorted and swapped arrangements count as one state.

To generate moves, each block that is on the board and not frozen is slid one cell at a time in each direction it is allowed to use, until it would hit a wall, an edge or another block. Every stop along the way is a legal move. Each block has a bitmask for every position it can occupy, so checking a slide is one integer AND. After each move, any block sitting on a gate of its color leaves, and this repeats until nothing more leaves, because one exit can unlock an ice block.

The complete solver is A star. For each block I work out once how many moves it needs to reach a gate position on an empty board, by searching backwards from the gate positions. The estimate for a state is the sum of those numbers for the blocks that still have to leave. A move only changes one block, so the sum never overestimates, which is why the first solution found is a shortest one. If some block has no route to a gate at all, the level is reported UNSOLVABLE straight away.

The fast solver repeatedly finds the shortest move sequence after which at least one more block has left, applies it, and repeats. A block leaving never hurts, because it only frees space and can only unlock ice. So each stage keeps the level solvable, and if a stage can't get another block out, the level really is unsolvable. Each stage is a small search, so the work stays shallow even when the full answer is 50 moves long. The result is shortest at each stage but not necessarily shortest overall.

## Results

These are from my Windows laptop with Python 3.13, so your times will differ. Both solvers solve all five given levels. The complete solver's answers are 2, 10, 24, 49 and 43 moves, and level 4 takes it about 30 seconds. The fast solver's answers are 2, 13, 31, 50 and 43 moves. It is much quicker on level 3 (0.3 seconds against 6.1), but on level 4, which has ice blocks, it took 24.6 seconds, so it gains little there.

On the bigger levels the complete solver timed out on big1 (10x10, 18 blocks) and big3 (12x12, 25 blocks). The fast solver solved them in 1.4 and 13.9 seconds with 32 and 53 moves. On big2 (12x12, 22 blocks) the complete solver found 37 moves in 0.1 seconds and the fast solver found 39 in 1.3. Running `python compare.py` prints all of this in a table and takes about 3 minutes.

## Assumptions

A few points in the brief weren't fully specified, so this is what I assumed. A block can stop at any cell along a slide, not only at a wall or another block. A block leaves when its bounding box touches the matching edge and fits fully inside a gate of its color on that edge. Exits are checked after every move and repeated until nothing more leaves, and every exit counts toward unlocking ice. Blocks whose color has no gate never have to leave and just act as obstacles. Output positions are the top left corner of the block's bounding box. For an L shaped block that is missing its top left cell, that corner is an empty cell. If the game you compare against treats any of these differently, move counts or even some answers could differ.

## Known limits

The complete solver can't be relied on to finish inside 60 seconds on large levels. It stops cleanly with TIMEOUT at 50 seconds instead of running over. The fast solver is not always faster, as level 4 shows, and a level with many ice blocks could be slow for both solvers. The bigger levels are ones I made, so they show how the solvers scale but they can't stand in for every possible level.
