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


class GameMap:
    """Хранит сетку карты и рисует поле со стенами."""

    def __init__(self):
        self.grid = [list(r) for r in BASE_MAP]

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
