"""Тесты для модуля карты game_map.py (позитивные и негативные кейсы)."""

import pytest
from game_map import (
    COLS,
    MAP_NAMES,
    ROWS,
    SPAWNS,
    TILE,
    GameMap,
    cell_to_rect,
    load_map_from_file,
    make_random_map,
    validate_grid,
)


def test_cell_to_rect_valid_and_out_of_bounds():
    """Проверяем перевод координат клетки в пиксели и выход за границы."""
    rect = cell_to_rect(2, 3)
    assert (rect.x, rect.y, rect.width, rect.height) == (120, 80, TILE, TILE)
    with pytest.raises(IndexError):
        cell_to_rect(-1, 0)
    with pytest.raises(IndexError):
        cell_to_rect(0, COLS)


def test_validate_grid_good_and_broken():
    """Проверяем валидную сетку и ошибки размера/символов/спавна."""
    good_grid = make_random_map()
    assert validate_grid(good_grid) is True

    with pytest.raises(ValueError):
        validate_grid([["." for _ in range(COLS)]])

    bad_symbol = make_random_map()
    bad_symbol[5][5] = "X"
    with pytest.raises(ValueError):
        validate_grid(bad_symbol)

    blocked_spawn = make_random_map()
    blocked_spawn[1][1] = "#"
    with pytest.raises(ValueError):
        validate_grid(blocked_spawn)


def test_make_random_map_ok_and_bad_chances():
    """Рандомная карта 15x20 со свободным спавном; плохие шансы -> ошибка."""
    grid = make_random_map()
    assert len(grid) == ROWS
    assert all(len(row) == COLS for row in grid)
    for sx, sy in SPAWNS:
        assert grid[sy // TILE][sx // TILE] == "."

    with pytest.raises(ValueError):
        make_random_map(wall_chance=-0.1)
    with pytest.raises(ValueError):
        make_random_map(wall_chance=0.6, brick_chance=0.5, mud_chance=0.1)


def test_load_map_and_game_map_methods():
    """Проверяем загрузку карт, слом кирпича и обработку неверного имени."""
    for name in MAP_NAMES:
        gm = GameMap(name, maps_dir="maps")
        assert len(gm.grid) == ROWS

    with pytest.raises(FileNotFoundError):
        load_map_from_file("maps/no_such_map.txt")
    with pytest.raises(ValueError):
        GameMap("Несуществующая", maps_dir="maps")

    gm = GameMap("Арена", maps_dir="maps")
    gm.grid[5][5] = "B"
    assert gm.destroy_brick(5, 5) is True
    assert gm.destroy_brick(5, 5) is False
    with pytest.raises(IndexError):
        gm.destroy_brick(99, 0)
