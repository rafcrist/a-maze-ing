import random
import sys
from collections import deque

import maze_display_utils as display_utils
from maze_display_utils import MazeColors


class MazeGenerator:
    """Creates the base structure for a maze and validates cell access."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8
    ALL_WALLS = NORTH | EAST | SOUTH | WEST
    DIRECTIONS = {
        NORTH: (0, -1),
        EAST: (1, 0),
        SOUTH: (0, 1),
        WEST: (-1, 0),
    }

    def __init__(self, 
                width: int,
                height: int,
                entry: tuple[int, int],
                exit: tuple[int, int],
                seed: int | None = None) -> None:
        """Initialize the maze with width, height, and all walls closed."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.rng = random.Random(seed)
        

        self.grid: list[list[int]] = []
        for _ in range(self.height):
            line = [self.ALL_WALLS] * self.width
            self.grid.append(line)

        self.pattern_cells = self.create_42_pattern()

    def create_42_pattern(self) -> set[tuple[int, int]]:
        """Return the centered coordinates of the closed 42 cells."""
        mask = (
            "#.#.###",
            "#.#...#",
            "###.###",
            "..#.#..",
            "..#.###",
        )
        pattern_width = len(mask[0])
        pattern_height = len(mask)
        if (self.width < pattern_width + 2
                or self.height < pattern_height + 2):
            return (set())

        start_x = self.width // 2 - pattern_width // 2
        start_y = self.height // 2 - pattern_height // 2
        cells: set[tuple[int, int]] = set()
        for y, row in enumerate(mask):
            for x, char in enumerate(row):
                if (char == "#"):
                    cells.add((start_x + x, start_y + y))
        return (cells)

    def is_valid_position(self, x: int, y: int) -> bool:
        """Check if the given position is inside the maze."""
        if (x >= 0 and x < self.width and y >= 0 and y < self.height):
            return (True)
        return (False)

    def get_cell(self, x: int, y: int) -> int:
        """Return the cell if the position is valid,
        or raise an error otherwise."""
        if (self.is_valid_position(x, y)):
            cell = self.grid[y][x]
            return (cell)
        raise ValueError("Invalid cell.")

    def has_wall(self, x: int, y: int, wall: int) -> bool:
        """Verify whether a specific wall exists in the cell."""
        cell = self.get_cell(x, y)
        result = cell & wall
        if (result):
            return (True)
        return (False)

    def is_border_wall(self, x: int, y: int, wall: int) -> bool:
        """Check if the given wall lies on the outer border of the maze."""
        if wall == self.NORTH and y == 0:
            return True
        if wall == self.SOUTH and y == self.height - 1:
            return True
        if wall == self.WEST and x == 0:
            return True
        if wall == self.EAST and x == self.width - 1:
            return True
        return False

    def remove_wall(self, x: int, y: int, wall: int) -> None:
        if not self.is_valid_position(x, y):
            return
        if self.is_border_wall(x, y, wall):
            return
        if wall not in self.DIRECTIONS:
            return
        dx, dy = self.DIRECTIONS[wall]
        nx, ny = x + dx, y + dy
        if ((x, y) in self.pattern_cells
                or (nx, ny) in self.pattern_cells):
            return

        self.grid[y][x] &= ~wall
        if self.is_valid_position(nx, ny):
            opposite = (wall << 2) if wall < 4 else (wall >> 2)
            self.grid[ny][nx] &= ~opposite

    def add_wall(self, x: int, y: int, wall: int) -> None:
        """Add a wall to (x, y) and the opposite wall to its neighbor."""
        if not self.is_valid_position(x, y):
            return
        if wall not in self.DIRECTIONS:
            return
        dx, dy = self.DIRECTIONS[wall]
        nx, ny = x + dx, y + dy

        self.grid[y][x] |= wall
        if self.is_valid_position(nx, ny):
            opposite = (wall << 2) if wall < 4 else (wall >> 2)
            self.grid[ny][nx] |= opposite

    def generate_perfect(self) -> None:
        if (not self.pattern_cells):
            print("Error: maze too small for the 42 pattern.",
                  file=sys.stderr)

        visited = {(0, 0)}
        visited.update(self.pattern_cells)
        stack = [(0, 0)]

        while (stack):
            x, y = stack[-1]
            neighbors = []

            # East
            nx = x + 1
            ny = y
            if (self.is_valid_position(nx, ny)
               and (nx, ny) not in visited):
                neighbors.append((nx, ny))

            # West
            nx = x - 1
            ny = y
            if (self.is_valid_position(nx, ny)
               and (nx, ny) not in visited):
                neighbors.append((nx, ny))

            # North
            nx = x
            ny = y - 1
            if (self.is_valid_position(nx, ny)
               and (nx, ny) not in visited):
                neighbors.append((nx, ny))

            # South
            nx = x
            ny = y + 1
            if (self.is_valid_position(nx, ny)
               and (nx, ny) not in visited):
                neighbors.append((nx, ny))

            if (neighbors):
                next_cell = self.rng.choice(neighbors)
                nx, ny = next_cell
                visited.add(next_cell)
                stack.append(next_cell)
                if (nx == x + 1):
                    self.remove_wall(x, y, self.EAST)
                elif (nx == x - 1):
                    self.remove_wall(x, y, self.WEST)
                elif (ny == y + 1):
                    self.remove_wall(x, y, self.SOUTH)
                elif (ny == y - 1):
                    self.remove_wall(x, y, self.NORTH)
            else:
                stack.pop()

    def encode_cell(self, x: int, y: int) -> str:
        """Encode a cell's wall bitmask as one hexadecimal digit."""
        return (format(self.get_cell(x, y), "X"))

    def encode_hex_grid(self) -> list[str]:
        """Encode the full maze grid as hexadecimal rows."""
        rows: list[str] = []
        for y in range(self.height):
            row = ""
            for x in range(self.width):
                row += self.encode_cell(x, y)
            rows.append(row)
        return (rows)

    def write_output_file(
        self,
        filename: str,
        entry: tuple[int, int],
        exit: tuple[int, int],
        path: list[str],
    ) -> None:
        """Write maze data using the required output format."""
        with open(filename, "w", encoding="utf-8") as output:
            output.writelines(row + "\n" for row in self.encode_hex_grid())
            output.write("\n")
            output.write(f"{entry[0]},{entry[1]}\n")
            output.write(f"{exit[0]},{exit[1]}\n")
            output.write(" ".join(path) + "\n")

    def display(self, colors: MazeColors | None = None) -> None:
        display_utils.display(self.grid, self.entry, self.exit, colors)

    def solve(self, entry: tuple[int, int],
              exit: tuple[int, int]) -> list[str]:
        directions = [
            (0, -1, self.NORTH),
            (1, 0, self.EAST),
            (0, 1, self.SOUTH),
            (-1, 0, self.WEST)
        ]
        queue = deque([entry])
        visited = {entry}
        parents: dict[tuple[int, int], tuple[int, int]] = {}
        while (queue):
            x, y = queue.popleft()
            if ((x, y) == exit):
                break
            for dx, dy, wall in directions:
                nx = x + dx
                ny = y + dy
                if (self.is_valid_position(nx, ny)
                        and not self.has_wall(x, y, wall)
                        and (nx, ny) not in visited):
                    queue.append((nx, ny))
                    visited.add((nx, ny))
                    parents[(nx, ny)] = x, y
        if not (exit in visited):
            return ([])

        path: list[str] = []
        current = exit
        while (current != entry):
            previous = parents[current]

            cx, cy = current
            px, py = previous

            dx = cx - px
            dy = cy - py
            if (dy == -1):
                path.append("N")
            elif (dy == 1):
                path.append("S")
            elif (dx == -1):
                path.append("W")
            elif (dx == 1):
                path.append("E")
            current = previous
        path.reverse()
        return (path)

    def __destroy_close_paths(self) -> None:
        """Open dead-ends (3-wall cells) to create an imperfect Pac-Man-like maze."""
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if cell.bit_count() != 3:
                    continue

                candidates = [
                    wall for wall, (dx, dy) in self.DIRECTIONS.items()
                    if (cell & wall)
                    and not self.is_border_wall(x, y, wall)
                    and (x + dx, y + dy) not in self.pattern_cells
                ]
                if candidates:
                    self.remove_wall(x, y, self.rng.choice(candidates))

    def __can_break_wall(self, x: int, y: int, wall: int) -> bool:
        """Return True if the wall at (x, y) does not touch the 42 pattern."""
        dx, dy = self.DIRECTIONS[wall]
        return (
            (x, y) not in self.pattern_cells
            and (x + dx, y + dy) not in self.pattern_cells
        )

    def __break_wall_sequence(
        self,
        cells: list[tuple[int, int]],
        wall: int,
        max_run: int,
    ) -> None:
        """Break runs of `max_run` consecutive cells that share `wall`."""
        streak: list[tuple[int, int]] = []

        for x, y in cells:
            if not (self.grid[y][x] & wall):
                streak.clear()
                continue

            streak.append((x, y))
            if len(streak) < max_run:
                continue

            breakable = [
                (cx, cy) for cx, cy in streak
                if self.__can_break_wall(cx, cy, wall)
            ]
            if breakable:
                chosen = self.rng.choice(breakable)
                self.remove_wall(chosen[0], chosen[1], wall)
                streak = streak[streak.index(chosen) + 1:]
            else:
                streak.pop(0)

    def __break_long_walls(self, max_run: int = 3) -> None:
        """Break long horizontal and vertical walls across rows and columns."""
        for y in range(self.height - 1):
            row = [(x, y) for x in range(self.width)]
            self.__break_wall_sequence(row, self.SOUTH, max_run)

        for x in range(self.width - 1):
            col = [(x, y) for y in range(self.height)]
            self.__break_wall_sequence(col, self.EAST, max_run)

    def __is_open_3x3(self, center_x: int, center_y: int) -> bool:
        """Check if the 3x3 block centered at (center_x, center_y) has no internal walls."""
        start_x = center_x - 1
        start_y = center_y - 1
        for y in range(start_y, start_y + 3):
            for x in range(start_x, start_x + 3):
                if x < start_x + 2 and (self.grid[y][x] & self.EAST):
                    return False
                if y < start_y + 2 and (self.grid[y][x] & self.SOUTH):
                    return False
        return True

    def __fix_open_3x3(self) -> None:
        """Break any open 3x3 area by adding one random wall to its center cell."""
        walls = tuple(self.DIRECTIONS)
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.grid[y][x] == 0 and self.__is_open_3x3(x, y):
                    self.add_wall(x, y, self.rng.choice(walls))

    def generate_imperfect(self) -> None:
        """Generate an imperfect Pac-Man-like maze."""
        self.generate_perfect()
        self.__destroy_close_paths()
        self.__break_long_walls()
        self.__fix_open_3x3()
