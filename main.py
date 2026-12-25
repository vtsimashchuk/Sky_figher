import random
import pygame

#Настройки
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
CAPTION = 'Space Invaders'

BLACK = (8, 8, 20)
WHITE = (235, 235, 235)
GREEN = (60, 230, 90)       # цвет корабля игрока

STAR_COUNT = 70             # сколько звёзд на фоне

PIXEL = 3                   # размер одного "пикселя" нашего пиксель-арта
PLAYER_SPEED = 6            # на сколько точек корабль сдвигается за кадр

PLAYER_PATTERN = [
    "     X     ",
    "    XXX    ",
    "    XXX    ",
    " XXXXXXXXX ",
    "XXXXXXXXXXX",
    "XXXXXXXXXXX",
    "XXX XXX XXX",
]

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(CAPTION)
clock = pygame.time.Clock()

stars = []
for _ in range(STAR_COUNT):
    star_x = random.randint(0, SCREEN_WIDTH-1)
    star_y = random.randint(0, SCREEN_HEIGHT-1)
    star_size = random.choice([1, 1, 1, 2, 2, 3])
    stars.append((star_x, star_y, star_size))

def draw_star_sky (surface):
    """Рисует звёздное небо на переданной поверхности."""
    for x,y, size in stars:
        pygame.draw.rect(surface, WHITE, (x,y, size, size))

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

class Player(pygame.sprite.Sprite):
    
    def __init__(self, *groups):
        super().__init__(*groups)
        self.image = make_sprite(PLAYER_PATTERN, GREEN)
        self.rect = self.image.get_rect(
            midbottom =(SCREEN_WIDTH//2, SCREEN_HEIGHT - 30)
        )
        
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += PLAYER_SPEED
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        
all_sprites = pygame.sprite.Group()   # группа для обновления и отрисовки
player = Player(all_sprites)    
              
running = True
running = True
while running:
    # --- 1. Собираем события ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    # --- 2. Обновляем логику ---
    all_sprites.update()

    # --- 3. Рисуем кадр ---
    screen.fill(BLACK)
    draw_star_sky(screen)
    all_sprites.draw(screen)
    pygame.display.flip()

    # --- 4. Ждём, чтобы получилось ровно FPS кадров в секунду ---
    clock.tick(FPS)

pygame.quit()
