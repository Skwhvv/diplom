import pygame
import random

# Ініціалізація
pygame.init()

# Налаштування вікна
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("16-Bit Coin Collector")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)

# Кольори
BLACK = (20, 20, 20)
GREEN = (0, 200, 0)
RED = (220, 50, 50)
YELLOW = (255, 220, 0)
BLUE = (50, 100, 255)

# Гравець
player_size = 32
player = pygame.Rect(100, 100, player_size, player_size)
player_speed = 5

# Монета
coin_size = 20
coin = pygame.Rect(
    random.randint(0, WIDTH - coin_size),
    random.randint(0, HEIGHT - coin_size),
    coin_size,
    coin_size
)

# Ворог
enemy_size = 32
enemy = pygame.Rect(
    random.randint(0, WIDTH - enemy_size),
    random.randint(0, HEIGHT - enemy_size),
    enemy_size,
    enemy_size
)

enemy_speed = 3

score = 0
running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Керування
    keys = pygame.key.get_pressed()

    if keys[pygame.K_w]:
        player.y -= player_speed
    if keys[pygame.K_s]:
        player.y += player_speed
    if keys[pygame.K_a]:
        player.x -= player_speed
    if keys[pygame.K_d]:
        player.x += player_speed

    # Межі екрану
    player.x = max(0, min(player.x, WIDTH - player_size))
    player.y = max(0, min(player.y, HEIGHT - player_size))

    # Рух ворога до гравця
    if enemy.x < player.x:
        enemy.x += enemy_speed
    elif enemy.x > player.x:
        enemy.x -= enemy_speed

    if enemy.y < player.y:
        enemy.y += enemy_speed
    elif enemy.y > player.y:
        enemy.y -= enemy_speed

    # Збір монети
    if player.colliderect(coin):
        score += 1

        coin.x = random.randint(0, WIDTH - coin_size)
        coin.y = random.randint(0, HEIGHT - coin_size)

        enemy_speed = min(enemy_speed + 0.2, 10)

    # Програш
    if player.colliderect(enemy):
        print(f"Game Over! Score: {score}")
        running = False

    # Малювання
    screen.fill(BLACK)

    # Піксельний стиль
    pygame.draw.rect(screen, BLUE, player)
    pygame.draw.rect(screen, RED, enemy)
    pygame.draw.rect(screen, YELLOW, coin)

    score_text = font.render(f"Score: {score}", True, GREEN)
    screen.blit(score_text, (10, 10))

    pygame.display.flip()

pygame.quit()