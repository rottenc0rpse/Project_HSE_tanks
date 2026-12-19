"""тут всё про танки и пули."""

import math

import pygame

TANK_SIZE = 28
BASE_SPEED = 3.2
BOOST_SPEED = 5.0
ROT_SPEED = 3.5
BULLET_SPEED = 7.0
VALID_BOOSTS = {"speed", "shield", "rapid"}


def _number(value):
    """отсекаем всё кроме конечных чисел.

    Args:
        value (float | str): число или строка с числом.

    Returns:
        float: число для расчётов.

    Raises:
        ValueError: значение не подходит для расчётов.
    """
    try:
        if isinstance(value, bool):
            raise TypeError
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("ожидалось число") from exc
    if not math.isfinite(number):
        raise ValueError("число должно быть конечным")
    return number


def normalize_angle(angle):
    """убираем лишние обороты. из 370 градусов получаем 10.

    Args:
        angle (float): направление в градусах.

    Returns:
        float: угол от 0 до 360 без верхней границы.

    Raises:
        ValueError: угол не является конечным числом.
    """
    return _number(angle) % 360.0


def direction_vector(angle, speed):
    """считаем сдвиг по x и y за кадр.

    Args:
        angle (float): направление в градусах.
        speed (float): сколько пикселей проходим за кадр.

    Returns:
        tuple[float, float]: сдвиг по x и по y.

    Raises:
        ValueError: скорость отрицательная или числа некорректны.
    """
    speed = _number(speed)
    if speed < 0:
        raise ValueError(f"Скорость не может быть отрицательной: {speed}")
    rad = math.radians(normalize_angle(angle))
    return math.cos(rad) * speed, math.sin(rad) * speed


def apply_boost_to_tank(tank, kind):
    """включаем подобранный буст.

    Args:
        tank (Tank): танк игрока.
        kind (str): speed или shield или rapid.

    Returns:
        str: название полученного буста.

    Raises:
        ValueError: такого буста нет.
    """
    if not isinstance(kind, str) or kind not in VALID_BOOSTS:
        raise ValueError(f"Неизвестный тип буста: {kind}")
    if kind == "speed":
        tank.speed_timer = 300
    elif kind == "shield":
        tank.has_shield = True
    elif kind == "rapid":
        tank.rapid_timer = 300
    return kind


class Bullet:
    """от бетона пуля отскакивает. кирпич разбивает.

    Attributes:
        x (float): координата центра по x.
        y (float): координата центра по y.
        vx (float): сдвиг по x за кадр.
        vy (float): сдвиг по y за кадр.
        owner_id (int): номер стрелка.
        bounces (int): сколько раз ещё можно отскочить.
        alive (bool): летит ли ещё пуля.
    """

    def __init__(self, x, y, angle, owner_id, bounces=3):
        """запоминаем стрелка и количество рикошетов.

        Args:
            x (float): координата центра по x.
            y (float): координата центра по y.
            angle (float): направление в градусах.
            owner_id (int): номер стрелка.
            bounces (int): сколько раз ещё можно отскочить.

        Raises:
            ValueError: неверные координаты или угол или номер стрелка
                или число рикошетов.
        """
        if type(bounces) is not int or bounces < 0:
            raise ValueError("нужно целое число рикошетов от нуля")
        if type(owner_id) is not int or owner_id <= 0:
            raise ValueError("ID владельца пули должен быть > 0")
        self.x, self.y = _number(x), _number(y)
        self.vx, self.vy = direction_vector(angle, BULLET_SPEED)
        self.owner_id = owner_id
        self.bounces = bounces
        self.alive = True

    def get_rect(self):
        """у пули хитбокс 8 на 8.

        Returns:
            pygame.Rect: границы пули.
        """
        return pygame.Rect(int(self.x) - 4, int(self.y) - 4, 8, 8)

    def _hit_wall(self, blocks, game_map):
        """при попадании убираем и кирпич и пулю.

        Args:
            blocks (list[tuple]): стены с типом и индексами клетки.
            game_map (GameMap): карта текущего раунда.

        Returns:
            bool: задела ли пуля стену или кирпич.
        """
        rect = self.get_rect()
        for b_rect, cell, row, col in blocks:
            if rect.colliderect(b_rect):
                if cell == "B":
                    game_map.destroy_brick(row, col)
                    self.alive = False
                return True
        return False

    def update(self, game_map):
        """в углу считаем удар о две стены за один отскок.

        Args:
            game_map (GameMap): карта текущего раунда.
        """
        if not self.alive:
            return
        blocks = game_map.get_solid_blocks()
        old_x, old_y = self.x, self.y
        self.x += self.vx
        hit_x = self._hit_wall(blocks, game_map)
        if not self.alive:
            return
        if hit_x:
            self.x = old_x

        self.y += self.vy
        hit_y = self._hit_wall(blocks, game_map)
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
        """рисуем пулю со светлой серединкой.

        Args:
            screen (pygame.Surface): куда рисуем.
        """
        if not self.alive:
            return
        pos = (int(self.x), int(self.y))
        pygame.draw.circle(screen, (255, 230, 90), pos, 5)
        pygame.draw.circle(screen, (255, 255, 255), pos, 2)


class Tank:
    """держим кнопку. танк едет. отпускаем. танк крутится.

    Attributes:
        player_id (int): номер игрока.
        name (str): имя игрока.
        tex_key (str): ключ текстуры танка.
        x (float): координата центра по x.
        y (float): координата центра по y.
        angle (float): направление в градусах.
        move_key (int): кнопка движения.
        shoot_key (int): кнопка выстрела.
        alive (bool): остался ли танк в игре.
        cooldown (int): сколько кадров ждать до выстрела.
        speed_timer (int): сколько кадров действует ускорение.
        rapid_timer (int): сколько кадров действует быстрая стрельба.
        has_shield (bool): есть ли защита от одного попадания.
    """

    def __init__(
        self, player_id, name, tex_key, x, y, angle, move_key, shoot_key
    ):
        """задаём стартовую позицию и кнопки управления.

        Args:
            player_id (int): номер игрока.
            name (str): имя игрока.
            tex_key (str): ключ текстуры танка.
            x (float): координата центра по x.
            y (float): координата центра по y.
            angle (float): направление в градусах.
            move_key (int): кнопка движения.
            shoot_key (int): кнопка выстрела.

        Raises:
            ValueError: неверный номер игрока или пустое имя.
                также проверяем координаты и угол.
        """
        if type(player_id) is not int or player_id <= 0:
            raise ValueError("ID игрока должен быть положительным")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Имя игрока не может быть пустым")
        self.player_id = player_id
        self.name = name
        self.tex_key = tex_key
        self.x, self.y = _number(x), _number(y)
        self.angle = normalize_angle(angle)
        self.move_key = move_key
        self.shoot_key = shoot_key
        self.alive = True
        self.cooldown = 0
        self.speed_timer = 0
        self.rapid_timer = 0
        self.has_shield = False

    def get_rect(self):
        """даже при повороте хитбокс танка остаётся 28 на 28.

        Returns:
            pygame.Rect: границы танка для проверки столкновений.
        """
        rect = pygame.Rect(0, 0, TANK_SIZE, TANK_SIZE)
        rect.center = int(self.x), int(self.y)
        return rect

    def current_speed(self, game_map):
        """в грязи едем вдвое медленнее даже с бустом.

        Args:
            game_map (GameMap): карта текущего раунда.

        Returns:
            float: скорость в пикселях за кадр.
        """
        speed = BOOST_SPEED if self.speed_timer > 0 else BASE_SPEED
        if game_map.is_in_mud(self.get_rect()):
            speed *= 0.5
        return speed

    def shoot(self, bullets, game_map=None):
        """у стены создаём пулю поближе к танку.

        Args:
            bullets (list[Bullet]): все пули в раунде.
            game_map (GameMap | None): карта для проверки стен.
                без карты стреляем прямо из дула.

        Returns:
            Bullet: новая пуля в списке раунда.
        """
        dx, dy = direction_vector(self.angle, 22)
        bullet = Bullet(self.x + dx, self.y + dy, self.angle, self.player_id)
        if game_map is not None:
            walls = [block[0] for block in game_map.get_solid_blocks()]
            if bullet.get_rect().collidelist(walls) != -1:
                dx, dy = direction_vector(self.angle, 10)
                bullet.x, bullet.y = self.x + dx, self.y + dy
        bullets.append(bullet)
        self.cooldown = 12 if self.rapid_timer > 0 else 28
        return bullet

    def hit(self):
        """щит спасает от одного попадания. без щита танк выбывает.

        Returns:
            bool: остался ли танк в игре после попадания.
        """
        if self.has_shield:
            self.has_shield = False
            return True
        self.alive = False
        return False

    def _move_with_collisions(self, game_map):
        """двигаемся по каждой оси отдельно. так можно ехать вдоль стены.

        Args:
            game_map (GameMap): карта текущего раунда.
        """
        speed = self.current_speed(game_map)
        dx, dy = direction_vector(self.angle, speed)
        walls = [block[0] for block in game_map.get_solid_blocks()]
        old_x, old_y = self.x, self.y

        self.x += dx
        if self.get_rect().collidelist(walls) != -1:
            self.x = old_x

        self.y += dy
        if self.get_rect().collidelist(walls) != -1:
            self.y = old_y

    def _collect_boosts(self, game_map):
        """подбираем бусты и убираем их с карты.

        Args:
            game_map (GameMap): карта текущего раунда.

        Raises:
            ValueError: у буста нет типа или тип неизвестен.
        """
        tank_rect = self.get_rect()
        for boost in game_map.boosts[:]:
            if not tank_rect.colliderect(boost["rect"]):
                continue
            try:
                apply_boost_to_tank(self, boost["kind"])
            except (KeyError, ValueError) as exc:
                raise ValueError("неверный тип буста на карте") from exc
            game_map.boosts.remove(boost)

    def update(self, keys, game_map, bullets):
        """сначала едем или крутимся. потом стреляем и подбираем бусты.

        Args:
            keys (Sequence[bool] | dict): какие кнопки нажаты.
            game_map (GameMap): карта текущего раунда.
            bullets (list[Bullet]): все пули в раунде.

        Raises:
            ValueError: не удалось прочитать кнопки или тип буста.
        """
        if not self.alive:
            return
        try:
            moving = keys[self.move_key]
            shooting = keys[self.shoot_key]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("не удалось прочитать кнопки танка") from exc

        self.cooldown = max(0, self.cooldown - 1)
        if moving:
            self._move_with_collisions(game_map)
        else:
            self.angle = normalize_angle(self.angle + ROT_SPEED)
        if shooting and self.cooldown == 0:
            self.shoot(bullets, game_map)

        self.speed_timer = max(0, self.speed_timer - 1)
        self.rapid_timer = max(0, self.rapid_timer - 1)
        self._collect_boosts(game_map)

    def draw(self, screen, textures):
        """рисуем танк со щитом. точки сверху показывают активные бусты.

        Args:
            screen (pygame.Surface): куда рисуем.
            textures (dict[str, pygame.Surface]): картинки танков.

        Raises:
            ValueError: нет картинки для этого танка.
        """
        if not self.alive:
            return
        try:
            texture = textures[self.tex_key]
        except KeyError as exc:
            raise ValueError(f"нет текстуры {self.tex_key}") from exc
        rotated = pygame.transform.rotate(texture, -self.angle)
        center = (int(self.x), int(self.y))
        screen.blit(rotated, rotated.get_rect(center=center))
        if self.has_shield:
            pygame.draw.circle(screen, (60, 220, 255), center, 22, 3)
        if self.speed_timer > 0:
            pos = (int(self.x) - 6, int(self.y) - 22)
            pygame.draw.circle(screen, (255, 220, 40), pos, 4)
        if self.rapid_timer > 0:
            pos = (int(self.x) + 6, int(self.y) - 22)
            pygame.draw.circle(screen, (200, 80, 255), pos, 4)
