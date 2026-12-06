"""mazegen - reusable maze generator from the A-Maze-ing project.

Usage:
    from mazegen import MazeGenerator

    maze = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14),
                         seed=100, perfect=True)
    maze.generate()
    print(maze.grid)                          # rows of 4-bit wall masks
    print(maze.solve(maze.entry, maze.exit))  # e.g. ['E', 'S', ...]
"""
from .maze_generator import MazeGenerator

__all__ = ["MazeGenerator"]
__version__ = "1.0.0"
