import pygame
from game_map import GameMap, MAPS, MAP_NAMES, ROWS, COLS, SPAWNS
from tank import Tank, Bullet


def test_maps_size_and_spawns():
    """Все 3 карты и рандом имеют размер 20x15, а спавны всегда свободны."""
    assert len(MAPS) >= 3
    for name in MAP_NAMES:
        gm = GameMap(name)
        assert len(gm.grid) == ROWS and all(len(r) == COLS for r in gm.grid)
        for sx, sy in SPAWNS:
            assert gm.grid[sy // 40][sx // 40] == "."


def test_tank_rotation_move_and_collision():
    """Танк крутится без клавиши, едет по нажатию и не проходит сквозь стены."""
    gm = GameMap("Арена")
    t = Tank(1, "Зелёный", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)
    t.update({pygame.K_w: False, pygame.K_s: False}, gm, [])
    assert t.angle > 0
    t.angle, start_x = 0, t.x
    t.update({pygame.K_w: True, pygame.K_s: False}, gm, [])
    assert t.x > start_x
    t.x, t.y, t.angle = 55, 60, 180
    for _ in range(10):
        t.update({pygame.K_w: True, pygame.K_s: False}, gm, [])
    assert t.x >= 54


def test_bullet_brick_and_shield():
    """Пуля ломает кирпич, а щит спасает танк от одного попадания."""
    gm = GameMap("Арена")
    gm.grid[5][5] = "B"
    b = Bullet(190, 220, 0, owner_id=1)
    for _ in range(5):
        if b.alive:
            b.update(gm)
    assert gm.grid[5][5] == "."
    t = Tank(2, "Синий", "tank_2", 200, 200, 0, pygame.K_UP, pygame.K_DOWN)
    t.has_shield = True
    t.hit()
    assert t.alive and not t.has_shield
    t.hit()
    assert not t.alive
