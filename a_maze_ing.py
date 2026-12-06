"""A-Maze-ing command-line application.

Reads a maze configuration file, generates a perfect or non-perfect maze
through the reusable `mazegen` package, solves its shortest path, writes
the hexadecimal output file and launches the interactive terminal display.

Usage:
    python3 a_maze_ing.py config.txt
"""
import sys

from maze_config import ConfigError, MazeConfig
from maze_display import display_maze
from mazegen import MazeGenerator


def generate_maze(
    maze: MazeGenerator,
    config: MazeConfig,
) -> tuple[list[list[int]], list[str]]:
    """Generate, solve, and save a maze according to the given config."""
    maze.generate()
    path = maze.solve(config.entry, config.exit)
    maze.write_output_file(
        config.output_file,
        config.entry,
        config.exit,
        path,
    )
    return maze.grid, path


def main(argv: list[str] | None = None) -> int:
    """Run the A-Maze-ing CLI application and return an exit status."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(
            "Usage: python3 a_maze_ing.py <config_file>",
            file=sys.stderr,
        )
        return 1

    config_file = args[0]

    try:
        maze_config = MazeConfig.from_file(config_file)
        maze = MazeGenerator(
            width=maze_config.width,
            height=maze_config.height,
            entry=maze_config.entry,
            exit=maze_config.exit,
            seed=maze_config.seed,
            perfect=maze_config.perfect,
        )
        grid, path = generate_maze(maze, maze_config)
        warning = (
            None
            if maze.pattern_cells
            else "Error: maze too small for the 42 pattern."
        )
        display_maze(
            grid,
            maze_config.entry,
            maze_config.exit,
            path=path,
            regenerate=lambda: generate_maze(maze, maze_config),
            warning=warning,
        )
    except ConfigError as err:
        print(f"ConfigError: {err}", file=sys.stderr)
        return 1
    except (ValueError, TypeError) as err:
        print(f"ValidationError: {err}", file=sys.stderr)
        return 1
    except OSError as err:
        print(f"IOError: {err}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
