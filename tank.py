import math
import pygame

TANK_SIZE = 28
BASE_SPEED = 3.2
ROT_SPEED = 3.5


class Tank:
    def __init__(self, player_id, name, tex_key, x, y, angle, move_key, shoot_key=None):
        self.player_id = player_id
        self.name = name
        self.tex_key = tex_key
        self.x, self.y = float(x), float(y)
        self.angle = float(angle)
        self.move_key = move_key
        self.alive = True

    def get_rect(self):
        rect = pygame.Rect(0, 0, TANK_SIZE, TANK_SIZE)
        rect.center = int(self.x), int(self.y)
        return rect

    def move(self, game_map):
        walls = [block[0] for block in game_map.get_solid_blocks()] if game_map else []
        angle = math.radians(self.angle)
        old_x, old_y = self.x, self.y

        self.x += BASE_SPEED * math.cos(angle)
        if self.get_rect().collidelist(walls) != -1:
            self.x = old_x

        self.y += BASE_SPEED * math.sin(angle)
        if self.get_rect().collidelist(walls) != -1:
            self.y = old_y

    def update(self, keys, game_map=None, bullets=None):
        if keys[self.move_key]:
            self.move(game_map)
        else:
            self.angle = (self.angle + ROT_SPEED) % 360

    def draw(self, screen, textures):
        rotated = pygame.transform.rotate(textures[self.tex_key], -self.angle)
        screen.blit(rotated, rotated.get_rect(center=self.get_rect().center))
