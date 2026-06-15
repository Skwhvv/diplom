import pygame
import random
import sys

# Ініціалізація Pygame
pygame.init()

# Налаштування екрану (ретро-роздільна здатність, масштабована для зручності)
WIDTH, HEIGHT = 800, 600
VIRTUAL_WIDTH, VIRTUAL_HEIGHT = 400, 300  # Нижча роздільна здатність для 16-бітного ефекту
screen = pygame.display.set_mode((WIDTH, HEIGHT))
virtual_screen = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
pygame.display.set_caption("16-Bit Space Defender")

clock = pygame.time.Clock()
FPS = 60

# 16-бітна колірна палітра
COLOR_BG = (16, 20, 34)
COLOR_PLAYER = (52, 152, 219)
COLOR_LASER = (231, 76, 60)
COLOR_ENEMY = (46, 204, 113)
COLOR_TEXT = (236, 240, 241)

# Клас гравця
class Player:
    def __init__(self):
        self.width = 20
        self.height = 15
        self.x = VIRTUAL_WIDTH // 2 - self.width // 2
        self.y = VIRTUAL_HEIGHT - 30
        self.speed = 4

    def draw(self, surface):
        pygame.draw.rect(surface, COLOR_PLAYER, (self.x, self.y + 5, self.width, self.height - 5))
        pygame.draw.rect(surface, COLOR_PLAYER, (self.x + 5, self.y, self.width - 10, 5))

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < VIRTUAL_WIDTH - self.width:
            self.x += self.speed

# Клас лазера
class Laser:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 2
        self.height = 6
        self.speed = 6

    def draw(self, surface):
        pygame.draw.rect(surface, COLOR_LASER, (self.x, self.y, self.width, self.height))

    def update(self):
        self.y -= self.speed

# Клас ворога
class Enemy:
    def __init__(self):
        self.width = 16
        self.height = 12
        self.x = random.randint(0, VIRTUAL_WIDTH - self.width)
        self.y = random.randint(-100, -20)
        self.speed = random.choice([1, 1.5, 2])

    def draw(self, surface):
        pygame.draw.rect(surface, COLOR_ENEMY, (self.x + 4, self.y, self.width - 8, self.height))
        pygame.draw.rect(surface, COLOR_ENEMY, (self.x, self.y + 4, self.width, self.height - 8))

    def update(self):
        self.y += self.speed

# Головна функція гри
def main():
    player = Player()
    lasers = []
    enemies = []
    score = 0
    font = pygame.font.SysFont("monospace", 12, bold=True)
    game_over = False
    enemy_spawn_timer = 0

    running = True
    while running:
        clock.tick(FPS)
        keys = pygame.key.get_pressed()

        # ПРАВИЛЬНА ОБРОБКА ПОДІЙ (Виправлено тут)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not game_over:
                    lasers.append(Laser(player.x + player.width // 2 - 1, player.y))
                if event.key == pygame.K_r and game_over:
                    # Перезапускаємо гру просто скидаючи стан всередині цього ж циклу
                    player = Player()
                    lasers = []
                    enemies = []
                    score = 0
                    game_over = False
                    enemy_spawn_timer = 0

        if not game_over:
            player.move(keys)

            enemy_spawn_timer += 1
            if enemy_spawn_timer > 30:  
                enemies.append(Enemy())
                enemy_spawn_timer = 0

            for laser in lasers[:]:
                laser.update()
                if laser.y < 0:
                    lasers.remove(laser)

            for enemy in enemies[:]:
                enemy.update()
                if enemy.y > VIRTUAL_HEIGHT:
                    enemies.remove(enemy)
                
                player_rect = pygame.Rect(player.x, player.y, player.width, player.height)
                enemy_rect = pygame.Rect(enemy.x, enemy.y, enemy.width, enemy.height)
                if player_rect.colliderect(enemy_rect):
                    game_over = True

            for laser in lasers[:]:
                for enemy in enemies[:]:
                    l_rect = pygame.Rect(laser.x, laser.y, laser.width, laser.height)
                    e_rect = pygame.Rect(enemy.x, enemy.y, enemy.width, enemy.height)
                    if l_rect.colliderect(e_rect):
                        if laser in lasers: lasers.remove(laser)
                        if enemy in enemies: enemies.remove(enemy)
                        score += 10

        # Малювання
        virtual_screen.fill(COLOR_BG)
        player.draw(virtual_screen)
        for laser in lasers: laser.draw(virtual_screen)
        for enemy in enemies: enemy.draw(virtual_screen)

        score_text = font.render(f"SCORE: {score}", True, COLOR_TEXT)
        virtual_screen.blit(score_text, (5, 5))

        if game_over:
            go_text = font.render("GAME OVER", True, COLOR_LASER)
            restart_text = font.render("PRESS 'R' TO RESTART", True, COLOR_TEXT)
            virtual_screen.blit(go_text, (VIRTUAL_WIDTH // 2 - 35, VIRTUAL_HEIGHT // 2 - 10))
            virtual_screen.blit(restart_text, (VIRTUAL_WIDTH // 2 - 70, VIRTUAL_HEIGHT // 2 + 10))

        scaled_surface = pygame.transform.scale(virtual_screen, (WIDTH, HEIGHT))
        screen.blit(scaled_surface, (0, 0))
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()