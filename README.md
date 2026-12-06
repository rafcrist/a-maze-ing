*This project has been created as part of the 42 curriculum by rafcrist, matertu.*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator and interactive terminal application. It reads a configuration file, generates reproducible perfect or non-perfect mazes through the standalone reusable `mazegen` library, computes a shortest solution path from entry to exit, writes the maze in hexadecimal wall-bitmask format, and displays it in the terminal with ANSI colours and interactive controls. When the maze dimensions allow it (at least 9x7), a centered pattern of fully closed cells spells `42`.

## Instructions

Requires Python 3.10 or later. From the repository root, preferably inside a virtual environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
make install
make run
```

The main program accepts the path to any configuration file:

```sh
python3 a_maze_ing.py config.txt
```

Available `Makefile` targets:

- `make install`: installs development and build tools (`flake8`, `mypy`, `build`).
- `make run`: runs `python3 a_maze_ing.py config.txt` (override with `CONFIG=path/to/file.txt`).
- `make debug`: runs the application under Python's built-in debugger (`pdb`).
- `make clean`: removes cache and temporary build directories (`__pycache__`, `.mypy_cache`, `.pytest_cache`, `build`, `dist`, `*.egg-info`).
- `make lint`: runs `flake8` and `mypy` with the mandatory flags (`--warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs`).
- `make lint-strict`: runs `flake8` and `mypy --strict`.

### Configuration file

The configuration file is plain text with one `KEY=VALUE` pair per line. Blank lines and lines beginning with `#` are ignored. Six keys are mandatory and `SEED` is optional:

| Key | Required | Meaning | Example |
| --- | --- | --- | --- |
| `WIDTH` | Yes | Strictly positive number of columns | `20` |
| `HEIGHT` | Yes | Strictly positive number of rows | `15` |
| `ENTRY` | Yes | Zero-based entry coordinates `x,y` | `0,0` |
| `EXIT` | Yes | Zero-based exit coordinates `x,y` (distinct from `ENTRY`) | `19,14` |
| `OUTPUT_FILE` | Yes | Destination path for the hexadecimal maze file | `maze.txt` |
| `PERFECT` | Yes | Boolean generation mode (`True` or `False`) | `False` |
| `SEED` | No | Optional integer seed for reproducible generation | `100` |

Coordinates are zero-based with `x` increasing to the right and `y` increasing downwards. Both `ENTRY` and `EXIT` must lie inside the grid, must be distinct, and cannot overlap the closed cells of the `42` pattern. Invalid files, syntax errors, missing/duplicate/unknown keys, invalid types, out-of-range coordinates or unwritable output paths are reported cleanly to `stderr` without tracebacks. `PERFECT=False` rejects grids whose maximum cycle rank `(WIDTH - 1) * (HEIGHT - 1)` is below two.

Default `config.txt`:

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=100
```

### Output file and terminal visualization

Each cell is encoded as a single uppercase hexadecimal digit (`0`-`F`) representing a 4-bit wall mask (`1` = closed wall, `0` = open passage):

- Bit 0 (`1`): North
- Bit 1 (`2`): East
- Bit 2 (`4`): South
- Bit 3 (`8`): West
- `F` (`15`): All four walls closed (used for the `42` pattern)

The output file consists of `HEIGHT` rows of `WIDTH` hexadecimal digits, followed by one blank line, `ENTRY` coordinates (`x,y`), `EXIT` coordinates (`x,y`), and a shortest path encoded as a continuous sequence of cardinal steps (`N`, `E`, `S`, `W`). Every line ends with a newline.

The interactive terminal display renders walls, the `42` pattern, the entry (green), the exit (red) and, when toggled on, the shortest path, with four controls:

1. Re-generate a new Maze (generates a fresh maze advancing the same RNG state, recalculates the shortest path, updates the output file and redraws the terminal — works both with and without `SEED`).
2. Show / Hide the shortest path.
3. Rotate the wall colours (cycles through six distinct non-clashing colour palettes for walls, the `42` pattern and the solution path).
4. Quit (also exits cleanly on `EOF` / `Ctrl+D` or `Ctrl+C`).

## Data structures and algorithms

### Data structure

- **Grid (`maze.grid`)**: a `list[list[int]]` of `height` independent rows of `width` integers, each storing a 4-bit wall bitmask. Wall operations (`remove_wall`, `__add_wall`) always update the shared wall symmetrically on both neighbouring cells, keep outer borders closed, protect the `42` pattern cells and invalidate the cached solution.
- **`42` pattern (`maze.pattern_cells`)**: a `set[tuple[int, int]]` of centered coordinates forming the digits `4` and `2` when `width >= 9` and `height >= 7`. A wider mask is used from 11x9, and a compact mask from 9x7; both avoid geometric dead ends. When the grid is smaller, `pattern_cells` is empty and an error message is printed to `stderr`.
- **RNG (`maze.rng`)**: a dedicated `random.Random(seed)` instance per generator, ensuring reproducibility for identical parameters and safe sequential regeneration without affecting Python's global RNG state.
- **Solution cache (`maze.solution`)**: stores the latest shortest path for `(entry, exit)` and is cleared whenever the grid is reset or modified; `solve()` always returns a fresh copy so external mutations cannot corrupt the cache.

### Algorithms and technical choices

- **Perfect maze generation (Iterative Randomized DFS / Recursive Backtracking)**: starts from a fully closed grid with `pattern_cells` pre-marked as visited, and carves passages to unvisited neighbours using an explicit stack. This builds a spanning tree over all navigable cells, guaranteeing full connectivity, no cycles, and a unique simple path between any two navigable cells. We chose iterative DFS because it is straightforward to implement and explain, naturally produces winding corridors, and avoids Python's recursion limit on large grids.
- **Non-perfect maze generation (Pac-Man-like post-processing)**: starts from a perfect maze and only opens shared walls when they do not create a fully open 3x3 area. Connectivity is therefore preserved throughout.
  1. Dead-end removal (`__destroy_dead_ends`): opens safe walls at cells with three closed walls until at most two dead ends remain.
  2. Long-wall breaking (`__break_long_walls`): breaks runs of closed walls to improve navigability, also using safe openings.
  3. Cycle guarantee (`__ensure_cycles`): counts independent cycles using `E - V + 1` (open passages minus navigable cells plus one), then opens additional safe walls if needed to reach two cycles. It does not confuse two alternative paths with two independent cycles.
  4. Final validation: accept the first board with at most two dead ends, as required by the subject. Up to 16 seeded attempts are allowed; if no valid board can be generated, a clear error is returned instead of exporting an invalid maze.
- **Shortest path solver (Breadth-First Search)**: uses `collections.deque` as a FIFO queue over unweighted open passages with a parent map to reconstruct a guaranteed shortest sequence of `N`, `E`, `S`, `W` moves. BFS is optimal for unweighted grids and runs in linear time `O(width * height)`.

## Reusable generator (`mazegen`)

The `mazegen` package (`mazegen/__init__.py` and `mazegen/maze_generator.py`) is completely independent from the configuration parser (`maze_config.py`), terminal renderer (`maze_display.py`) and CLI entry point (`a_maze_ing.py`). It uses only the Python standard library.

### Building and installing the package

The prebuilt wheel `mazegen-1.0.0-py3-none-any.whl` is included at the repository root. To rebuild and install it in any environment:

```sh
python3 -m pip install build
python3 -m build --wheel --outdir .
python3 -m pip install mazegen-1.0.0-py3-none-any.whl
```

### Usage example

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

Customizable parameters:

- `width`, `height`: positive integers (`width * height >= 2`).
- `entry`, `exit`: distinct `(x, y)` tuples inside the grid and outside the `42` pattern.
- `seed`: optional integer (or `None` for non-deterministic generation).
- `perfect`: `True` for a perfect maze, `False` (default) for a non-perfect maze.

Accessing results:

- `maze.grid`: 2D list of integer wall bitmasks (`maze.grid[y][x]`).
- `maze.encode_hex_grid()`: list of uppercase hexadecimal row strings.
- `maze.solve(start, goal)`: list of `'N'`, `'E'`, `'S'`, `'W'` steps forming a shortest path.
- `maze.write_output_file(filename, entry, exit, path)`: exports the maze in the project output format.
- Calling `maze.generate()` again resets the grid cleanly and generates the next maze from the generator's `rng`.

## Project structure

```text
.
├── a_maze_ing.py                   # Main CLI application
├── config.txt                      # Default configuration file
├── LICENSE.md                      # MIT License
├── Makefile                        # Install, run, debug, clean, lint targets
├── maze_config.py                  # Configuration parser and validator
├── maze_display.py                 # ANSI terminal renderer and interactive menu
├── mazegen/
│   ├── __init__.py                 # Public package exports (MazeGenerator)
│   ├── maze_generator.py           # Core generator, solver and hex exporter
│   └── py.typed                    # PEP 561 typing marker
├── mazegen-1.0.0-py3-none-any.whl  # Built distributable wheel package
├── pyproject.toml                  # PEP 621 / setuptools build metadata
└── README.md                       # Project documentation
```

## Team and project management

### Roles and responsibilities

- **rafcrist**: maze core, bitwise wall operations, seeded randomness, perfect DFS generation, centered `42` pattern, BFS shortest-path solver, hexadecimal encoding, output file writer, public API (`generate`, `reset_grid`, `is_border_wall`, `perfect` parameter) and Python packaging setup.
- **matertu**: configuration file parser and validation, strict parameter/property validation in `MazeGenerator`, solution caching, non-perfect maze generation (dead-end removal, long-wall breaking, open 3x3 prevention, two independent routes), ANSI terminal renderer, colour rotation and interactive menu.
- **Both**: branch integration, review, testing and final validation.

### Planning evolution and retrospective

The team initially broke the project into Trello cards and separate feature branches per component (maze core, wall operations, seed, hex encoder, output writer, BFS solver, `42` pattern, config parser, renderer, non-perfect generation and public API). As features matured, integration dependencies became clearer: the display module was decoupled from `MazeGenerator`, the parser modules were consolidated into `maze_config.py`, and the public API and packaging were prepared separately before unifying both development branches into the final application `a_maze_ing.py`.

- **What worked well**: clear separation of responsibilities, keeping `MazeGenerator` independent from I/O and rendering, modular feature branches, and verifying graph invariants programmatically (connectivity, acyclicity, wall symmetry, 3x3 checks and independent routes) rather than only visually.
- **What could be improved**: integrating feature branches more frequently, agreeing earlier on shared method signatures and file names (`a_maze_ing.py`, package layout, output path separator), and running `flake8`, `mypy` and end-to-end tests continuously on every branch.

### Tools used

Git, GitHub, Trello, Python 3, `venv`, `pip`, `setuptools`/`build`, `flake8`, `mypy`, and output/graph validation scripts.

## Resources

- Python 3 documentation: https://docs.python.org/3/
- `random` module: https://docs.python.org/3/library/random.html
- `collections.deque`: https://docs.python.org/3/library/collections.html#collections.deque
- Bitwise operations in Python: https://docs.python.org/3/library/stdtypes.html#bitwise-operations-on-integer-types
- Depth-first search (DFS): https://en.wikipedia.org/wiki/Depth-first_search
- Breadth-first search (BFS): https://en.wikipedia.org/wiki/Breadth-first_search
- Menger's theorem (edge-disjoint paths): https://en.wikipedia.org/wiki/Menger%27s_theorem
- Python Packaging User Guide: https://packaging.python.org/
- `flake8`: https://flake8.pycqa.org/
- `mypy`: https://mypy.readthedocs.io/
- 42 A-Maze-ing subject (version 2.3).

### AI usage disclosure

- ChatGPT was used during development to help plan tasks, explain DFS/BFS and bitwise operations, draft hexadecimal encoding, output writing and the `42` pattern, review public API design and regeneration, suggest tests, and draft initial documentation, `Makefile` and license files.
- An AI coding assistant (Antigravity) was also used during final branch integration to merge the two feature branches, audit compliance against project requirements, fix edge cases in non-perfect maze generation (`__ensure_two_routes`, `__break_wall_sequence`, 3x3 ordering), output formatting and menu regeneration with `SEED`, assemble `a_maze_ing.py`, verify typing/linting, rebuild and test the `mazegen` wheel package, and update this README.
- ChatGPT was also used for the final subject 2.3 review, cycle-rank validation, safe wall openings, pattern geometry, colour rotation, and regression testing.
- Both developers remain responsible for understanding, reviewing and defending all code and documentation in the repository.

## License

MIT; see [LICENSE.md](LICENSE.md).
