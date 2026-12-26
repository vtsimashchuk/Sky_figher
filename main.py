import random
import pygame

# ============================================================
#                         НАСТРОЙКИ
# ============================================================
SCREEN_WIDTH = 800          # ширина окна в пикселях
SCREEN_HEIGHT = 600         # высота окна в пикселях
FPS = 60                    # сколько кадров в секунду рисуем
CAPTION = "Space Invaders"  # заголовок окна

# Цвета в формате (R, G, B) — красный, зелёный, синий от 0 до 255
BLACK = (8, 8, 20)          # почти чёрный космос
WHITE = (235, 235, 235)     # белый для звёзд
GREEN = (60, 230, 90)       # цвет корабля игрока
CYAN = (80, 220, 240)       # цвет наших выстрелов

STAR_COUNT = 70             # сколько звёзд на фоне

PIXEL = 3                   # размер одного "пикселя" нашего пиксель-арта
PLAYER_SPEED = 6            # на сколько точек корабль сдвигается за кадр
PLAYER_COOLDOWN = 350       # пауза между выстрелами игрока, миллисекунды
BULLET_SPEED = 9            # скорость нашей пули (вверх)

# ============================================================
#                        ПИКСЕЛЬ-АРТ
# ============================================================
# Каждая картинка — это список строк. "X" = закрашенная точка, " " = пусто.
# Все строки одного рисунка обязаны быть одинаковой длины!
PLAYER_PATTERN = [
    "     X     ",
    "    XXX    ",
    "    XXX    ",
    " XXXXXXXXX ",
    "XXXXXXXXXXX",
    "XXXXXXXXXXX",
    "XXX XXX XXX",
]

# ============================================================
#                       ИНИЦИАЛИЗАЦИЯ
# ============================================================
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(CAPTION)
clock = pygame.time.Clock()

# ============================================================
#                          ГРАФИКА
# ============================================================
# Звёзды создаём один раз при запуске: список из кортежей (x, y, размер)
stars = []
for _ in range(STAR_COUNT):
    star_x = random.randint(0, SCREEN_WIDTH - 1)
    star_y = random.randint(0, SCREEN_HEIGHT - 1)
    star_size = random.choice([1, 1, 1, 2])   # маленьких звёзд больше
    stars.append((star_x, star_y, star_size))


def draw_stars(surface):
    """Рисует звёздное небо на переданной поверхности."""
    for x, y, size in stars:
        pygame.draw.rect(surface, WHITE, (x, y, size, size))


def make_sprite(pattern, color, scale=PIXEL):
    """Превращает список строк в картинку (Surface) нужного цвета."""
    height = len(pattern)              # сколько строк
    width = len(pattern[0])            # сколько символов в строке
    # SRCALPHA — поверхность с прозрачностью, фон останется виден
    surface = pygame.Surface((width * scale, height * scale), pygame.SRCALPHA)
    for row, line in enumerate(pattern):
        for col, symbol in enumerate(line):
            if symbol != " ":
                pygame.draw.rect(
                    surface, color,
                    (col * scale, row * scale, scale, scale)
                )
    return surface


# ============================================================
#                    ИГРОВЫЕ ОБЪЕКТЫ (КЛАССЫ)
# ============================================================
class Player(pygame.sprite.Sprite):
    """Корабль игрока."""

    def __init__(self, *groups):
        super().__init__(*groups)
        self.image = make_sprite(PLAYER_PATTERN, GREEN)
        self.rect = self.image.get_rect(
            midbottom=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30)
        )
        self.last_shot = 0                       # время последнего выстрела

    def update(self):
        keys = pygame.key.get_pressed()          # какие клавиши зажаты прямо сейчас
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += PLAYER_SPEED
        # не даём кораблю улететь за края экрана
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

    def shoot(self):
        """Стреляет, если после прошлого выстрела прошло достаточно времени."""
        now = pygame.time.get_ticks()            # миллисекунды с запуска игры
        if now - self.last_shot < PLAYER_COOLDOWN:
            return                               # ещё рано — выходим
        self.last_shot = now
        Bullet(self.rect.centerx, self.rect.top, -BULLET_SPEED, CYAN,
               all_sprites, player_bullets)


class Bullet(pygame.sprite.Sprite):
    """Пуля. Отрицательная скорость — летит вверх, положительная — вниз."""

    def __init__(self, x, y, speed, color, *groups):
        super().__init__(*groups)
        self.image = pygame.Surface((PIXEL, PIXEL * 4))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        # вылетела за экран — удаляем из всех групп
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()


# ============================================================
#                     СОЗДАНИЕ ОБЪЕКТОВ
# ============================================================
all_sprites = pygame.sprite.Group()      # всё, что мы обновляем и рисуем
player_bullets = pygame.sprite.Group()   # только наши пули
player = Player(all_sprites)             # корабль сразу попадает в группу

# ============================================================
#                        ИГРОВОЙ ЦИКЛ
# ============================================================
running = True
while running:
    # --- 1. Собираем события ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_SPACE:
                player.shoot()

    # --- 2. Обновляем логику ---
    all_sprites.update()

    # --- 3. Рисуем кадр ---
    screen.fill(BLACK)
    draw_stars(screen)
    all_sprites.draw(screen)
    pygame.display.flip()

    # --- 4. Ждём, чтобы получилось ровно FPS кадров в секунду ---
    clock.tick(FPS)

pygame.quit()