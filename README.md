*This project has been created as part of the 42 curriculum by rafcrist, matertu.*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator that reads a configuration file, generates a reproducible maze, finds its shortest solution, exports its walls in hexadecimal format and displays it in the terminal. It supports perfect mazes (acyclic connected corridors) and non-perfect mazes intended for Pac-Man-like gameplay. A pattern of fully closed cells forms the number 42 when the dimensions permit it.

## Instructions

Requires Python 3.10 or later. From the repository root, preferably in a virtual environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
make install
make run
```

The required application command is:

```sh
python3 a_maze_ing.py config.txt
```

The main entry point and interactive menu are pending integration on this development branch. To exercise the existing pipeline before integration, use `python3 test_maze.py config.txt`.

Other commands: `make debug` starts pdb, `make clean` removes caches and `make lint` runs the mandatory checks. `make lint-strict` is an optional stricter check.

### Configuration file

A plain text file contains one KEY=VALUE pair per line. Lines beginning with # are comments. The six required keys and the optional seed are:

| Key | Meaning | Example |
| --- | --- | --- |
| WIDTH | Positive number of columns | 20 |
| HEIGHT | Positive number of rows | 15 |
| ENTRY | Entry coordinates x,y | 0,0 |
| EXIT | Distinct exit coordinates x,y | 19,14 |
| OUTPUT_FILE | Output filename | maze.txt |
| PERFECT | Boolean generation mode | False |
| SEED | Optional integer for reproducibility | 100 |

Coordinates are zero-based, with x increasing to the right and y downwards. Entry and exit must be inside the grid and must not be isolated pattern cells. The default mode is non-perfect; PERFECT remains a required configuration key.

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=100
```

### Output and visualization

Each cell is encoded by one hexadecimal digit. Bits 0, 1, 2 and 3 represent north, east, south and west respectively; 1 means closed. Rows are followed by a blank line, entry coordinates, exit coordinates and a shortest path using N, E, S and W. Each line ends with a newline. The terminal renderer distinguishes walls, entry, exit and the 42 pattern. The final interactive application must also allow regeneration, showing/hiding the solution and changing wall colours; integration and final verification remain pending.

## Algorithms and technical choices

The perfect generator uses iterative randomized depth-first search (DFS), also known as recursive backtracking implemented with an explicit stack. It starts with closed walls, reserves the 42 cells and opens passages to unvisited neighbours. This builds a spanning tree over reachable corridor cells, yielding a unique path between any two of them. We chose DFS because it is simple to implement with a stack, naturally creates winding corridors and avoids Python recursion-depth limitations.

The non-perfect generator starts from a perfect maze and modifies walls to reduce dead ends and create loops while avoiding fully open 3x3 areas. The final gameplay constraints, including independent routes, require integration and validation against the supplied analyzer.

Breadth-first search (BFS) finds a shortest path because every move has equal cost. A FIFO queue explores successive distance layers; a parent mapping reconstructs the path from the exit to the entry.

Walls use integer bitmasks so that wall checks and updates are compact. Shared walls must be updated on both adjacent cells. A dedicated random.Random instance provides seeded reproducibility. Resetting the grid before each public generate call prevents passages from accumulating while preserving the random sequence for regeneration.

## Reusable generator

The MazeGenerator class is independent of the configuration parser and terminal renderer. It exposes the grid and the solution without requiring the application or output file. The distribution is named mazegen. Packaging is pending on this development branch; the intended final installation and rebuild commands are:

```sh
python3 -m pip install build
python3 -m build --wheel --outdir .
python3 -m pip install mazegen-1.0.0-py3-none-any.whl
```

Usage after package installation:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    seed=100,
    perfect=True,
)
maze.generate()
print(maze.grid)
print(maze.solve(maze.entry, maze.exit))
```

Until the package is built, the same example works with `from maze_generator import MazeGenerator`. Width, height, entry, exit, seed and perfect are customizable. Set perfect=False for the non-perfect mode. The grid is a list of rows of integer wall bitmasks; solve returns a list of cardinal direction letters. Call generate again to regenerate. A new instance with identical parameters and seed reproduces the initial generation under the same implementation.

## Team and project management

- rafcrist: maze core, wall operations, seeded randomness, perfect generation, 42 pattern, BFS solver, hexadecimal encoding, output writing, public API and packaging.
- matertu: configuration parsing and validation, terminal rendering, colours, non-perfect generation and interactive controls.
- Both: integration, review and validation.

The initial plan split work into small Trello cards, with feature branches for individual components. As development progressed, integration dependencies became clearer: the public API was based on the non-perfect branch, and the generator was separated from rendering. Regeneration was tested and fixed by resetting the grid before generation. Packaging, documentation and final compliance were added explicitly after reviewing the subject.

What worked well: dividing responsibilities, testing the public API in isolation, using separate branches and checking regeneration with graph edge counts. What could be improved: integrate smaller changes earlier, agree on shared method signatures and filenames, and run lint and end-to-end checks more frequently. Final retrospective should be reviewed by both teammates after integration.

Tools: Git, GitHub, Trello, Python, flake8, mypy and the subject-provided maze analyzer for final validation.

## Resources

- Python documentation: https://docs.python.org/3/
- random: https://docs.python.org/3/library/random.html
- collections.deque: https://docs.python.org/3/library/collections.html#collections.deque
- Bitwise operations: https://docs.python.org/3/library/stdtypes.html#bitwise-operations-on-integer-types
- DFS: https://en.wikipedia.org/wiki/Depth-first_search
- BFS: https://en.wikipedia.org/wiki/Breadth-first_search
- Python Packaging User Guide: https://packaging.python.org/
- flake8: https://flake8.pycqa.org/
- mypy: https://mypy.readthedocs.io/
- A-Maze-ing subject version 2.3 and supplied maze_analyzer.py.

AI assistance: ChatGPT was used to help plan tasks, explain DFS/BFS and bitwise operations, draft hexadecimal encoding, output writing and the 42 pattern, review public API design and regeneration, suggest tests, and draft the README, Makefile and license. The team is responsible for understanding, reviewing and testing all contributed code and documentation. Update this disclosure to reflect any additional AI assistance before submission.

## License

MIT; see [LICENSE.md](LICENSE.md).
