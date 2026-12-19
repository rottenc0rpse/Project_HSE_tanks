"""Тесты для модуля запуска и логики раунда main.py (позитив + негатив)."""

import pytest
from game_map import GameMap
from main import (
    create_tanks,
    get_round_winner,
    load_textures,
    main,
    parse_args,
    process_bullets,
)
from tank import Bullet


def test_parse_args_default_and_custom():
    """Проверяем стандартные и пользовательские пути из аргументов CLI."""
    default_args = parse_args([])
    assert default_args.assets_dir == "assets"
    assert default_args.maps_dir == "maps"

    custom = parse_args(["--assets-dir", "my/assets", "--maps-dir", "my/maps"])
    assert custom.assets_dir == "my/assets"
    assert custom.maps_dir == "my/maps"


def test_create_tanks_valid_and_invalid_count():
    """Можно создать 2 или 3 танка, любое другое число кидает ValueError."""
    assert len(create_tanks(2)) == 2
    assert len(create_tanks(3)) == 3
    with pytest.raises(ValueError):
        create_tanks(1)
    with pytest.raises(ValueError):
        create_tanks(4)


def test_load_textures_ok_and_missing():
    """Загрузка всех текстур из assets и ошибки при битой/пустой папке."""
    textures = load_textures("assets")
    assert set(textures.keys()) == {
        "wall",
        "brick",
        "mud",
        "tank_1",
        "tank_2",
        "tank_3",
    }
    with pytest.raises(FileNotFoundError):
        load_textures("no_such_assets_dir")
    assert main(["--assets-dir", "no_such_assets_dir"]) == 1


def test_process_bullets_and_round_winner():
    """Проверяем попадание чужой пули, игнор своей и определение победителя."""
    gm = GameMap("Арена", maps_dir="maps")
    tanks = create_tanks(2)
    assert get_round_winner(tanks) is None

    own_bullet = Bullet(tanks[0].x, tanks[0].y, 0, owner_id=tanks[0].player_id)
    assert process_bullets([own_bullet], tanks, gm) == 0
    assert tanks[0].alive is True

    enemy_bullet = Bullet(
        tanks[1].x, tanks[1].y, 180, owner_id=tanks[0].player_id
    )
    assert process_bullets([enemy_bullet], tanks, gm) == 1
    assert tanks[1].alive is False
    assert get_round_winner(tanks) == "Победил: Зелёный!"

    tanks[0].alive = False
    assert get_round_winner(tanks) == "Ничья!"
