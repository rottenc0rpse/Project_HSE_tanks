import math

import pygame


BASE_SPEED = 3.2  # Пикселей за кадр
ROT_SPEED = 3.5   # Градусов за кадр


class Tank:
    """Танк вращается на месте и едет прямо, пока зажата кнопка движения."""

    def __init__(self, player_id, name, tex_key, x, y, angle, move_key, shoot_key=None):
        self.player_id = player_id
        self.name = name
        self.tex_key = tex_key
        self.x = float(x)
        self.y = float(y)
        self.angle = float(angle)
        self.move_key = move_key
        self.alive = True

    def update(self, keys, game_map=None, bullets=None):
        if keys[self.move_key]:
            rad = math.radians(self.angle)
            self.x += math.cos(rad) * BASE_SPEED
            self.y += math.sin(rad) * BASE_SPEED
        else:
            self.angle = (self.angle + ROT_SPEED) % 360

    def draw(self, screen, textures):
        rotated = pygame.transform.rotate(textures[self.tex_key], -self.angle)
        center = (int(self.x), int(self.y))
        screen.blit(rotated, rotated.get_rect(center=center))
