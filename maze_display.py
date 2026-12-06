"""Terminal renderer and interactive menu for A-Maze-ing.

Each maze cell is drawn as a 2x2 block of characters: walls, the closed
cells of the 42 pattern, the entry, the exit and the optional shortest
path are painted with ANSI colours.
"""
import sys
from collections.abc import Callable
from typing import Literal

NORTH: int = 1      # 0001
EAST: int = 2       # 0010
SOUTH: int = 4      # 0100
WEST: int = 8       # 1000
ALL_WALLS: int = NORTH | EAST | SOUTH | WEST  # 1111 (15)

ColorName = Literal["red", "green", "blue", "purple", "white"]
RESET: str = "\033[0m"

COLORS: dict[ColorName, str] = {
    "red": "\033[91m",
    "green": "\033[92m",
    "blue": "\033[94m",
    "purple": "\033[95m",
    "white": "\033[97m",
}

WALL: str = "██"
EMPTY: str = "  "
POINT: str = "██"

PATH_STEPS: dict[str, tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}


class MazeColors:
    """Agrupa todas as cores usadas na exibição do labirinto."""

    def __init__(self) -> None:
        """Set the default colour scheme."""
        self.wall: ColorName | None = "white"
        self.closed: ColorName | None = "purple"
        self.entry: ColorName = "green"
        self.exit: ColorName = "red"
        self.path: ColorName | None = "blue"

    def rotate(self) -> None:
        """Switch to the next of the six wall/42/path colour schemes."""
        # 1 -> 2
        if (
            self.wall == "white"
            and self.closed == "purple"
            and self.path == "blue"
        ):
            self.wall = "white"
            self.closed = "blue"
            self.path = "purple"

        # 2 -> 3
        elif (
            self.wall == "white"
            and self.closed == "blue"
            and self.path == "purple"
        ):
            self.wall = "purple"
            self.closed = "white"
            self.path = "blue"

        # 3 -> 4
        elif (
            self.wall == "purple"
            and self.closed == "white"
            and self.path == "blue"
        ):
            self.wall = "purple"
            self.closed = "blue"
            self.path = "white"

        # 4 -> 5
        elif (
            self.wall == "purple"
            and self.closed == "blue"
            and self.path == "white"
        ):
            self.wall = "blue"
            self.closed = "white"
            self.path = "purple"

        # 5 -> 6
        elif (
            self.wall == "blue"
            and self.closed == "white"
            and self.path == "purple"
        ):
            self.wall = "blue"
            self.closed = "purple"
            self.path = "white"

        # 6 -> 1
        elif (
            self.wall == "blue"
            and self.closed == "purple"
            and self.path == "white"
        ):
            self.wall = "white"
            self.closed = "purple"
            self.path = "blue"


def colorize(text: str, color: ColorName | None) -> str:
    """Aplica uma das cores permitidas ao texto."""
    if color is None:
        return text
    return f"{COLORS[color]}{text}{RESET}"


def has_wall(cell: int, direction: int) -> bool:
    """Verifica se uma celula possui parede na direção informada."""
    return (cell & direction) != 0


def paint_cell_border(
    grid: list[list[str]], row: int, col: int, colored_wall: str
) -> None:
    """Pinta as paredes e os cantos ao redor de uma célula fechada."""
    top = row * 2
    middle = row * 2 + 1
    bottom = row * 2 + 2

    left = col * 2
    center = col * 2 + 1
    right = col * 2 + 2

    grid[top][left] = colored_wall
    grid[top][center] = colored_wall
    grid[top][right] = colored_wall

    grid[middle][left] = colored_wall
    grid[middle][right] = colored_wall

    grid[bottom][left] = colored_wall
    grid[bottom][center] = colored_wall
    grid[bottom][right] = colored_wall


def mark_cell(
    grid: list[list[str]],
    position: tuple[int, int],
    color: ColorName | None,
) -> None:
    """Coloca um ponto colorido no centro de uma célula específica."""
    col, row = position
    center_row = row * 2 + 1
    center_col = col * 2 + 1
    grid[center_row][center_col] = colorize(POINT, color)


def mark_path(
    grid: list[list[str]],
    entry: tuple[int, int],
    path: list[str],
    color: ColorName | None,
) -> None:
    """Desenha uma linha contínua do caminho a partir da entrada."""
    x, y = entry
    colored_point = colorize(POINT, color)

    for direction in path:
        dx, dy = PATH_STEPS[direction]
        mark_cell(grid, (x, y), color)
        grid[y * 2 + 1 + dy][x * 2 + 1 + dx] = colored_point
        x += dx
        y += dy

    mark_cell(grid, (x, y), color)


GridBuilder = Callable[[list[list[int]], MazeColors], list[list[str]]]


def paint_closed_cells(build_grid_func: GridBuilder) -> GridBuilder:
    """Decorator que pinta as paredes das células totalmente fechadas."""
    def wrapper(maze: list[list[int]], colors: MazeColors) -> list[list[str]]:
        """Build the grid, then paint the fully closed (42) cells."""
        grid = build_grid_func(maze, colors)
        colored_wall = colorize(WALL, colors.closed)

        for row_index, row in enumerate(maze):
            for col_index, cell in enumerate(row):
                if cell == ALL_WALLS:
                    paint_cell_border(grid, row_index, col_index, colored_wall)

        return grid
    return wrapper


def build_top_border(row: list[int], wall_block: str = WALL) -> list[str]:
    """Constrói a linha superior (paredes ao NORTE) de uma fileira."""
    line_parts: list[str] = []
    for cell in row:
        north_wall = wall_block if has_wall(cell, NORTH) else EMPTY
        line_parts.extend([wall_block, north_wall])
    line_parts.append(wall_block)
    return line_parts


def build_middle_section(row: list[int], wall_block: str = WALL) -> list[str]:
    """Constrói a parte central (paredes a OESTE e LESTE) de uma fileira."""
    line_parts: list[str] = []
    for cell in row:
        west_wall = wall_block if has_wall(cell, WEST) else EMPTY
        line_parts.extend([west_wall, EMPTY])

    east_wall = wall_block if has_wall(row[-1], EAST) else EMPTY
    line_parts.append(east_wall)
    return line_parts


def build_bottom_border(
    last_row: list[int], wall_block: str = WALL
) -> list[str]:
    """Constrói a borda inferior (paredes ao SUL) da última fileira."""
    line_parts: list[str] = []
    for cell in last_row:
        south_wall = wall_block if has_wall(cell, SOUTH) else EMPTY
        line_parts.extend([wall_block, south_wall])
    line_parts.append(wall_block)

    return line_parts


def clean_isolated_corners(grid: list[list[str]]) -> None:
    """Remove cantos sem nenhuma parede conectada."""
    rows = len(grid)
    cols = len(grid[0])
    for r in range(0, rows, 2):
        for c in range(0, cols, 2):
            has_up = r > 0 and grid[r - 1][c] != EMPTY
            has_down = r < rows - 1 and grid[r + 1][c] != EMPTY
            has_left = c > 0 and grid[r][c - 1] != EMPTY
            has_right = c < cols - 1 and grid[r][c + 1] != EMPTY

            if not (has_up or has_down or has_left or has_right):
                grid[r][c] = EMPTY


@paint_closed_cells
def build_grid(maze: list[list[int]], colors: MazeColors) -> list[list[str]]:
    """Monta o grid completo do labirinto antes de imprimir."""
    wall_block = colorize(WALL, colors.wall)
    grid: list[list[str]] = []

    for row in maze:
        grid.append(build_top_border(row, wall_block))
        grid.append(build_middle_section(row, wall_block))

    grid.append(build_bottom_border(maze[-1], wall_block))
    clean_isolated_corners(grid)
    return grid


RegenerateCallback = Callable[[], tuple[list[list[int]], list[str]]]


def clear_screen() -> None:
    """Limpa o terminal e posiciona o cursor no topo."""
    print("\033[2J\033[H", end="", flush=True)


def render_maze(
    maze: list[list[int]],
    entry: tuple[int, int],
    exit: tuple[int, int],
    colors: MazeColors,
    path: list[str] | None = None,
    show_path: bool = False,
) -> None:
    """Monta o grid colorido, marca caminho/entrada/saída e imprime."""
    grid = build_grid(maze, colors)
    if show_path and path:
        mark_path(grid, entry, path, colors.path)

    mark_cell(grid, entry, colors.entry)
    mark_cell(grid, exit, colors.exit)

    for row in grid:
        print("".join(row))


def print_menu() -> None:
    """Exibe as opções interativas do menu no terminal."""
    print("=== A-Maze-ing ===")
    print("1. Re-generate a new Maze")
    print("2. Show / Hide the shortest path")
    print("3. Rotate the wall colours")
    print("4. Quit")


def read_menu_choice() -> int | None:
    """Lê e valida uma opção entre 1 e 4."""
    while True:
        try:
            option = input("Choice? (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None

        if option in ("1", "2", "3", "4"):
            return int(option)
        print(f"Invalid option '{option}': choose a number from 1 to 4.")


def parse_options(
    value: int,
    maze: list[list[int]],
    path: list[str] | None,
    show_path: bool,
    colors: MazeColors,
    regenerate: RegenerateCallback | None = None,
) -> tuple[list[list[int]], list[str] | None, bool, bool]:
    """Processa a opção escolhida no menu e retorna o novo estado.

    Option 1 always regenerates, even when a SEED is configured: the
    generator keeps advancing the same random.Random instance.
    """
    if value == 1:
        if regenerate is not None:
            maze, path = regenerate()
        return maze, path, show_path, False

    if value == 2:
        return maze, path, not show_path, False

    if value == 3:
        colors.rotate()
        return maze, path, show_path, False

    return maze, path, show_path, True


def display_maze(
    maze: list[list[int]],
    entry: tuple[int, int],
    exit: tuple[int, int],
    path: list[str] | None = None,
    display_path: bool = False,
    regenerate: RegenerateCallback | None = None,
    warning: str | None = None,
) -> None:
    """Exibe o labirinto no terminal e executa o menu interativo."""
    if not maze or not maze[0]:
        return

    current_maze = maze
    current_path = path
    show_path = display_path
    active_colors = MazeColors()

    while True:
        render_maze(
            current_maze,
            entry,
            exit,
            active_colors,
            path=current_path,
            show_path=show_path,
        )
        print_menu()

        choice = read_menu_choice()
        if choice is None:
            break

        if choice != 4:
            clear_screen()
            if choice != 1 and warning:
                print(warning, file=sys.stderr, flush=True)

        current_maze, current_path, show_path, should_quit = parse_options(
            choice,
            current_maze,
            current_path,
            show_path,
            active_colors,
            regenerate=regenerate,
        )
        if should_quit:
            break
