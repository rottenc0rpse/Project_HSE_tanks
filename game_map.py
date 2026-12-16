import random
import pygame

# Поле ровно 20x15 блоков по 40px = 800x600
TILE, COLS, ROWS = 40, 20, 15
WIDTH, HEIGHT = COLS * TILE, ROWS * TILE
SPAWNS = [(60, 60), (WIDTH - 60, HEIGHT - 60), (WIDTH - 60, 60)]

# Первая простая карта со стенами в фиксированных местах
BASE_MAP = [
    "####################", "#..................#", "#..................#",
    "#...#..........#...#", "#..................#", "#..................#",
    "#..#...#....#...#..#", "#..................#", "#..#...#....#...#..#",
    "#..................#", "#..................#", "#...#..........#...#",
    "#..................#", "#..................#", "####################",
]


MAP_NAMES = ["Базовая", "Рандом"]


def make_random_map():
    """Генерирует случайную карту 20x15, оставляя углы спавна пустыми."""
    grid = []
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            if r in (0, ROWS - 1) or c in (0, COLS - 1):
                row.append("#")
            elif (r <= 2 and c <= 2) or (r >= ROWS - 3 and c >= COLS - 3) or (r <= 2 and c >= COLS - 3):
                row.append(".")
            else:
                row.append("#" if random.random() < 0.16 else ".")
        grid.append(row)
    return grid


class GameMap:
    """Хранит сетку карты и рисует поле со стенами."""

    def __init__(self, map_name="Базовая"):
        self.grid = make_random_map() if map_name == "Рандом" else [list(r) for r in BASE_MAP]

    def get_solid_blocks(self):
        """Список прямоугольников всех стен на карте."""
        return [
            (pygame.Rect(c * TILE, r * TILE, TILE, TILE), "#", r, c)
            for r in range(ROWS) for c in range(COLS) if self.grid[r][c] == "#"
        ]

    def draw(self, screen, textures):
        """Рисует пустое поле и блоки стен."""
        screen.fill((36, 40, 48))
        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c] == "#":
                    screen.blit(textures["wall"], (c * TILE, r * TILE))
