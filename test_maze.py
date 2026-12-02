"""Full pipeline test: config file -> generate -> solve -> write -> display."""
import sys

from maze_config import MazeConfig
from maze_display_utils import MazeColors
from maze_generator import MazeGenerator
from parser_utils import ConfigError
import maze_display_utils as display_utils


if __name__ == "__main__":
    config_file = sys.argv[1] if len(sys.argv) > 1 else "config.txt"

    try:
        maze_config = MazeConfig.from_file(config_file)
        maze = MazeGenerator(
            maze_config.width,
            maze_config.height,
            maze_config.entry,
            maze_config.exit,
            seed=maze_config.seed,
            perfect=maze_config.perfect,
        )
        maze.generate()
        path = maze.solve(maze_config.entry, maze_config.exit)
        maze.write_output_file(
            maze_config.output_file,
            maze_config.entry,
            maze_config.exit,
            path,
        )
        colors = MazeColors()
        display_utils.display(maze.grid, maze.entry, maze.exit, colors)
    except ConfigError as err:
        print(f"ConfigError: {err}", file=sys.stderr)
        sys.exit(1)
