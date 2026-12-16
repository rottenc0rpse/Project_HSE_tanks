import os
import pygame
from game_map import GameMap, SPAWNS, WIDTH, HEIGHT
from tank import Tank

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")


def load_textures():
    """Загружает базовые текстуры стены и первого танка."""
    names = ("wall", "tank_1")
    return {n: pygame.image.load(os.path.join(ASSETS_DIR, f"{n}.png")).convert_alpha() for n in names}


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Танчики v0.1")
    clock = pygame.time.Clock()
    textures = load_textures()
    game_map = GameMap()
    tank = Tank(1, "Зелёный", "tank_1", SPAWNS[0][0], SPAWNS[0][1], 0, pygame.K_w)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        tank.update(pygame.key.get_pressed())
        game_map.draw(screen, textures)
        tank.draw(screen, textures)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
