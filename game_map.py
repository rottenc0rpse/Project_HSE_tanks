import math
import random
import pygame

# Поле ровно 20x15 блоков по 40px = 800x600
TILE, COLS, ROWS = 40, 20, 15
WIDTH, HEIGHT = COLS * TILE, ROWS * TILE
SPAWNS = [(60, 60), (WIDTH - 60, HEIGHT - 60), (WIDTH - 60, 60)]
BOOST_COLORS = [(255, 220, 40), (60, 220, 255), (200, 80, 255)]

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
    """Хранит сетку карты, стены и случайно появляющиеся бусты (пока без эффектов)."""

    def __init__(self, map_name="Базовая"):
        self.grid = make_random_map() if map_name == "Рандом" else [list(r) for r in BASE_MAP]
        self.boosts = []
        self.boost_timer = 180

    def get_solid_blocks(self):
        return [
            (pygame.Rect(c * TILE, r * TILE, TILE, TILE), "#", r, c)
            for r in range(ROWS) for c in range(COLS) if self.grid[r][c] == "#"
        ]

    def update(self):
        """Раз в 6 секунд спавнит буст случайного цвета на пустой клетке."""
        self.boost_timer -= 1
        if self.boost_timer <= 0:
            self.boost_timer = 360
            empty = [(r, c) for r in range(1, ROWS - 1) for c in range(1, COLS - 1) if self.grid[r][c] == "."]
            if len(self.boosts) < 3 and empty:
                r, c = random.choice(empty)
                x, y = c * TILE + TILE // 2, r * TILE + TILE // 2
                self.boosts.append({"x": x, "y": y, "color": random.choice(BOOST_COLORS)})

    def draw(self, screen, textures, tick):
        """Рисует поле, стены и пульсирующие бусты."""
        screen.fill((36, 40, 48))
        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c] == "#":
                    screen.blit(textures["wall"], (c * TILE, r * TILE))
        pulse = int(math.sin(tick * 0.12) * 3)
        for b in self.boosts:
            pygame.draw.circle(screen, b["color"], (b["x"], b["y"]), 12 + pulse)
            pygame.draw.circle(screen, (255, 255, 255), (b["x"], b["y"]), 6, 2)
