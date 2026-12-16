import pygame
from game_map import GameMap, ROWS, COLS
from tank import Tank


def test_map_grid_size():
    """Проверяем, что карта ровно 20x15 блоков."""
    gm = GameMap()
    assert len(gm.grid) == ROWS and all(len(r) == COLS for r in gm.grid)


def test_tank_rotates_and_moves():
    """Танк крутится сам и едет вперёд при нажатии W."""
    t = Tank(1, "Зелёный", "tank_1", 100, 100, 0, pygame.K_w)
    t.update({pygame.K_w: False})
    assert t.angle > 0
    t.angle, start_x = 0, t.x
    t.update({pygame.K_w: True})
    assert t.x > start_x
