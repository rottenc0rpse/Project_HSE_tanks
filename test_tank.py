"""проверяем движение танка и стрельбу. заодно тестируем бусты."""

import pygame
import pytest
from game_map import GameMap
from tank import (
    Bullet,
    Tank,
    apply_boost_to_tank,
    direction_vector,
    normalize_angle,
)


def test_normalize_angle_and_direction_vector():
    """проверяем углы и направление. отрицательную скорость не принимаем."""
    assert normalize_angle(370) == 10.0
    assert normalize_angle(-90) == 270.0
    dx, dy = direction_vector(0, 5.0)
    assert (dx, dy) == pytest.approx((5, 0))
    assert direction_vector(90, 5) == pytest.approx((0, 5))
    with pytest.raises(ValueError):
        direction_vector(0, -1.0)


def test_apply_boost_valid_and_invalid():
    """пробуем все три буста. godmode должен выдать ошибку."""
    tank = Tank(1, "Зелёный", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)
    assert apply_boost_to_tank(tank, "speed") == "speed"
    assert tank.speed_timer == 300
    assert apply_boost_to_tank(tank, "shield") == "shield"
    assert tank.has_shield is True
    assert apply_boost_to_tank(tank, "rapid") == "rapid"
    assert tank.rapid_timer == 300
    with pytest.raises(ValueError):
        apply_boost_to_tank(tank, "godmode")


def test_tank_init_move_collision_and_hit():
    """танк упирается в стену. щит спасает ровно один раз."""
    with pytest.raises(ValueError):
        Tank(0, "Зелёный", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)
    with pytest.raises(ValueError):
        Tank(1, "", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)

    gm = GameMap("Арена")
    tank = Tank(1, "Зелёный", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)
    tank.update({pygame.K_w: False, pygame.K_s: False}, gm, [])
    assert tank.angle > 0

    tank.angle, start_x = 0, tank.x
    tank.update({pygame.K_w: True, pygame.K_s: False}, gm, [])
    assert tank.x > start_x

    tank.x, tank.y, tank.angle = 55.0, 60.0, 180.0
    keys = {pygame.K_w: True, pygame.K_s: False}
    for _ in range(10):
        tank.update(keys, gm, [])
    assert tank.x >= 54.0

    tank.has_shield = True
    assert tank.hit() is True and tank.alive is True
    assert tank.hit() is False and tank.alive is False


def test_bullet_init_ricochet_and_brick_break():
    """кирпич ломается. от бетона пуля отскакивает."""
    with pytest.raises(ValueError):
        Bullet(100, 100, 0, owner_id=0)
    with pytest.raises(ValueError):
        Bullet(100, 100, 0, owner_id=1, bounces=-1)

    gm = GameMap("Арена")
    gm.grid[5][5] = "B"
    bullet = Bullet(190, 220, 0, owner_id=1)
    for _ in range(5):
        bullet.update(gm)
    assert gm.grid[5][5] == "."
    assert not bullet.alive and bullet.bounces == 3

    wall_bullet = Bullet(50, 100, 180, owner_id=1, bounces=3)
    for _ in range(4):
        wall_bullet.update(gm)
    assert wall_bullet.vx > 0 and wall_bullet.bounces == 2


def test_corner_and_last_bounce():
    """угол считаем за один отскок. на четвёртом ударе пуля пропадает."""
    gm = GameMap("Арена")
    bullet = Bullet(46, 46, 225, 1)
    bullet.update(gm)
    assert bullet.vx > 0 and bullet.vy > 0
    assert bullet.bounces == 2

    bullet = Bullet(60, 60, 0, 1)
    for remaining in (2, 1, 0):
        for _ in range(120):
            bullet.update(gm)
            if bullet.bounces == remaining:
                break
        assert bullet.alive and bullet.bounces == remaining
    for _ in range(120):
        bullet.update(gm)
    assert not bullet.alive


def test_shot_near_wall():
    """стреляем в упор. пуля не должна застрять в стене."""
    gm = GameMap("Арена")
    tank = Tank(1, "Зелёный", "tank_1", 55, 60, 180, pygame.K_w, pygame.K_s)
    bullets = []
    tank.update({pygame.K_w: True, pygame.K_s: True}, gm, bullets)
    bullet = bullets[0]
    bullet.update(gm)
    assert bullet.vx > 0 and bullet.bounces == 2
    bullet.update(gm)
    assert bullet.vx > 0 and bullet.bounces == 2


def test_boosts_in_mud():
    """оба буста должны работать до последнего кадра даже в грязи."""
    gm = GameMap("Арена")
    gm.grid[1][1] = "M"
    tank = Tank(1, "Зелёный", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)
    tank.speed_timer = tank.rapid_timer = 1
    tank.update({pygame.K_w: True, pygame.K_s: True}, gm, [])
    assert tank.x == pytest.approx(62.5)
    assert tank.cooldown == 12
    assert tank.speed_timer == tank.rapid_timer == 0
    assert tank.current_speed(gm) == pytest.approx(1.6)
