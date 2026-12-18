import math
import random
import pygame

TILE, COLS, ROWS = 40, 20, 15
WIDTH, HEIGHT = COLS * TILE, ROWS * TILE
SPAWNS = [(60, 60), (WIDTH - 60, HEIGHT - 60), (WIDTH - 60, 60)]

BOOST_COLORS = {"speed": (255, 220, 40), "shield": (60, 220, 255), "rapid": (200, 80, 255)}

MAPS = {
    "Арена": [
        "####################", "#..................#", "#....BB......BB....#",
        "#...#..........#...#", "#........MM........#", "#..B....MMMM....B..#",
        "#..#...#....#...#..#", "#......B....B......#", "#..#...#....#...#..#",
        "#..B....MMMM....B..#", "#........MM........#", "#...#..........#...#",
        "#....BB......BB....#", "#..................#", "####################",
    ],
    "Лабиринт": [
        "####################", "#....#........#....#", "#....B........B....#",
        "#..####..MM..####..#", "#........MM........#", "#..BB..#....#..BB..#",
        "#......#....#......#", "#..##..B....B..##..#", "#......#....#......#",
        "#..BB..#....#..BB..#", "#........MM........#", "#..####..MM..####..#",
        "#....B........B....#", "#....#........#....#", "####################",
    ],
    "Крепость": [
        "####################", "#..................#", "#......MMMMMM......#",
        "#....#BBBBBBBB#....#", "#....B........B....#", "#..M.B..#..#..B.M..#",
        "#..M....#..#....M..#", "#..M....B..B....M..#", "#..M....#..#....M..#",
        "#..M.B..#..#..B.M..#", "#....B........B....#", "#....#BBBBBBBB#....#",
        "#......MMMMMM......#", "#..................#", "####################",
    ],
}
MAP_NAMES = ["Арена", "Лабиринт", "Крепость", "Рандом"]


def make_random_map():
    grid = []
    for r in range(ROWS):
        row = []
        for c in range(COLS):
            if r in (0, ROWS - 1) or c in (0, COLS - 1):
                row.append("#")
            elif (r <= 2 and c <= 2) or (r >= ROWS - 3 and c >= COLS - 3) or (r <= 2 and c >= COLS - 3):
                row.append(".")
            else:
                x = random.random()
                row.append("#" if x < 0.14 else "B" if x < 0.26 else "M" if x < 0.34 else ".")
        grid.append(row)
    return grid


class GameMap:

    def __init__(self, map_name="Арена"):
        self.grid = make_random_map() if map_name not in MAPS else [list(r) for r in MAPS[map_name]]
        self.boosts = []
        self.boost_timer = 180

    def get_solid_blocks(self):
        return [
            (pygame.Rect(c * TILE, r * TILE, TILE, TILE), self.grid[r][c], r, c)
            for r in range(ROWS) for c in range(COLS) if self.grid[r][c] in ("#", "B")
        ]

    def destroy_brick(self, r, c):
        if self.grid[r][c] == "B":
            self.grid[r][c] = "."

    def is_in_mud(self, rect):
        return any(
            rect.colliderect(pygame.Rect(c * TILE, r * TILE, TILE, TILE))
            for r in range(ROWS) for c in range(COLS) if self.grid[r][c] == "M"
        )

    def update(self):
        self.boost_timer -= 1
        if self.boost_timer <= 0:
            self.boost_timer = 360
            empty = [(r, c) for r in range(1, ROWS - 1) for c in range(1, COLS - 1) if self.grid[r][c] == "."]
            if len(self.boosts) < 3 and empty:
                r, c = random.choice(empty)
                x, y = c * TILE + TILE // 2, r * TILE + TILE // 2
                self.boosts.append({"x": x, "y": y, "kind": random.choice(list(BOOST_COLORS)), "rect": pygame.Rect(x - 14, y - 14, 28, 28)})

    def draw(self, screen, textures, tick):
        screen.fill((36, 40, 48))
        tex_map = {"#": textures["wall"], "B": textures["brick"], "M": textures["mud"]}
        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c] in tex_map:
                    screen.blit(tex_map[self.grid[r][c]], (c * TILE, r * TILE))
        pulse = int(math.sin(tick * 0.12) * 3)
        for b in self.boosts:
            pygame.draw.circle(screen, BOOST_COLORS[b["kind"]], (b["x"], b["y"]), 12 + pulse)
            pygame.draw.circle(screen, (255, 255, 255), (b["x"], b["y"]), 6, 2)
