import math
import pygame

TANK_SIZE = 28
BASE_SPEED = 3.2
ROT_SPEED = 3.5
BULLET_SPEED = 7


class Bullet:
    def __init__(self, x, y, angle, owner_id):
        self.x, self.y = x, y
        self.owner_id = owner_id
        angle = math.radians(angle)
        self.vx = BULLET_SPEED * math.cos(angle)
        self.vy = BULLET_SPEED * math.sin(angle)
        self.bounces = 3
        self.alive = True

    def get_rect(self):
        return pygame.Rect(int(self.x) - 4, int(self.y) - 4, 8, 8)

    def update(self, game_map):
        if not self.alive:
            return

        walls = [block[0] for block in game_map.get_solid_blocks()]
        old_x, old_y = self.x, self.y
        self.x += self.vx
        hit_x = self.get_rect().collidelist(walls) != -1
        if hit_x:
            self.x = old_x

        self.y += self.vy
        hit_y = self.get_rect().collidelist(walls) != -1
        if hit_y:
            self.y = old_y

        if hit_x or hit_y:
            if self.bounces == 0:
                self.alive = False
                return
            self.bounces -= 1
            if hit_x:
                self.vx = -self.vx
            if hit_y:
                self.vy = -self.vy

    def draw(self, screen):
        center = self.get_rect().center
        pygame.draw.circle(screen, (255, 230, 90), center, 5)
        pygame.draw.circle(screen, (255, 255, 255), center, 2)


class Tank:
    def __init__(self, player_id, name, tex_key, x, y, angle, move_key, shoot_key=None):
        self.player_id = player_id
        self.name = name
        self.tex_key = tex_key
        self.x, self.y = float(x), float(y)
        self.angle = float(angle)
        self.move_key = move_key
        self.shoot_key = shoot_key
        self.cooldown = 0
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

    def shoot(self, bullets):
        angle = math.radians(self.angle)
        x = self.x + 10 * math.cos(angle)
        y = self.y + 10 * math.sin(angle)
        bullets.append(Bullet(x, y, self.angle, self.player_id))
        self.cooldown = 28

    def hit(self):
        self.alive = False

    def update(self, keys, game_map=None, bullets=None):
        if not self.alive:
            return

        if keys[self.move_key]:
            self.move(game_map)
        else:
            self.angle = (self.angle + ROT_SPEED) % 360

        if self.cooldown > 0:
            self.cooldown -= 1
        if bullets is not None and self.shoot_key is not None:
            if keys[self.shoot_key] and self.cooldown == 0:
                self.shoot(bullets)

    def draw(self, screen, textures):
        if not self.alive:
            return
        rotated = pygame.transform.rotate(textures[self.tex_key], -self.angle)
        screen.blit(rotated, rotated.get_rect(center=self.get_rect().center))
