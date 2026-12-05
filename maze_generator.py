import random
import sys
from collections import deque


def _validate_strict_int(value: object) -> int:
    """Validate that a value is a strict integer (rejecting booleans)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(
            f"expected strict int, got {type(value).__name__}"
        )
    return value


def _validate_positive_int(value: object) -> int:
    """Validate that a value is a strictly positive integer (> 0)."""
    validated = _validate_strict_int(value)
    if validated <= 0:
        raise ValueError(
            f"must be strictly positive (> 0), got {validated}"
        )
    return validated


def _validate_optional_strict_int(value: object) -> int | None:
    """Validate that a value is either None or a strict integer."""
    if value is None:
        return None
    return _validate_strict_int(value)


def _validate_min_cells(
    width: int, height: int, min_cells: int = 2
) -> None:
    """Validate that the grid contains at least `min_cells` cells."""
    total_cells = width * height
    if total_cells < min_cells:
        raise ValueError(
            f"maze must have at least {min_cells} cells, "
            f"got {width}x{height} ({total_cells} cell)"
        )


def _validate_coordinate(
    value: object,
    width: int,
    height: int,
    blocked: set[tuple[int, int]],
) -> tuple[int, int]:
    """Validate (x, y) inside maze bounds and outside blocked cells."""
    if not isinstance(value, tuple) or len(value) != 2:
        raise TypeError(
            f"expected a 2-tuple of strict ints, got {type(value).__name__}"
        )
    x = _validate_strict_int(value[0])
    y = _validate_strict_int(value[1])
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(
            f"coordinates ({x}, {y}) out of maze bounds ({width}x{height})"
        )
    if (x, y) in blocked:
        raise ValueError(
            f"coordinates ({x}, {y}) cannot overlap the '42' pattern"
        )
    return (x, y)


def _validate_distinct_coords(
    entry: tuple[int, int], exit_pos: tuple[int, int]
) -> None:
    """Validate that entry and exit coordinates are distinct."""
    if entry == exit_pos:
        raise ValueError(
            f"entry and exit coordinates must be distinct, got {entry}"
        )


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
    LETTER_TO_WALL = {
        "N": NORTH,
        "E": EAST,
        "S": SOUTH,
        "W": WEST,
    }

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        seed: int | None = None,
        perfect: bool = False,
    ) -> None:
        """Initialize the maze with validated geometry, endpoints, and seed."""
        self._width = self._get_width(width)
        self._height = self._get_height(height)
        self._validate_dimensions(self._width, self._height)
        self.pattern_cells = self.create_42_pattern()
        self._entry = self._get_entry(entry)
        self._exit = self._get_exit(exit)
        self._validate_entry_exit(self._entry, self._exit)
        self._seed = self._get_seed(seed)
        self.rng = random.Random(self._seed)
        self.perfect = perfect

        self.solution: list[str] = []
        self.reset_grid()

    def reset_grid(self) -> None:
        """Reset all maze cells to closed walls."""
        self.grid: list[list[int]] = []
        for _ in range(self.height):
            line = [self.ALL_WALLS] * self.width
            self.grid.append(line)
        self.solution = []

    @property
    def width(self) -> int:
        """Return the maze width."""
        return self._width

    @property
    def height(self) -> int:
        """Return the maze height."""
        return self._height

    @property
    def entry(self) -> tuple[int, int]:
        """Return the entry coordinates."""
        return self._entry

    @property
    def exit(self) -> tuple[int, int]:
        """Return the exit coordinates."""
        return self._exit

    @property
    def seed(self) -> int | None:
        """Return the random seed used by the generator."""
        return self._seed

    def _get_width(self, width: int) -> int:
        """Validate and return the maze width."""
        try:
            return _validate_positive_int(width)
        except (TypeError, ValueError) as err:
            raise type(err)(f"Invalid WIDTH: {err}") from err

    def _get_height(self, height: int) -> int:
        """Validate and return the maze height."""
        try:
            return _validate_positive_int(height)
        except (TypeError, ValueError) as err:
            raise type(err)(f"Invalid HEIGHT: {err}") from err

    def _get_entry(self, entry: tuple[int, int]) -> tuple[int, int]:
        """Validate and return the entry coordinates."""
        try:
            return _validate_coordinate(
                entry, self._width, self._height, self.pattern_cells
            )
        except (TypeError, ValueError) as err:
            raise type(err)(f"Invalid ENTRY: {err}") from err

    def _get_exit(self, exit_pos: tuple[int, int]) -> tuple[int, int]:
        """Validate and return the exit coordinates."""
        try:
            return _validate_coordinate(
                exit_pos, self._width, self._height, self.pattern_cells
            )
        except (TypeError, ValueError) as err:
            raise type(err)(f"Invalid EXIT: {err}") from err

    def _get_seed(self, seed: int | None) -> int | None:
        """Validate and return the maze seed."""
        try:
            return _validate_optional_strict_int(seed)
        except TypeError as err:
            raise TypeError(f"Invalid SEED: {err}") from err

    def _validate_dimensions(self, width: int, height: int) -> None:
        """Validate combined maze dimensions for entry/exit viability."""
        try:
            _validate_min_cells(width, height, min_cells=2)
        except ValueError as err:
            raise ValueError(f"Invalid DIMENSIONS: {err}") from err

    def _validate_entry_exit(
        self, entry: tuple[int, int], exit_pos: tuple[int, int]
    ) -> None:
        """Validate that entry and exit are distinct positions."""
        try:
            _validate_distinct_coords(entry, exit_pos)
        except ValueError as err:
            raise ValueError(f"Invalid ENTRY/EXIT: {err}") from err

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

    @staticmethod
    def __opposite_wall(wall: int) -> int:
        """Return the wall bit opposite to `wall`."""
        return (wall << 2) if wall < 4 else (wall >> 2)

    def remove_wall(self, x: int, y: int, wall: int) -> bool:
        """Remove a shared wall while preserving borders and the 42 pattern."""
        if not self.is_valid_position(x, y) or wall not in self.DIRECTIONS:
            return False
        if not (self.grid[y][x] & wall):
            return False
        dx, dy = self.DIRECTIONS[wall]
        nx, ny = x + dx, y + dy
        if not self.is_valid_position(nx, ny):
            return False
        if (x, y) in self.pattern_cells or (nx, ny) in self.pattern_cells:
            return False

        self.grid[y][x] &= ~wall
        self.grid[ny][nx] &= ~self.__opposite_wall(wall)
        self.solution = []
        return True

    def __add_wall(self, x: int, y: int, wall: int) -> None:
        """Add a wall to (x, y) and the opposite wall to its neighbor."""
        dx, dy = self.DIRECTIONS[wall]
        nx, ny = x + dx, y + dy
        self.grid[y][x] |= wall
        self.grid[ny][nx] |= self.__opposite_wall(wall)
        self.solution = []

    def generate_perfect(self) -> None:
        """Generate a perfect maze using randomized depth-first search."""
        if (not self.pattern_cells):
            print("Error: maze too small for the 42 pattern.",
                  file=sys.stderr)

        visited = {(0, 0)}
        visited.update(self.pattern_cells)
        stack = [(0, 0)]

        while (stack):
            x, y = stack[-1]
            neighbors = []
            for wall, (dx, dy) in self.DIRECTIONS.items():
                nx, ny = x + dx, y + dy
                if self.is_valid_position(nx, ny) and (nx, ny) not in visited:
                    neighbors.append((nx, ny, wall))

            if (neighbors):
                nx, ny, wall = self.rng.choice(neighbors)
                visited.add((nx, ny))
                stack.append((nx, ny))
                self.remove_wall(x, y, wall)
            else:
                stack.pop()

    def encode_cell(self, x: int, y: int) -> str:
        """Encode a cell's wall bitmask as one hexadecimal digit."""
        return (format(self.get_cell(x, y), "X"))

    def encode_hex_grid(self) -> list[str]:
        """Encode the full maze grid as hexadecimal rows."""
        return [
            "".join(format(cell, "X") for cell in row)
            for row in self.grid
        ]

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

    def solve(self, entry: tuple[int, int],
              exit: tuple[int, int]) -> list[str]:
        """Find a shortest path using BFS and return NESW steps."""
        if entry == self.entry and exit == self.exit and self.solution:
            return self.solution
        queue = deque([entry])
        visited = {entry}
        parents: dict[tuple[int, int], tuple[int, int]] = {}
        while (queue):
            x, y = queue.popleft()
            if ((x, y) == exit):
                break
            cell = self.grid[y][x]
            for wall, (dx, dy) in self.DIRECTIONS.items():
                nx = x + dx
                ny = y + dy
                if (self.is_valid_position(nx, ny)
                        and not (cell & wall)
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
        if entry == self.entry and exit == self.exit:
            self.solution = path
        return (path)

    def generate(self) -> None:
        """Reset the grid and generate a maze in the configured mode."""
        if (self.perfect is True):
            self.reset_grid()
            self.generate_perfect()
        else:
            self.reset_grid()
            self.generate_imperfect()

    def __destroy_dead_ends(self) -> None:
        """Open dead-ends (cells with 3 closed walls)."""
        walls = list(self.DIRECTIONS)

        for y in range(self.height):
            for x in range(self.width):
                if self.grid[y][x].bit_count() != 3:
                    continue

                self.rng.shuffle(walls)
                for wall in walls:
                    if self.remove_wall(x, y, wall):
                        break

    def __break_wall_sequence(
        self,
        cells: list[tuple[int, int]],
        wall: int,
        max_run: int,
    ) -> None:
        """Break sequences of `max_run` consecutive cells sharing `wall`."""
        streak: list[tuple[int, int]] = []

        for x, y in cells:
            if not (self.grid[y][x] & wall):
                streak.clear()
                continue

            streak.append((x, y))
            if len(streak) < max_run:
                continue

            chosen = self.rng.choice(streak)
            chosen_x, chosen_y = chosen
            self.remove_wall(chosen_x, chosen_y, wall)

            chosen_index = streak.index(chosen)
            streak = streak[chosen_index + 1:]

    def __break_long_walls(self, max_run: int = 3) -> None:
        """Break long horizontal and vertical walls across the maze."""
        for y in range(self.height - 1):
            row = [(x, y) for x in range(self.width)]
            self.__break_wall_sequence(row, self.SOUTH, max_run)

        for x in range(self.width - 1):
            col = [(x, y) for y in range(self.height)]
            self.__break_wall_sequence(col, self.EAST, max_run)

    def __reachable_cells(
        self, start: tuple[int, int]
    ) -> set[tuple[int, int]]:
        """Return all cells reachable from start through open passages."""
        visited: set[tuple[int, int]] = {start}
        queue: deque[tuple[int, int]] = deque([start])

        while queue:
            x, y = queue.popleft()
            cell = self.grid[y][x]
            for wall, (dx, dy) in self.DIRECTIONS.items():
                if cell & wall:
                    continue
                neighbor = (x + dx, y + dy)
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        return visited

    def __path_edges(self, path: list[str]) -> list[tuple[int, int, int]]:
        """Convert a direction path from entry into (x, y, wall) edges."""
        edges: list[tuple[int, int, int]] = []
        x, y = self.entry

        for step in path:
            wall = self.LETTER_TO_WALL[step]
            edges.append((x, y, wall))
            dx, dy = self.DIRECTIONS[wall]
            x += dx
            y += dy

        return edges

    def __open_frontier_wall(
        self, island: set[tuple[int, int]]
    ) -> bool:
        """Open one valid closed wall separating the island from outside."""
        frontier: list[tuple[int, int, int]] = []

        for x, y in sorted(island):
            cell = self.grid[y][x]
            for wall, (dx, dy) in self.DIRECTIONS.items():
                neighbor = (x + dx, y + dy)
                if (cell & wall) and neighbor not in island:
                    frontier.append((x, y, wall))

        self.rng.shuffle(frontier)
        for x, y, wall in frontier:
            if self.remove_wall(x, y, wall):
                return True
        return False

    def __ensure_two_routes(self) -> None:
        """Ensure at least two independent routes from entry to exit."""
        while True:
            first_path = self.solve(self.entry, self.exit)
            if not first_path:
                return

            # Temporarily block path 1 to test if another route exists.
            grid_backup = [row.copy() for row in self.grid]
            for x, y, wall in self.__path_edges(first_path):
                self.__add_wall(x, y, wall)

            second_path = self.solve(self.entry, self.exit)
            if second_path:
                self.grid = grid_backup
                self.solution = first_path
                return

            # Restore grid and open one wall on the trapped island's frontier.
            island = self.__reachable_cells(self.entry)
            self.grid = grid_backup
            self.solution = []

            if not self.__open_frontier_wall(island):
                return

    def __is_open_3x3(self, center_x: int, center_y: int) -> bool:
        """Return True if the 3x3 block around the center has no walls."""
        start_x, end_x = center_x - 1, center_x + 1
        start_y, end_y = center_y - 1, center_y + 1

        for y in range(start_y, end_y + 1):
            for x in range(start_x, end_x + 1):
                if x < end_x and (self.grid[y][x] & self.EAST):
                    return False
                if y < end_y and (self.grid[y][x] & self.SOUTH):
                    return False
        return True

    def __fix_open_3x3(self) -> None:
        """Close one random wall in the center of any open 3x3 area."""
        walls = tuple(self.DIRECTIONS)

        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.grid[y][x] == 0 and self.__is_open_3x3(x, y):
                    self.__add_wall(x, y, self.rng.choice(walls))

    def generate_imperfect(self) -> None:
        """Generate an imperfect Pac-Man-like maze."""
        self.generate_perfect()
        self.__destroy_dead_ends()
        self.__break_long_walls()
        self.__ensure_two_routes()
        self.__fix_open_3x3()
