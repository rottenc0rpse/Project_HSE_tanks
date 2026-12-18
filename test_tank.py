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


@pytest.fixture
def tank():
    """ставим танк в стартовую клетку.

    Returns:
        Tank: зелёный танк первого игрока.
    """
    return Tank(1, "Зелёный", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)


def test_normalize_angle_and_direction_vector():
    """проверяем углы и направление. отрицательную скорость не принимаем."""
    assert normalize_angle(370) == 10.0
    assert normalize_angle(-90) == 270.0
    dx, dy = direction_vector(0, 5.0)
    assert (dx, dy) == pytest.approx((5, 0))
    assert direction_vector(90, 5) == pytest.approx((0, 5))
    with pytest.raises(ValueError):
        direction_vector(0, -1.0)


def test_apply_boost_valid_and_invalid(tank):
    """пробуем все три буста. godmode должен выдать ошибку.

    Args:
        tank (Tank): танк со стартовыми настройками.
    """
    assert apply_boost_to_tank(tank, "speed") == "speed"
    assert tank.speed_timer == 300
    assert apply_boost_to_tank(tank, "shield") == "shield"
    assert tank.has_shield is True
    assert apply_boost_to_tank(tank, "rapid") == "rapid"
    assert tank.rapid_timer == 300
    with pytest.raises(ValueError):
        apply_boost_to_tank(tank, "godmode")


def test_tank_init_move_collision_and_hit(tank):
    """танк упирается в стену. щит спасает ровно один раз.

    Args:
        tank (Tank): танк со стартовыми настройками.
    """
    with pytest.raises(ValueError):
        Tank(0, "Зелёный", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)
    with pytest.raises(ValueError):
        Tank(1, "", "tank_1", 60, 60, 0, pygame.K_w, pygame.K_s)

    gm = GameMap("Арена")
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


def test_boosts_in_mud(tank):
    """оба буста должны работать до последнего кадра даже в грязи.

    Args:
        tank (Tank): танк со стартовыми настройками.
    """
    gm = GameMap("Арена")
    gm.grid[1][1] = "M"
    tank.speed_timer = tank.rapid_timer = 1
    tank.update({pygame.K_w: True, pygame.K_s: True}, gm, [])
    assert tank.x == pytest.approx(62.5)
    assert tank.cooldown == 12
    assert tank.speed_timer == tank.rapid_timer == 0
    assert tank.current_speed(gm) == pytest.approx(1.6)


@pytest.mark.parametrize(
    "value", [None, "abc", True, float("inf"), float("nan")]
)
def test_bad_numbers(value):
    """не даём сломанным координатам попасть в игру.

    Args:
        value (object): значение для проверки.
    """
    with pytest.raises(ValueError):
        normalize_angle(value)
    with pytest.raises(ValueError):
        direction_vector(0, value)
    with pytest.raises(ValueError):
        Bullet(value, 60, 0, 1)
    with pytest.raises(ValueError):
        Tank(1, "игрок", "tank_1", 60, value, 0, 0, 1)


def test_bad_player_and_bounces():
    """проверяем пустое имя и дробные номера и рикошеты."""
    with pytest.raises(ValueError):
        Tank(1, "  ", "tank_1", 60, 60, 0, 0, 1)
    with pytest.raises(ValueError):
        Tank(1.5, "игрок", "tank_1", 60, 60, 0, 0, 1)
    with pytest.raises(ValueError):
        Bullet(60, 60, 0, True)
    with pytest.raises(ValueError):
        Bullet(60, 60, 0, 1, bounces=0.5)


def test_missing_key(tank):
    """без кнопки выстрела не начинаем обновлять кадр.

    Args:
        tank (Tank): танк первого игрока.
    """
    tank.cooldown = 5
    with pytest.raises(ValueError, match="кнопки"):
        tank.update({pygame.K_w: True}, GameMap("Арена"), [])
    assert (tank.x, tank.y, tank.angle, tank.cooldown) == (60, 60, 0, 5)


def test_pickup(tank):
    """берём только ближайший буст. неизвестный буст не даёт бонус.

    Args:
        tank (Tank): танк рядом со щитом.
    """
    gm = GameMap("Арена")
    far = {"rect": pygame.Rect(300, 300, 20, 20), "kind": "speed"}
    gm.boosts = [far, {"rect": tank.get_rect(), "kind": "shield"}]
    keys = {pygame.K_w: False, pygame.K_s: False}
    tank.update(keys, gm, [])
    assert gm.boosts == [far]
    assert tank.has_shield and tank.speed_timer == 0

    bad = {"rect": tank.get_rect(), "kind": "godmode"}
    gm.boosts.append(bad)
    with pytest.raises(ValueError, match="тип буста"):
        tank.update(keys, gm, [])
    assert bad in gm.boosts and tank.rapid_timer == 0


def test_reload_and_death(tank):
    """не стреляем во время перезарядки и после попадания без щита.

    Args:
        tank (Tank): танк без щита.
    """
    gm = GameMap("Арена")
    bullets = []
    first = tank.shoot(bullets)
    assert first.owner_id == tank.player_id and bullets == [first]
    keys = {pygame.K_w: False, pygame.K_s: True}
    for _ in range(27):
        tank.update(keys, gm, bullets)
    assert len(bullets) == 1
    tank.update(keys, gm, bullets)
    assert len(bullets) == 2

    tank.hit()
    angle = tank.angle
    for _ in range(30):
        tank.update(keys, gm, bullets)
    assert len(bullets) == 2 and tank.angle == angle


def test_vertical_wall_and_brick(tank):
    """танк упирается в стену сверху. пуля ломает кирпич снизу.

    Args:
        tank (Tank): танк у верхней стены.
    """
    gm = GameMap("Арена")
    tank.angle = 270
    for _ in range(10):
        tank.update({pygame.K_w: True, pygame.K_s: False}, gm, [])
    assert tank.get_rect().top >= 40
    gm.grid[5][5] = "B"
    bullet = Bullet(220, 250, 270, 1)
    bullet.update(gm)
    assert not bullet.alive and gm.grid[5][5] == "."


def test_draw(tank):
    """проверяем отрисовку без окна и ошибку при потере текстуры.

    Args:
        tank (Tank): танк для отрисовки.
    """
    screen = pygame.Surface((120, 120), pygame.SRCALPHA)
    with pytest.raises(ValueError, match="текстуры"):
        tank.draw(screen, {})
    sprite = pygame.Surface((28, 28))
    sprite.fill("green")
    tank.has_shield = True
    tank.speed_timer = tank.rapid_timer = 5
    tank.draw(screen, {tank.tex_key: sprite})
    assert screen.get_at((60, 60)) == pygame.Color("green")
    assert screen.get_at((54, 38)).a and screen.get_at((66, 38)).a

    bullet = Bullet(20, 20, 0, 1)
    bullet.draw(screen)
    assert screen.get_at((20, 20)).a
    screen.fill((0, 0, 0, 0))
    tank.alive = bullet.alive = False
    tank.draw(screen, {})
    bullet.draw(screen)
    assert not screen.get_bounding_rect()
