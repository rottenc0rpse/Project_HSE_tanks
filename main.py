"""Точка входа игры «Танчики»: аргументы запуска, меню, цикл и победа."""

import argparse
from pathlib import Path
import sys
import pygame
from game_map import GameMap, MAP_NAMES, SPAWNS, WIDTH, HEIGHT
from tank import Tank

TEXTURE_NAMES = ("wall", "brick", "mud", "tank_1", "tank_2", "tank_3")


def parse_args(argv=None):
    """Разбирает пути к ресурсам, переданные пользователем при запуске.

    Args:
        argv (list[str] | None): Аргументы командной строки (или sys.argv).

    Returns:
        argparse.Namespace: Объект с полями assets_dir и maps_dir.
    """
    parser = argparse.ArgumentParser(description="Танчики — игра на 2-3 чел.")
    parser.add_argument(
        "--assets-dir",
        default="assets",
        help="Путь к папке с PNG-текстурами (по умолчанию assets)",
    )
    parser.add_argument(
        "--maps-dir",
        default="maps",
        help="Путь к папке с файлами карт (по умолчанию maps)",
    )
    return parser.parse_args(argv)


def load_textures(assets_dir="assets"):
    """Загружает все 6 PNG-текстур из указанной папки.

    Args:
        assets_dir (str | Path): Путь к папке с картинками.

    Returns:
        dict[str, pygame.Surface]: Словарь «имя спрайта -> поверхность».

    Raises:
        FileNotFoundError: Если нет папки ассетов или какого-то PNG-файла.
        RuntimeError: Если pygame не смог прочитать картинку.
    """
    base = Path(assets_dir)
    if not base.is_dir():
        raise FileNotFoundError(f"Папка текстур не найдена: {base.as_posix()}")
    textures = {}
    for name in TEXTURE_NAMES:
        img_path = base / f"{name}.png"
        if not img_path.is_file():
            raise FileNotFoundError(
                f"Не хватает текстуры: {img_path.as_posix()}"
            )
        try:
            surface = pygame.image.load(img_path.as_posix())
            if pygame.display.get_surface() is not None:
                surface = surface.convert_alpha()
            textures[name] = surface
        except pygame.error as exc:
            raise RuntimeError(
                f"Не удалось загрузить {img_path.as_posix()}: {exc}"
            ) from exc
    return textures


def create_tanks(num_players):
    """Создаёт 2 или 3 танка на стартовых точках с их клавишами.

    Args:
        num_players (int): Количество игроков (только 2 или 3).

    Returns:
        list[Tank]: Список созданных танков.

    Raises:
        ValueError: Если num_players не равен 2 и не равен 3.
    """
    if num_players not in (2, 3):
        raise ValueError(f"Игроков может быть 2 или 3, а не {num_players}")
    configs = [
        (1, "Зелёный", "tank_1", SPAWNS[0], 0, pygame.K_w, pygame.K_s),
        (2, "Синий", "tank_2", SPAWNS[1], 180, pygame.K_UP, pygame.K_DOWN),
        (3, "Красный", "tank_3", SPAWNS[2], 135, pygame.K_i, pygame.K_k),
    ]
    tanks = []
    for pid, name, tex, pos, ang, move_k, shoot_k in configs[:num_players]:
        tank = Tank(pid, name, tex, pos[0], pos[1], ang, move_k, shoot_k)
        tanks.append(tank)
    return tanks


def process_bullets(bullets, tanks, game_map):
    """Обновляет все пули и проверяет попадания по чужим танкам.

    Args:
        bullets (list[Bullet]): Текущий список пуль.
        tanks (list[Tank]): Список танков в раунде.
        game_map (GameMap): Карта раунда.

    Returns:
        int: Сколько попаданий по танкам произошло за этот кадр.
    """
    hits = 0
    for bullet in bullets[:]:
        bullet.update(game_map)
        if not bullet.alive:
            bullets.remove(bullet)
            continue
        b_rect = bullet.get_rect()
        for tank in tanks:
            if (
                tank.alive
                and tank.player_id != bullet.owner_id
                and tank.get_rect().colliderect(b_rect)
            ):
                tank.hit()
                bullets.remove(bullet)
                hits += 1
                break
    return hits


def get_round_winner(tanks):
    """Определяет, закончился ли раунд и кто победил.

    Args:
        tanks (list[Tank]): Список всех танков в раунде.

    Returns:
        str | None: Текст победителя/ничьей или None, если бой ещё идёт.
    """
    alive = [tank for tank in tanks if tank.alive]
    if len(alive) > 1:
        return None
    if len(alive) == 1:
        return f"Победил: {alive[0].name}!"
    return "Ничья!"


def draw_button(screen, font, rect, text, active=False):
    """Рисует скруглённую кнопку с подписью по центру.

    Args:
        screen (pygame.Surface): Поверхность окна.
        font (pygame.font.Font): Шрифт текста кнопки.
        rect (pygame.Rect): Положение и размер кнопки.
        text (str): Надпись на кнопке.
        active (bool): Если True, кнопка подсвечена зелёным.
    """
    fill_color = (75, 155, 95) if active else (65, 72, 86)
    pygame.draw.rect(screen, fill_color, rect, border_radius=8)
    pygame.draw.rect(screen, (210, 215, 225), rect, 2, border_radius=8)
    label = font.render(text, True, (255, 255, 255))
    screen.blit(label, label.get_rect(center=rect.center))


def draw_menu(screen, fonts, buttons, num_players, map_name):
    """Отрисовывает главное меню с выбором игроков, карты и подсказками.

    Args:
        screen (pygame.Surface): Окно игры.
        fonts (tuple): Тройка шрифтов (title_font, font, small_font).
        buttons (dict[str, pygame.Rect]): Прямоугольники кнопок меню.
        num_players (int): Выбранное число игроков (2 или 3).
        map_name (str): Выбранная карта.
    """
    title_font, font, small_font = fonts
    screen.fill((28, 32, 40))
    title = title_font.render("ТАНЧИКИ v2.0", True, (255, 220, 80))
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))
    draw_button(screen, font, buttons["2p"], "2 игрока", num_players == 2)
    draw_button(screen, font, buttons["3p"], "3 игрока", num_players == 3)
    draw_button(screen, font, buttons["map"], f"Карта: {map_name}")
    draw_button(screen, font, buttons["start"], "ИГРАТЬ", True)
    tips = [
        "Игрок 1 (Зелёный): W — ехать, S — выстрел",
        "Игрок 2 (Синий): Вверх — ехать, Вниз — выстрел",
        "Игрок 3 (Красный): I — ехать, K — выстрел",
        "Бусты: Жёлтый=Скорость | Голубой=Щит | Фиолетовый=Огонь",
    ]
    for idx, line in enumerate(tips):
        lbl = small_font.render(line, True, (195, 200, 210))
        screen.blit(lbl, lbl.get_rect(center=(WIDTH // 2, 455 + idx * 24)))


def draw_win_overlay(screen, fonts, buttons, winner_text):
    """Рисует полупрозрачную плашку с победителем поверх поля.

    Args:
        screen (pygame.Surface): Окно игры.
        fonts (tuple): Тройка шрифтов (title_font, font, small_font).
        buttons (dict[str, pygame.Rect]): Кнопки экрана победы.
        winner_text (str): Текст результата раунда.
    """
    title_font, font, _ = fonts
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 155))
    screen.blit(overlay, (0, 0))
    panel = pygame.Rect(165, 200, 470, 205)
    pygame.draw.rect(screen, (40, 46, 58), panel, border_radius=12)
    pygame.draw.rect(screen, (255, 220, 80), panel, 3, border_radius=12)
    lbl = title_font.render(winner_text, True, (255, 220, 80))
    screen.blit(lbl, lbl.get_rect(center=(WIDTH // 2, 265)))
    draw_button(screen, font, buttons["again"], "ЕЩЁ РАЗ", True)
    draw_button(screen, font, buttons["menu"], "В МЕНЮ")
    draw_button(screen, font, buttons["exit"], "ВЫХОД")


def run_game(assets_dir="assets", maps_dir="maps"):
    """Запускает главный цикл игры с обработкой ошибок ресурсов.

    Args:
        assets_dir (str | Path): Путь к папке текстур.
        maps_dir (str | Path): Путь к папке с файлами карт.
    """
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Танчики — командный проект v2.0")
    clock = pygame.time.Clock()
    fonts = (
        pygame.font.SysFont("arial", 42, bold=True),
        pygame.font.SysFont("arial", 21, bold=True),
        pygame.font.SysFont("arial", 16),
    )
    textures = load_textures(assets_dir)

    state = "menu"
    num_players = 2
    map_idx = 0
    tick = 0
    game_map = GameMap(MAP_NAMES[0], maps_dir)
    tanks = []
    bullets = []
    winner_text = ""

    buttons = {
        "2p": pygame.Rect(220, 185, 160, 48),
        "3p": pygame.Rect(420, 185, 160, 48),
        "map": pygame.Rect(220, 260, 360, 48),
        "start": pygame.Rect(280, 345, 240, 54),
        "again": pygame.Rect(190, 330, 130, 48),
        "menu": pygame.Rect(335, 330, 130, 48),
        "exit": pygame.Rect(480, 330, 130, 48),
    }

    def start_round():
        """Сбрасывает карту, танков и пули и запускает новый раунд."""
        nonlocal game_map, tanks, bullets, state, winner_text
        game_map = GameMap(MAP_NAMES[map_idx], maps_dir)
        tanks = create_tanks(num_players)
        bullets = []
        winner_text = ""
        state = "play"

    running = True
    while running:
        tick += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                state = "menu"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if state == "menu":
                    if buttons["2p"].collidepoint(pos):
                        num_players = 2
                    elif buttons["3p"].collidepoint(pos):
                        num_players = 3
                    elif buttons["map"].collidepoint(pos):
                        map_idx = (map_idx + 1) % len(MAP_NAMES)
                    elif buttons["start"].collidepoint(pos):
                        start_round()
                elif state == "win":
                    if buttons["again"].collidepoint(pos):
                        start_round()
                    elif buttons["menu"].collidepoint(pos):
                        state = "menu"
                    elif buttons["exit"].collidepoint(pos):
                        running = False

        if state == "menu":
            draw_menu(screen, fonts, buttons, num_players, MAP_NAMES[map_idx])
        elif state == "play":
            keys = pygame.key.get_pressed()
            game_map.update()
            for tank in tanks:
                tank.update(keys, game_map, bullets)
            process_bullets(bullets, tanks, game_map)
            result = get_round_winner(tanks)
            if result is not None:
                winner_text = result
                state = "win"
            game_map.draw(screen, textures, tick)
            for tank in tanks:
                tank.draw(screen, textures)
            for bullet in bullets:
                bullet.draw(screen)
            hud = fonts[2].render(
                "ESC — меню | Кирпич ломается пулей | Грязь замедляет",
                True,
                (235, 235, 235),
            )
            screen.blit(hud, (14, 10))
        elif state == "win":
            game_map.draw(screen, textures, tick)
            for tank in tanks:
                tank.draw(screen, textures)
            draw_win_overlay(screen, fonts, buttons, winner_text)

        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


def main(argv=None):
    """Запускает игру из консоли и перехватывает все ошибки запуска.

    Args:
        argv (list[str] | None): Необязательный список аргументов CLI.

    Returns:
        int: Код возврата (0 — успех, 1 — ошибка запуска).
    """
    args = parse_args(argv)
    try:
        run_game(assets_dir=args.assets_dir, maps_dir=args.maps_dir)
    except (FileNotFoundError, ValueError, RuntimeError, pygame.error) as exc:
        pygame.quit()
        print(f"Ошибка запуска игры: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
