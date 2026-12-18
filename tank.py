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

    def hit_block(self, blocks, game_map):
        rect = self.get_rect()
        for wall, kind, row, col in blocks:
            if rect.colliderect(wall):
                if kind == "B":
                    game_map.destroy_brick(row, col)
                    self.alive = False
                return True
        return False

    def update(self, game_map):
        if not self.alive:
            return

        blocks = game_map.get_solid_blocks()
        old_x, old_y = self.x, self.y
        self.x += self.vx
        hit_x = self.hit_block(blocks, game_map)
        if not self.alive:
            return
        if hit_x:
            self.x = old_x

        self.y += self.vy
        hit_y = self.hit_block(blocks, game_map)
        if not self.alive:
            return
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
        self.speed_timer = 0
        self.rapid_timer = 0
        self.has_shield = False
        self.alive = True

    def get_rect(self):
        rect = pygame.Rect(0, 0, TANK_SIZE, TANK_SIZE)
        rect.center = int(self.x), int(self.y)
        return rect

    def move(self, game_map):
        walls = [block[0] for block in game_map.get_solid_blocks()] if game_map else []
        angle = math.radians(self.angle)
        old_x, old_y = self.x, self.y

        speed = 5 if self.speed_timer else BASE_SPEED
        if hasattr(game_map, "is_in_mud") and game_map.is_in_mud(self.get_rect()):
            speed *= 0.5
        self.x += speed * math.cos(angle)
        if self.get_rect().collidelist(walls) != -1:
            self.x = old_x

        self.y += speed * math.sin(angle)
        if self.get_rect().collidelist(walls) != -1:
            self.y = old_y

    def shoot(self, bullets):
        angle = math.radians(self.angle)
        x = self.x + 10 * math.cos(angle)
        y = self.y + 10 * math.sin(angle)
        bullets.append(Bullet(x, y, self.angle, self.player_id))
        self.cooldown = 12 if self.rapid_timer else 28

    def hit(self):
        if self.has_shield:
            self.has_shield = False
        else:
            self.alive = False

    def collect_boosts(self, game_map):
        rect = self.get_rect()
        for boost in game_map.boosts[:]:
            if "rect" not in boost or not rect.colliderect(boost["rect"]):
                continue
            if boost["kind"] == "speed":
                self.speed_timer = 300
            elif boost["kind"] == "rapid":
                self.rapid_timer = 300
            elif boost["kind"] == "shield":
                self.has_shield = True
            game_map.boosts.remove(boost)

    def update(self, keys, game_map=None, bullets=None):
        if not self.alive:
            return

        if keys[self.move_key]:
            self.move(game_map)
        else:
            self.angle = (self.angle + ROT_SPEED) % 360

        self.speed_timer = max(0, self.speed_timer - 1)
        self.cooldown = max(0, self.cooldown - 1)
        if bullets is not None and self.shoot_key is not None:
            if keys[self.shoot_key] and self.cooldown == 0:
                self.shoot(bullets)
        self.rapid_timer = max(0, self.rapid_timer - 1)
        if game_map:
            self.collect_boosts(game_map)

    def draw(self, screen, textures):
        if not self.alive:
            return
        rotated = pygame.transform.rotate(textures[self.tex_key], -self.angle)
        x, y = self.get_rect().center
        screen.blit(rotated, rotated.get_rect(center=(x, y)))
        if self.has_shield:
            pygame.draw.circle(screen, (60, 220, 255), (x, y), 22, 3)
        if self.speed_timer:
            pygame.draw.circle(screen, (255, 220, 40), (x - 6, y - 22), 4)
        if self.rapid_timer:
            pygame.draw.circle(screen, (200, 80, 255), (x + 6, y - 22), 4)
