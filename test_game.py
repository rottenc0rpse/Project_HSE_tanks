import pygame
from game_map import GameMap, MAP_NAMES, ROWS, COLS, SPAWNS
from tank import Tank


def test_maps_and_spawns():
    for name in MAP_NAMES:
        gm = GameMap(name)
        assert len(gm.grid) == ROWS and all(len(r) == COLS for r in gm.grid)
        for sx, sy in SPAWNS:
            assert gm.grid[sy // 40][sx // 40] == "."


def test_tank_collision_and_death():
    gm = GameMap("Базовая")
    t = Tank(1, "Зелёный", "tank_1", 55, 60, 180, pygame.K_w, pygame.K_s)
    for _ in range(10):
        t.update({pygame.K_w: True, pygame.K_s: False}, gm, [])
    assert t.x >= 54
    t.hit()
    assert not t.alive
