"""Full pipeline test: config file -> generate -> solve -> write -> display."""
import sys

from maze_config import ConfigError, MazeConfig
from maze_display import display_maze
from maze_generator import MazeGenerator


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
        grid, path = generate_maze(maze, maze_config)
        display_maze(
            grid,
            maze_config.entry,
            maze_config.exit,
            path=path,
            seed=maze_config.seed,
            regenerate=lambda: generate_maze(maze, maze_config),
        )
    except ConfigError as err:
        print(f"ConfigError: {err}", file=sys.stderr)
        sys.exit(1)
