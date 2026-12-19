"""Модуль карты: загрузка уровней, генерация рандома, блоки и бусты."""

import math
from pathlib import Path
import random
import pygame

TILE = 40
COLS = 20
ROWS = 15
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE
VALID_CELLS = {".", "#", "B", "M"}

SPAWNS = [
    (60, 60),
    (WIDTH - 60, HEIGHT - 60),
    (WIDTH - 60, 60),
]

BOOST_COLORS = {
    "speed": (255, 220, 40),
    "shield": (60, 220, 255),
    "rapid": (200, 80, 255),
}

MAP_FILES = {
    "Арена": "arena.txt",
    "Лабиринт": "labyrinth.txt",
    "Крепость": "fortress.txt",
}
MAP_NAMES = ["Арена", "Лабиринт", "Крепость", "Рандом"]


def cell_to_rect(row, col):
    """Переводит индексы клетки сетки в прямоугольник в пикселях.

    Args:
        row (int): Номер строки (от 0 до ROWS - 1).
        col (int): Номер столбца (от 0 до COLS - 1).

    Returns:
        pygame.Rect: Прямоугольник клетки размером TILE x TILE.

    Raises:
        IndexError: Если row или col выходят за границы поля.
    """
    if not (0 <= row < ROWS and 0 <= col < COLS):
        raise IndexError(f"Клетка ({row}, {col}) вне поля {ROWS}x{COLS}")
    return pygame.Rect(col * TILE, row * TILE, TILE, TILE)


def validate_grid(grid):
    """Проверяет, что карта нужного размера, без левых символов и со спавнами.

    Args:
        grid (list[list[str]]): Двумерная сетка символов карты.

    Returns:
        bool: True, если сетка прошла все проверки.

    Raises:
        ValueError: Если неверный размер, лишний символ или занят спавн.
    """
    if len(grid) != ROWS:
        raise ValueError(f"Нужно {ROWS} строк, а пришло {len(grid)}")
    for r_idx, row in enumerate(grid):
        if len(row) != COLS:
            raise ValueError(f"В строке {r_idx} не {COLS} столбцов")
        for cell in row:
            if cell not in VALID_CELLS:
                raise ValueError(f"Неизвестный блок на карте: {cell!r}")
    for sx, sy in SPAWNS:
        r_idx = sy // TILE
        c_idx = sx // TILE
        if grid[r_idx][c_idx] != ".":
            raise ValueError(f"Точка спавна ({r_idx}, {c_idx}) занята")
    return True


def load_map_from_file(file_path):
    """Читает карту из текстового файла UTF-8 и проверяет её.

    Args:
        file_path (str | Path): Путь к файлу карты.

    Returns:
        list[list[str]]: Проверенная сетка 15x20 из символов.

    Raises:
        FileNotFoundError: Если файл карты не найден.
        ValueError: Если содержимое файла не подходит под формат карты.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Файл карты не найден: {path.as_posix()}")
    raw_text = path.read_text(encoding="utf-8")
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    grid = [list(line) for line in lines]
    validate_grid(grid)
    return grid


def is_spawn_zone(row, col):
    """Проверяет, попадает ли клетка в защитную зону 3x3 вокруг спавна.

    Args:
        row (int): Индекс строки.
        col (int): Индекс столбца.

    Returns:
        bool: True, если клетку нужно оставить пустой для старта танка.
    """
    top_left = row <= 2 and col <= 2
    bottom_right = row >= ROWS - 3 and col >= COLS - 3
    top_right = row <= 2 and col >= COLS - 3
    return top_left or bottom_right or top_right


def make_random_map(wall_chance=0.14, brick_chance=0.12, mud_chance=0.08):
    """Генерирует случайную карту 20x15 со стенами по краям и пустым спавном.

    Args:
        wall_chance (float): Вероятность появления бетонной стены.
        brick_chance (float): Вероятность появления кирпича.
        mud_chance (float): Вероятность появления грязи.

    Returns:
        list[list[str]]: Сгенерированная сетка карты.

    Raises:
        ValueError: Если вероятности отрицательные или в сумме >= 1.
    """
    total = wall_chance + brick_chance + mud_chance
    if wall_chance < 0 or brick_chance < 0 or mud_chance < 0 or total >= 1.0:
        raise ValueError("Шансы блоков должны быть >= 0 и в сумме < 1")
    grid = []
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            if r in (0, ROWS - 1) or c in (0, COLS - 1):
                row.append("#")
            elif is_spawn_zone(r, c):
                row.append(".")
            else:
                roll = random.random()
                if roll < wall_chance:
                    row.append("#")
                elif roll < wall_chance + brick_chance:
                    row.append("B")
                elif roll < total:
                    row.append("M")
                else:
                    row.append(".")
        grid.append(row)
    return grid


class GameMap:
    """Хранит сетку карты, твёрдые блоки и случайно появляющиеся бусты.

    Attributes:
        map_name (str): Название выбранной карты.
        maps_dir (Path): Папка с текстовыми файлами карт.
        grid (list[list[str]]): Двумерная сетка текущих блоков.
        boosts (list[dict]): Активные бусты на поле.
        boost_timer (int): Сколько кадров осталось до следующего спавна буста.
    """

    def __init__(self, map_name="Арена", maps_dir="maps"):
        """Создаёт карту из файла или генерирует случайную.

        Args:
            map_name (str): Имя карты из MAP_NAMES.
            maps_dir (str | Path): Путь к папке с файлами карт.

        Raises:
            ValueError: Если передано неизвестное название карты.
            FileNotFoundError: Если нет нужного файла карты в maps_dir.
        """
        if map_name not in MAP_NAMES:
            raise ValueError(f"Нет такой карты: {map_name}")
        self.map_name = map_name
        self.maps_dir = Path(maps_dir)
        if map_name == "Рандом":
            self.grid = make_random_map()
        else:
            file_path = self.maps_dir / MAP_FILES[map_name]
            self.grid = load_map_from_file(file_path)
        self.boosts = []
        self.boost_timer = 180

    def get_solid_blocks(self):
        """Собирает список всех непроходимых блоков (бетон и кирпич).

        Returns:
            list[tuple]: Кортежи (Rect, тип_блока, row, col) для коллизий.
        """
        blocks = []
        for r in range(ROWS):
            for c in range(COLS):
                cell = self.grid[r][c]
                if cell in ("#", "B"):
                    blocks.append((cell_to_rect(r, c), cell, r, c))
        return blocks

    def destroy_brick(self, row, col):
        """Ломает кирпичный блок в указанной клетке.

        Args:
            row (int): Номер строки.
            col (int): Номер столбца.

        Returns:
            bool: True, если там был кирпич и он сломался, иначе False.

        Raises:
            IndexError: Если координаты выходят за размеры сетки.
        """
        if not (0 <= row < ROWS and 0 <= col < COLS):
            raise IndexError(f"Нет клетки ({row}, {col}) на карте")
        if self.grid[row][col] == "B":
            self.grid[row][col] = "."
            return True
        return False

    def is_in_mud(self, rect):
        """Проверяет, стоит ли прямоугольник танка на клетке грязи.

        Args:
            rect (pygame.Rect): Хитбокс танка.

        Returns:
            bool: True, если танк касается хотя бы одного блока грязи.
        """
        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c] == "M":
                    if rect.colliderect(cell_to_rect(r, c)):
                        return True
        return False

    def get_empty_cells(self):
        """Находит все пустые внутренние клетки поля для спавна бустов.

        Returns:
            list[tuple[int, int]]: Список пар (row, col) с точками '.'.
        """
        empty = []
        for r in range(1, ROWS - 1):
            for c in range(1, COLS - 1):
                if self.grid[r][c] == ".":
                    empty.append((r, c))
        return empty

    def spawn_boost(self):
        """Ставит один случайный буст на свободную клетку карты.

        Returns:
            dict | None: Словарь созданного буста или None, если мест нет.
        """
        empty = self.get_empty_cells()
        if not empty or len(self.boosts) >= 3:
            return None
        row, col = random.choice(empty)
        center_x = col * TILE + TILE // 2
        center_y = row * TILE + TILE // 2
        kind = random.choice(list(BOOST_COLORS.keys()))
        boost = {
            "x": center_x,
            "y": center_y,
            "kind": kind,
            "rect": pygame.Rect(center_x - 14, center_y - 14, 28, 28),
        }
        self.boosts.append(boost)
        return boost

    def update(self):
        """Тикает таймер и раз в 6 секунд спавнит новый буст."""
        self.boost_timer -= 1
        if self.boost_timer <= 0:
            self.boost_timer = 360
            self.spawn_boost()

    def draw(self, screen, textures, tick):
        """Рисует фон, все блоки карты и пульсирующие бусты.

        Args:
            screen (pygame.Surface): Поверхность окна игры.
            textures (dict[str, pygame.Surface]): Загруженные спрайты.
            tick (int): Номер текущего кадра для анимации бустов.
        """
        screen.fill((36, 40, 48))
        tex_map = {
            "#": textures["wall"],
            "B": textures["brick"],
            "M": textures["mud"],
        }
        for r in range(ROWS):
            for c in range(COLS):
                cell = self.grid[r][c]
                if cell in tex_map:
                    screen.blit(tex_map[cell], (c * TILE, r * TILE))
        pulse = int(math.sin(tick * 0.12) * 3)
        for boost in self.boosts:
            color = BOOST_COLORS[boost["kind"]]
            pos = (boost["x"], boost["y"])
            pygame.draw.circle(screen, color, pos, 12 + pulse)
            pygame.draw.circle(screen, (255, 255, 255), pos, 6, 2)
