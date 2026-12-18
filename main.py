import os
import pygame
from game_map import GameMap, MAP_NAMES, SPAWNS, WIDTH, HEIGHT
from tank import Tank

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")


def load_textures():
    """Загружает PNG-текстуры блоков и танков из папки assets."""
    names = ("wall", "brick", "mud", "tank_1", "tank_2", "tank_3")
    return {n: pygame.image.load(os.path.join(ASSETS_DIR, f"{n}.png")).convert_alpha() for n in names}


def create_tanks(num_players):
    """Создаёт 2 или 3 танка на спавнах со своими клавишами управления."""
    cfg = [
        (1, "Зелёный", "tank_1", SPAWNS[0], 0, pygame.K_w, pygame.K_s),
        (2, "Синий", "tank_2", SPAWNS[1], 180, pygame.K_UP, pygame.K_DOWN),
        (3, "Красный", "tank_3", SPAWNS[2], 135, pygame.K_i, pygame.K_k),
    ]
    return [Tank(p, n, t, xy[0], xy[1], a, mk, sk) for p, n, t, xy, a, mk, sk in cfg[:num_players]]


def draw_button(screen, font, rect, text, active=False):
    """Рисует кликабельную кнопку с подписью."""
    pygame.draw.rect(screen, (75, 155, 95) if active else (65, 72, 86), rect, border_radius=8)
    pygame.draw.rect(screen, (210, 215, 225), rect, 2, border_radius=8)
    lbl = font.render(text, True, (255, 255, 255))
    screen.blit(lbl, lbl.get_rect(center=rect.center))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Танчики — командный проект v1.0")
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("arial", 42, bold=True)
    font = pygame.font.SysFont("arial", 21, bold=True)
    small_font = pygame.font.SysFont("arial", 16)
    textures = load_textures()

    # Состояние игры ("menu", "play", "win") и выбранные настройки
    state, num_players, map_idx, tick = "menu", 2, 0, 0
    game_map, tanks, bullets, winner_text = GameMap(MAP_NAMES[0]), [], [], ""

    # Кнопки меню и экрана победы
    btn_2p, btn_3p = pygame.Rect(220, 185, 160, 48), pygame.Rect(420, 185, 160, 48)
    btn_map, btn_start = pygame.Rect(220, 260, 360, 48), pygame.Rect(280, 345, 240, 54)
    btn_again, btn_menu, btn_exit = pygame.Rect(190, 330, 130, 48), pygame.Rect(335, 330, 130, 48), pygame.Rect(480, 330, 130, 48)

    def start_round():
        nonlocal game_map, tanks, bullets, state, winner_text
        game_map, tanks, bullets, winner_text, state = GameMap(MAP_NAMES[map_idx]), create_tanks(num_players), [], "", "play"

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
                    if btn_2p.collidepoint(pos): num_players = 2
                    elif btn_3p.collidepoint(pos): num_players = 3
                    elif btn_map.collidepoint(pos): map_idx = (map_idx + 1) % len(MAP_NAMES)
                    elif btn_start.collidepoint(pos): start_round()
                elif state == "win":
                    if btn_again.collidepoint(pos): start_round()
                    elif btn_menu.collidepoint(pos): state = "menu"
                    elif btn_exit.collidepoint(pos): running = False

        if state == "menu":
            screen.fill((28, 32, 40))
            t = title_font.render("ТАНЧИКИ v1.0", True, (255, 220, 80))
            screen.blit(t, t.get_rect(center=(WIDTH // 2, 100)))
            draw_button(screen, font, btn_2p, "2 игрока", num_players == 2)
            draw_button(screen, font, btn_3p, "3 игрока", num_players == 3)
            draw_button(screen, font, btn_map, f"Карта: {MAP_NAMES[map_idx]}")
            draw_button(screen, font, btn_start, "ИГРАТЬ", True)
            tips = [
                "Игрок 1 (Зелёный): W — ехать, S — выстрел",
                "Игрок 2 (Синий): Вверх — ехать, Вниз — выстрел",
                "Игрок 3 (Красный): I — ехать, K — выстрел",
                "Бусты: Жёлтый = Скорость | Голубой = Щит | Фиолетовый = Скорострельность",
            ]
            for i, line in enumerate(tips):
                lbl = small_font.render(line, True, (195, 200, 210))
                screen.blit(lbl, lbl.get_rect(center=(WIDTH // 2, 455 + i * 24)))

        elif state == "play":
            keys = pygame.key.get_pressed()
            game_map.update()
            for tank in tanks:
                tank.update(keys, game_map, bullets)
            for bullet in bullets[:]:
                bullet.update(game_map)
                if not bullet.alive:
                    bullets.remove(bullet)
                    continue
                for tank in tanks:
                    if tank.alive and tank.player_id != bullet.owner_id and tank.get_rect().colliderect(bullet.get_rect()):
                        tank.hit()
                        bullets.remove(bullet)
                        break
            alive = [t for t in tanks if t.alive]
            if len(alive) <= 1:
                winner_text = f"Победил: {alive[0].name}!" if alive else "Ничья!"
                state = "win"
            game_map.draw(screen, textures, tick)
            for obj in tanks: obj.draw(screen, textures)
            for obj in bullets: obj.draw(screen)
            screen.blit(small_font.render("ESC — меню | Кирпич ломается пулей | Грязь замедляет", True, (235, 235, 235)), (14, 10))

        elif state == "win":
            game_map.draw(screen, textures, tick)
            for tank in tanks: tank.draw(screen, textures)
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 155))
            screen.blit(overlay, (0, 0))
            panel = pygame.Rect(165, 200, 470, 205)
            pygame.draw.rect(screen, (40, 46, 58), panel, border_radius=12)
            pygame.draw.rect(screen, (255, 220, 80), panel, 3, border_radius=12)
            w_lbl = title_font.render(winner_text, True, (255, 220, 80))
            screen.blit(w_lbl, w_lbl.get_rect(center=(WIDTH // 2, 265)))
            draw_button(screen, font, btn_again, "ЕЩЁ РАЗ", True)
            draw_button(screen, font, btn_menu, "В МЕНЮ")
            draw_button(screen, font, btn_exit, "ВЫХОД")

        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
