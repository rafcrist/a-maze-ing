from dataclasses import dataclass
from typing import Literal

NORTH: int = 1      # 0001
EAST: int = 2       # 0010
SOUTH: int = 4      # 0100
WEST: int = 8       # 1000
ALL_WALLS: int = NORTH | EAST | SOUTH | WEST  # 1111 (15)

ColorName = Literal["red", "green", "blue", "purple", "yellow", "orange"]
RESET: str = "\033[0m"

COLORS: dict[ColorName, str] = {
    "red": "\033[91m",
    "green": "\033[92m",
    "blue": "\033[94m",
    "yellow": "\033[93m",
    "purple": "\033[95m",
    "orange": "\033[38;5;208m",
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


@dataclass
class MazeColors:
    """Agrupa todas as cores usadas na exibição do labirinto."""
    wall: ColorName | None = None
    closed: ColorName | None = "purple"
    entry: ColorName | None = "green"
    exit: ColorName | None = "red"
    path: ColorName | None = "blue"


def colorize(text: str, color: ColorName | None) -> str:
    """Aplica uma das cores permitidas ao texto."""
    if color is None:
        return text
    return f"{COLORS[color]}{text}{RESET}"


def has_wall(cell: int, direction: int) -> bool:
    """Verifica se uma celula possui parede na direção informada."""
    return (cell & direction) != 0


def paint_cell_border(grid: list[list[str]], row: int, col: int, colored_wall: str) -> None:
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


def mark_cell(grid: list[list[str]], position: tuple[int, int], color: ColorName | None) -> None:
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


def paint_closed_cells(build_grid_func):
    """Decorator que pinta as paredes das células totalmente fechadas."""
    def wrapper(maze: list[list[int]], colors: MazeColors) -> list[list[str]]:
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
    line_parts = []
    for cell in row:
        north_wall = wall_block if has_wall(cell, NORTH) else EMPTY
        line_parts.extend([wall_block, north_wall])
    line_parts.append(wall_block)
    return line_parts


def build_middle_section(row: list[int], wall_block: str = WALL) -> list[str]:
    """Constrói a parte central (paredes a OESTE e LESTE) de uma fileira."""
    line_parts = []
    for cell in row:
        west_wall = wall_block if has_wall(cell, WEST) else EMPTY
        line_parts.extend([west_wall, EMPTY])

    east_wall = wall_block if has_wall(row[-1], EAST) else EMPTY
    line_parts.append(east_wall)
    return line_parts


def build_bottom_border(last_row: list[int], wall_block: str = WALL) -> list[str]:
    """Constrói a borda inferior (paredes ao SUL) da última fileira."""
    line_parts = []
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
    grid = []

    for row in maze:
        grid.append(build_top_border(row, wall_block))
        grid.append(build_middle_section(row, wall_block))

    grid.append(build_bottom_border(maze[-1], wall_block))
    clean_isolated_corners(grid)
    return grid


def display_maze(
    maze: list[list[int]],
    entry: tuple[int, int],
    exit: tuple[int, int],
    colors: MazeColors | None = None,
    path: list[str] | None = None,
    display_path: bool = False,
) -> None:
    """Cria o grid, aplica as cores, marca entrada/saída e imprime no terminal."""
    if not maze or not maze[0]:
        return

    active_colors = colors or MazeColors()
    grid = build_grid(maze, active_colors)

    if display_path and path:
        mark_path(grid, entry, path, active_colors.path)

    mark_cell(grid, entry, active_colors.entry)
    mark_cell(grid, exit, active_colors.exit)

    for row in grid:
        print("".join(row))

class Menu:
    def __init__(self)
        self.colors 

    def show()
        
