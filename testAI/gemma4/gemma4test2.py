import pygame
import sys

# ==============================
# КОНСТАНТИ ГРИ ТА ІНІЦІАЛІЗАЦІЯ
# ==============================
pygame.init()

# Налаштування "16-бітних" розмірів екрану та кольорів
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60  # Кадрів на секунду (стандарт для ігор)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pixel Hopper - Простий Платформер")

# Кольори (імітація палітри 16-бітних систем)
COLOR_SKY = (135, 206, 250)  # Світло-блакитний фон
COLOR_PLAYER = (255, 0, 0)  # Яскраво-червоний
COLOR_PLATFORM = (0, 128, 0)  # Темно-зелений
COLOR_GRAVITY = (60, 60, 60)

clock = pygame.time.Clock()


# ==============================
# КЛАСИ ІГРОВОГО СВІТУ
# ==============================

class Player(pygame.sprite.Sprite):
    """Класс гравця - блок, який стрибає."""

    def __init__(self):
        super().__init__()
        # Розмір (як мінімум для імітації пикселів)
        self.image = pygame.Surface([30, 30])
        self.image.fill(COLOR_PLAYER)
        self.rect = self.image.get_rect()
        self.rect.x = 50
        self.rect.y = SCREEN_HEIGHT - 100

        # Фізичні параметри
        self.velocity_y = 0  # Вертикальна швидкість (гравітація)
        self.is_jumping = False

    def update(self, platforms):
        """Оновлює позицію гравця з урахуванням фізики."""

        # --- ЗДІЙСНЕННЯ ГРАВІТАЦІЇ ---
        # Всі вертикальні об'єкти прискорюються вниз.
        self.velocity_y += 1  # Прискорення (сила тяжіння)
        self.rect.y += self.velocity_y

        # Перевірка зіткнення з платформами
        on_platform = False
        for platform in platforms:
            if pygame.sprite.collide_rect(self, platform):
                # Якщо гравець знаходиться над платформою і падає на неї
                if self.velocity_y > 0 and self.rect.bottom <= platform.rect.top + 10 and self.rect.left < platform.rect.right and self.rect.right > platform.rect.left:
                    self.rect.bottom = platform.rect.top  # Фіксуємо гравця на вершині платформи
                    self.velocity_y = -25  # Негативна швидкість зупиняє падіння
                    on_platform = True
                # Додаткова логіка (наприклад, стрибок) може бути тут

        # Перевірка меж екрану (падіння нижче рівня землі)
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.y = -100  # Скидання гравця для нового життя
            self.velocity_y = 0


class Platform(pygame.sprite.Sprite):
    """Клас платформи, на які можна наступати."""

    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface([w, h])
        self.image.fill(COLOR_PLATFORM)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def draw(self, surface):
        surface.blit(self.image, self.rect)


# ==============================
# НАСТРОЮВАННЯ СУСПІЛЬСТВА СПРАЙТІВ
# ==============================

player_group = pygame.sprite.Group()
platform_group = pygame.sprite.Group()

player = Player()
player_group.add(player)


def setup_level():
    """Створює статичний ландшафт для гри."""
    global platform_list
    # Скидаємо попередній рівень
    platform_group.empty()
    platform_list = []

    # Фон (нижня "земля")
    platform_group.add(Platform(0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
    platform_list.append(platform_group.sprite)  # Додаємо до списку для колізій

    # Блок платформи (наслідування 16-бітних мап)
    p1 = Platform(200, SCREEN_HEIGHT - 150, 200, 30)
    platform_group.add(p1)
    platform_list.append(p1)

    p2 = Platform(450, SCREEN_HEIGHT - 220, 150, 30)
    platform_group.add(p2)
    platform_list.append(p2)

    # "Затягнута" платформа (ефект перешкоди)
    p3 = Platform(600, SCREEN_HEIGHT - 180, 100, 30)
    platform_group.add(p3)
    platform_list.append(p3)


# ==============================
# ОСНОВНИЙ ІГРОВИЙ ЦИКЛ (GAME LOOP)
# ==============================

running = True
setup_level()
GRAVITY_FORCE = 0.8  # Зменшена сила тяжіння для більш плавності

while running:
    # Обробка подій введення (Input Handling)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # --- Управління стрибком (ПРОСТА ЛОГІКА) ---
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and player.rect.bottom >= SCREEN_HEIGHT - 50:  # Стрибок лише з "землі" або платформи
                player.is_jumping = True
                player.velocity_y = -28  # Сильний вертикальний поштовх

    # --- ЛОГІКА ОНОВЛЕННЯ ---

    # 1. Оновлення гравця (з використанням списку платформ для колізій)
    player.update(platform_list)

    # Обробка фізики стрибка після першого натискання
    if player.is_jumping:
        # Швидко падаємо з піку, доки не впадемо на платформу
        pass

        # 2. Гравітація (якщо гравець вільно парить)
    if not any(pygame.sprite.collide_rect(player, platform) for platform in platform_list):
        player.velocity_y += GRAVITY_FORCE

    # --- РИСУВАННЯ (DRAWING) ---
    screen.fill(COLOR_SKY)  # Заливка фону

    # Малюємо всі платформи
    for platform in platform_list:
        platform.draw(screen)

    # Малюємо гравця
    player_group.draw(screen)

    # Оновлення дисплея та обмеження FPS
    pygame.display.flip()
    clock.tick(FPS)

# Завершення гри
pygame.quit()
sys.exit()
