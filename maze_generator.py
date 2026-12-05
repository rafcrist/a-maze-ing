import random
import sys
from collections import deque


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

    def __init__(self, width: int, height: int,
                 entry: tuple[int, int],
                 exit: tuple[int, int],
                 seed: int | None = None,
                 perfect: bool = False) -> None:
        """Initialize the maze with width, height, and all walls closed."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.rng = random.Random(seed)
        self.perfect = perfect

        self.reset_grid()

        self.pattern_cells = self.create_42_pattern()

    def reset_grid(self) -> None:
        """Reset all maze cells to closed walls."""
        self.grid: list[list[int]] = []
        for _ in range(self.height):
            line = [self.ALL_WALLS] * self.width
            self.grid.append(line)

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

    def remove_wall(self, x: int, y: int, wall: int) -> None:
        """Remove a shared wall while preserving borders and the 42 pattern."""
        if not self.is_valid_position(x, y) or wall not in self.DIRECTIONS:
            return
        dx, dy = self.DIRECTIONS[wall]
        nx, ny = x + dx, y + dy
        if not self.is_valid_position(nx, ny):
            return
        if (x, y) in self.pattern_cells or (nx, ny) in self.pattern_cells:
            return

        self.grid[y][x] &= ~wall
        self.grid[ny][nx] &= ~self.__opposite_wall(wall)

    def __add_wall(self, x: int, y: int, wall: int) -> None:
        """Add a wall to (x, y) and the opposite wall to its neighbor."""
        dx, dy = self.DIRECTIONS[wall]
        nx, ny = x + dx, y + dy
        self.grid[y][x] |= wall
        self.grid[ny][nx] |= self.__opposite_wall(wall)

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
        """Find a shortest path using breadth-first search and return NESW steps."""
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
        """abrir celulas com 3 paredes fechadas"""
        walls = [self.NORTH, self.SOUTH, self.WEST, self.EAST]
        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                if cell not in {0b0111, 0b1011, 0b1101, 0b1110}:
                    continue
                else:
                    self.remove_wall(x, y, self.rng.choice(walls))

    def __break_wall_sequence(
        self,
        cells: list[tuple[int, int]],
        wall: int,
        max_run: int,
    ) -> None:
        """quebrar paredes com posição igual em um vetor em uma sequencia > 3"""
        streak: list[tuple[int, int]] = []

        for x, y in cells:
            if not (self.grid[y][x] & wall):
                streak.clear()
                continue

            streak.append((x, y))
            if len(streak) < max_run:
                continue

            chosen = self.rng.choice(streak)
            self.remove_wall(chosen[0], chosen[1], wall)
            streak = streak[streak.index(chosen) + 1:]

    def __break_long_walls(self, max_run: int = 3) -> None:
        """chama '__break_wall_sequence()' para eixo x e y"""
        for y in range(self.height - 1):
            row = [(x, y) for x in range(self.width)]
            self.__break_wall_sequence(row, self.SOUTH, max_run)

        for x in range(self.width - 1):
            col = [(x, y) for y in range(self.height)]
            self.__break_wall_sequence(col, self.EAST, max_run)

    def __is_open_3x3(self, center_x: int, center_y: int) -> bool:
        """para uma coordenada verifica se esta em um grid com 3 celulas vazias"""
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
        """verifica se uma celula sem paredes esta no centro de 3x3 vazio e adiciona uma parede"""
        walls = tuple(self.DIRECTIONS)
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.grid[y][x] == 0 and self.__is_open_3x3(x, y):
                    self.__add_wall(x, y, self.rng.choice(walls))

    def generate_imperfect(self) -> None:
        """Generate a maze with loops and correct fully open 3x3 areas."""
        self.generate_perfect()
        self.__destroy_dead_ends()
        self.__break_long_walls()
        self.__fix_open_3x3()
