"""
╔══════════════════════════════════════════╗
║   DRAGON'S KEEP  —  16-bit 2D RPG        ║
║   Pygame adventure game                  ║
╚══════════════════════════════════════════╝

Controls:
  WASD / Arrows  — move
  SPACE          — attack
  E              — interact / pick up
  ESC            — quit

Goal: reach the dragon's lair (red portal),
      kill all enemies, collect gold coins.
"""

import pygame
import sys
import math
import random

# ── constants ──────────────────────────────────────────────────────────────
W, H = 800, 600
TILE  = 32
FPS   = 60

# 16-bit-ish palette
C_BG       = (20,  12,  28)
C_WALL     = (72,  48,  96)
C_WALL_LIT = (104, 72, 128)
C_FLOOR    = (40,  28,  54)
C_FLOOR2   = (48,  36,  64)
C_GOLD     = (255, 200,  50)
C_GOLD2    = (200, 140,   0)
C_HP_BAR   = (220,  50,  50)
C_HP_BG    = (80,  20,  20)
C_MP_BAR   = ( 50, 120, 220)
C_XP_BAR   = ( 50, 200,  80)
C_WHITE    = (255, 255, 255)
C_BLACK    = (  0,   0,   0)
C_RED      = (220,  40,  40)
C_GREEN    = ( 80, 200,  80)
C_BLUE     = ( 80, 140, 220)
C_CYAN     = ( 80, 220, 220)
C_YELLOW   = (255, 220,  60)
C_ORANGE   = (255, 140,  40)
C_PORTAL   = (200,  50, 255)
C_PORTAL2  = (255, 100, 255)
C_GRASS    = ( 34,  80,  34)
C_DIRT     = ( 90,  60,  30)

# map (0=floor, 1=wall, 2=grass, 3=dirt, 4=water)
MAP_W, MAP_H = 25, 19

RAW_MAP = [
    "1111111111111111111111111",
    "1000000001000000001000001",
    "1020200001000111001002001",
    "1022200001000101001002221",
    "1020000001000001000000001",
    "1000111111000001111110001",
    "1000100000000000000010001",
    "1000100010001100010010001",
    "1000000010001100010000001",
    "1110001110000000011100111",
    "1000000010001100010000001",
    "1000100010001100010010001",
    "1000100000000000000010001",
    "1000111111000001111110001",
    "1000000000000000000000001",
    "1002220001011101000222001",
    "1002200001010101000220001",
    "1000000001000000001000001",
    "1111111111111111111111111",
]

# enemy / item / portal spawn list (tile x, tile y, type)
ENEMY_SPAWNS = [
    (5,  2,  "slime"),  (18, 2,  "slime"),
    (5,  16, "slime"),  (18, 16, "slime"),
    (12, 5,  "knight"), (12, 13, "knight"),
    (6,  9,  "knight"), (18, 9,  "knight"),
    (12, 9,  "dragon_mini"),
]
COIN_SPAWNS = [
    (3,3),(4,3),(20,3),(21,3),
    (3,15),(4,15),(20,15),(21,15),
    (11,4),(13,4),(11,14),(13,14),
]
PORTAL_POS  = (12, 9)   # portal tile (centre)


# ── tiny pixel-art drawing helpers ─────────────────────────────────────────
def draw_rect_pixel(surf, color, rx, ry, rw, rh, outline=None):
    pygame.draw.rect(surf, color, (rx, ry, rw, rh))
    if outline:
        pygame.draw.rect(surf, outline, (rx, ry, rw, rh), 1)

def draw_shadow_text(surf, font, text, x, y, color, shadow=(0,0,0)):
    s = font.render(text, False, shadow)
    surf.blit(s, (x+1, y+1))
    t = font.render(text, False, color)
    surf.blit(t, (x, y))


# ── Sprite pixel art (32×32 drawn procedurally) ────────────────────────────
def make_hero_surface(frame=0, facing="down"):
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    # body
    pygame.draw.rect(s, (60, 100, 200), (12, 14, 8, 10))  # torso
    pygame.draw.rect(s, (40,  80, 160), (10, 16, 3, 8))   # left arm
    pygame.draw.rect(s, (40,  80, 160), (19, 16, 3, 8))   # right arm
    # legs (animate walk)
    bob = frame % 2
    pygame.draw.rect(s, (80, 60, 40), (12, 24, 3, 6+bob))
    pygame.draw.rect(s, (80, 60, 40), (17, 24, 3, 6-bob+1))
    # boots
    pygame.draw.rect(s, (50, 30, 20), (11, 29+bob, 4, 3))
    pygame.draw.rect(s, (50, 30, 20), (17, 29+(1-bob), 4, 3))
    # head
    pygame.draw.rect(s, (230, 180, 130), (11, 6, 10, 9))  # face
    pygame.draw.rect(s, (200, 140,  60), (10, 4, 12, 5))  # hair
    # helmet
    pygame.draw.rect(s, (180, 180, 220), (10, 3, 12, 4))
    pygame.draw.rect(s, (140, 140, 180), ( 9, 5,  2, 5))
    pygame.draw.rect(s, (140, 140, 180), (21, 5,  2, 5))
    # eyes
    eye_y = 9 if facing == "down" else (8 if facing == "up" else 9)
    if facing != "up":
        pygame.draw.rect(s, (30, 30, 80),  (13, eye_y, 2, 2))
        pygame.draw.rect(s, (30, 30, 80),  (17, eye_y, 2, 2))
    # sword
    pygame.draw.rect(s, (200, 200, 220), (22, 10, 2, 12))
    pygame.draw.rect(s, (180, 120,  40), (20, 18, 6,  3))
    return s

def make_slime_surface(frame=0):
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    bob = int(math.sin(frame * 0.3) * 2)
    # body
    pygame.draw.ellipse(s, (80, 180, 80),  (6, 14+bob, 20, 14-bob))
    pygame.draw.ellipse(s, (50, 140, 50),  (8, 16+bob, 16, 10-bob))
    # eyes
    pygame.draw.rect(s, C_WHITE, (10, 16+bob, 3, 3))
    pygame.draw.rect(s, C_WHITE, (19, 16+bob, 3, 3))
    pygame.draw.rect(s, C_BLACK, (11, 17+bob, 2, 2))
    pygame.draw.rect(s, C_BLACK, (20, 17+bob, 2, 2))
    # shine
    pygame.draw.rect(s, (160, 240, 160), (8, 15+bob, 3, 2))
    return s

def make_knight_surface(frame=0):
    s = pygame.Surface((32, 32), pygame.SRCALPHA)
    # armour body
    pygame.draw.rect(s, (140, 140, 160), (10, 14, 12, 11))
    pygame.draw.rect(s, (100, 100, 120), ( 8, 16, 4,  9))
    pygame.draw.rect(s, (100, 100, 120), (20, 16, 4,  9))
    # legs
    bob = frame % 2
    pygame.draw.rect(s, (120, 120, 140), (10, 25, 5, 5+bob))
    pygame.draw.rect(s, (120, 120, 140), (17, 25, 5, 5-bob+1))
    # helmet
    pygame.draw.rect(s, (160, 160, 180), (10,  4, 12, 11))
    pygame.draw.rect(s, (180, 60,  60),  (10,  4, 12,  3))  # plume
    pygame.draw.rect(s, (100, 100, 120), ( 9,  5,  2,  8))
    pygame.draw.rect(s, (100, 100, 120), (21,  5,  2,  8))
    # visor slit
    pygame.draw.rect(s, (30, 30, 60),   (13, 10,  6,  2))
    # sword
    pygame.draw.rect(s, (200, 210, 230), (24,  6,  2, 16))
    pygame.draw.rect(s, (180, 130,  40), (22, 18,  6,  3))
    # shield
    pygame.draw.rect(s, (60,  80, 160),  ( 5, 14,  5, 10))
    pygame.draw.rect(s, (200, 200,  50), ( 6, 17,  3,  3))
    return s

def make_dragon_mini_surface(frame=0):
    s = pygame.Surface((48, 48), pygame.SRCALPHA)
    bob = int(math.sin(frame * 0.2) * 2)
    # body
    pygame.draw.ellipse(s, (180, 40, 40),  (10, 20+bob, 28, 18))
    pygame.draw.ellipse(s, (220, 70, 70),  (14, 22+bob, 20, 12))
    # head
    pygame.draw.ellipse(s, (180, 40, 40),  (28, 12+bob, 16, 14))
    # snout
    pygame.draw.rect(s,   (160, 30, 30),   (38, 16+bob,  8,  6))
    # eye
    pygame.draw.rect(s,   (255, 220, 50),  (30, 14+bob,  4,  4))
    pygame.draw.rect(s,   (0,     0,  0),  (31, 15+bob,  2,  2))
    # wings
    pygame.draw.polygon(s, (140, 30, 30), [(10,20+bob),(0,4+bob),(14,16+bob)])
    pygame.draw.polygon(s, (140, 30, 30), [(38,20+bob),(48,4+bob),(34,16+bob)])
    # fire breath (animated)
    if frame % 4 < 2:
        pygame.draw.ellipse(s, (255, 180, 0), (42, 14+bob, 6, 4))
        pygame.draw.ellipse(s, (255, 80,  0), (44, 15+bob, 8, 3))
    # tail
    pygame.draw.polygon(s, (160, 35, 35), [(10,32+bob),(0,40+bob),(12,38+bob)])
    # claws
    for cx in [14,20,26]:
        pygame.draw.rect(s, (120,20,20), (cx, 37+bob, 2, 4))
    return s

def make_coin_surface(frame=0):
    s = pygame.Surface((16, 16), pygame.SRCALPHA)
    t = frame * 0.15
    w = max(2, int(8 * abs(math.cos(t))))
    pygame.draw.ellipse(s, C_GOLD2, (8-w, 2, w*2, 12))
    pygame.draw.ellipse(s, C_GOLD,  (8-w+1, 3, max(1,w*2-2), 10))
    return s

def make_portal_surface(frame=0):
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    t = frame * 0.05
    for r in range(30, 5, -5):
        a = int(120 + 80 * math.sin(t + r * 0.3))
        col = (min(255, C_PORTAL[0] + r*2),
               min(255, C_PORTAL[1] + r),
               min(255, C_PORTAL[2] + r*3), a)
        pygame.draw.ellipse(s, col, (32-r, 32-r, r*2, r*2), 3)
    # glow centre
    pygame.draw.ellipse(s, (255, 200, 255, 60), (20, 20, 24, 24))
    return s

def make_heart_surface():
    s = pygame.Surface((12, 12), pygame.SRCALPHA)
    pts = [(1,4),(2,2),(4,1),(6,2),(6,3),(6,2),(8,1),(10,2),(11,4),
           (11,6),(6,11),(1,6)]
    pygame.draw.polygon(s, C_RED, pts)
    pygame.draw.polygon(s, (255,100,100), [(2,4),(3,3),(5,2),(6,3),(7,2),(9,3),(10,4)], 1)
    return s


# ── Particle system ─────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color, vx, vy, life, size=3):
        self.x, self.y = x, y
        self.color = color
        self.vx, self.vy = vx, vy
        self.life = self.max_life = life
        self.size = size

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.08  # gravity
        self.life -= 1

    def draw(self, surf, cam_x, cam_y):
        alpha = int(255 * self.life / self.max_life)
        col = (*self.color[:3], alpha)
        t = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
        pygame.draw.rect(t, col, (0, 0, self.size*2, self.size*2))
        surf.blit(t, (self.x - cam_x - self.size, self.y - cam_y - self.size))


# ── Entity base ──────────────────────────────────────────────────────────────
class Entity:
    def __init__(self, tx, ty, hp):
        self.x = tx * TILE + TILE//2
        self.y = ty * TILE + TILE//2
        self.hp = self.max_hp = hp
        self.alive = True
        self.frame = 0
        self.invincible = 0
        self.facing = "down"

    @property
    def rect(self):
        return pygame.Rect(self.x - 12, self.y - 12, 24, 24)

    def take_damage(self, dmg, particles):
        if self.invincible > 0:
            return
        self.hp -= dmg
        self.invincible = 20
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
        for _ in range(8):
            particles.append(Particle(
                self.x, self.y,
                (220, 60, 60),
                random.uniform(-2, 2), random.uniform(-3, 0),
                20, 3))

    def draw_hp_bar(self, surf, cam_x, cam_y, w=24, h=3, yoff=-18):
        bx = self.x - cam_x - w//2
        by = self.y - cam_y + yoff
        pygame.draw.rect(surf, C_HP_BG, (bx, by, w, h))
        fill = int(w * self.hp / self.max_hp)
        if fill > 0:
            pygame.draw.rect(surf, C_HP_BAR, (bx, by, fill, h))


# ── Hero ─────────────────────────────────────────────────────────────────────
class Hero(Entity):
    def __init__(self):
        super().__init__(12, 9, 100)
        self.speed   = 2.5
        self.attack  = 20
        self.coins   = 0
        self.xp      = 0
        self.level   = 1
        self.xp_next = 50
        self.atk_timer   = 0
        self.atk_cooldown= 20
        self.atk_anim    = 0
        self.move_frame  = 0
        self.move_timer  = 0

    def update(self, keys, game_map, enemies, coins, particles):
        dx = dy = 0
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: dx -= 1; self.facing = "left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += 1; self.facing = "right"
        if keys[pygame.K_UP]    or keys[pygame.K_w]: dy -= 1; self.facing = "up"
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]: dy += 1; self.facing = "down"

        # normalize diagonal
        if dx and dy:
            dx *= 0.707; dy *= 0.707

        # move with collision
        self._move(dx * self.speed, 0, game_map)
        self._move(0, dy * self.speed, game_map)

        if dx != 0 or dy != 0:
            self.move_timer += 1
            if self.move_timer >= 8:
                self.move_timer = 0
                self.move_frame = (self.move_frame + 1) % 4
        else:
            self.move_frame = 0

        self.frame += 1
        if self.atk_timer  > 0: self.atk_timer  -= 1
        if self.atk_anim   > 0: self.atk_anim   -= 1
        if self.invincible > 0: self.invincible  -= 1

        # pick up coins
        for c in coins[:]:
            if self.rect.colliderect(c.rect):
                self.coins += c.value
                self.xp    += 5
                coins.remove(c)
                for _ in range(6):
                    particles.append(Particle(
                        c.x, c.y, C_GOLD,
                        random.uniform(-2,2), random.uniform(-2,0), 15, 2))

        # level up
        while self.xp >= self.xp_next:
            self.xp      -= self.xp_next
            self.level   += 1
            self.xp_next  = int(self.xp_next * 1.5)
            self.max_hp  += 20
            self.hp       = self.max_hp
            self.attack  += 5
            for _ in range(20):
                ang = random.uniform(0, math.tau)
                particles.append(Particle(
                    self.x, self.y, C_GOLD,
                    math.cos(ang)*3, math.sin(ang)*3-2, 30, 4))

    def _move(self, dx, dy, game_map):
        nx, ny = self.x + dx, self.y + dy
        hw = 10
        corners = [
            (nx - hw, ny - hw), (nx + hw, ny - hw),
            (nx - hw, ny + hw), (nx + hw, ny + hw),
        ]
        for cx, cy in corners:
            tx, ty = int(cx // TILE), int(cy // TILE)
            if 0 <= tx < MAP_W and 0 <= ty < MAP_H:
                if game_map[ty][tx] == 1:
                    return
            else:
                return
        self.x, self.y = nx, ny

    def do_attack(self, enemies, particles):
        if self.atk_timer > 0:
            return
        self.atk_timer = self.atk_cooldown
        self.atk_anim  = 10
        dirs = {"down": (0,1),"up":(0,-1),"left":(-1,0),"right":(1,0)}
        dx, dy = dirs[self.facing]
        atk_rect = pygame.Rect(
            self.x + dx*20 - 16, self.y + dy*20 - 16, 32, 32)
        for e in enemies:
            if e.alive and atk_rect.colliderect(e.rect):
                dmg = self.attack + random.randint(-3, 5)
                e.take_damage(dmg, particles)

    def draw(self, surf, cam_x, cam_y):
        sprite = make_hero_surface(self.move_frame, self.facing)
        # flash when invincible
        if self.invincible > 0 and self.frame % 4 < 2:
            pass  # skip draw = flash effect
        else:
            surf.blit(sprite, (self.x - cam_x - 16, self.y - cam_y - 20))
        # attack arc
        if self.atk_anim > 0:
            dirs = {"down":(0,1),"up":(0,-1),"left":(-1,0),"right":(1,0)}
            dx, dy = dirs[self.facing]
            ax = self.x - cam_x + dx*20
            ay = self.y - cam_y + dy*20
            t = pygame.Surface((32,32), pygame.SRCALPHA)
            pygame.draw.ellipse(t, (255,255,100,120), (0,0,32,32))
            surf.blit(t, (ax-16, ay-16))


# ── Enemy base ───────────────────────────────────────────────────────────────
class Enemy(Entity):
    def __init__(self, tx, ty, hp, speed, atk, xp_reward, aggro_r):
        super().__init__(tx, ty, hp)
        self.speed      = speed
        self.atk        = atk
        self.xp_reward  = xp_reward
        self.aggro_r    = aggro_r
        self.atk_timer  = 0
        self.atk_cd     = 60
        self.patrol_t   = 0
        self.start_x    = self.x
        self.start_y    = self.y

    def update(self, hero, game_map, particles):
        self.frame += 1
        self.patrol_t += 1
        if self.invincible > 0: self.invincible -= 1
        if self.atk_timer  > 0: self.atk_timer  -= 1

        dx = hero.x - self.x
        dy = hero.y - self.y
        dist = math.hypot(dx, dy)

        if dist < self.aggro_r:
            # chase
            if dist > 1:
                mx = dx / dist * self.speed
                my = dy / dist * self.speed
                self._move(mx, 0, game_map)
                self._move(0, my, game_map)
            if dist < 30 and self.atk_timer == 0:
                self.atk_timer = self.atk_cd
                dmg = self.atk + random.randint(-2, 3)
                hero.take_damage(dmg, particles)
        else:
            # patrol
            px = math.cos(self.patrol_t * 0.02) * 24
            py = math.sin(self.patrol_t * 0.03) * 24
            tx = self.start_x + px - self.x
            ty = self.start_y + py - self.y
            d  = math.hypot(tx, ty) or 1
            self._move(tx/d*self.speed*0.4, 0, game_map)
            self._move(0, ty/d*self.speed*0.4, game_map)

    def _move(self, dx, dy, game_map):
        nx, ny = self.x + dx, self.y + dy
        hw = 10
        for cx, cy in [(nx-hw,ny-hw),(nx+hw,ny-hw),(nx-hw,ny+hw),(nx+hw,ny+hw)]:
            tx, ty = int(cx//TILE), int(cy//TILE)
            if not (0 <= tx < MAP_W and 0 <= ty < MAP_H):
                return
            if game_map[ty][tx] == 1:
                return
        self.x, self.y = nx, ny


class Slime(Enemy):
    def __init__(self, tx, ty):
        super().__init__(tx, ty, hp=30, speed=1.0, atk=8,  xp_reward=15, aggro_r=140)

    def draw(self, surf, cam_x, cam_y):
        s = make_slime_surface(self.frame)
        if self.invincible > 0 and self.frame % 4 < 2:
            return
        surf.blit(s, (self.x - cam_x - 16, self.y - cam_y - 18))
        self.draw_hp_bar(surf, cam_x, cam_y)


class Knight(Enemy):
    def __init__(self, tx, ty):
        super().__init__(tx, ty, hp=60, speed=1.4, atk=14, xp_reward=30, aggro_r=180)

    def draw(self, surf, cam_x, cam_y):
        s = make_knight_surface(self.frame // 4 % 2)
        if self.invincible > 0 and self.frame % 4 < 2:
            return
        surf.blit(s, (self.x - cam_x - 16, self.y - cam_y - 22))
        self.draw_hp_bar(surf, cam_x, cam_y)


class DragonMini(Enemy):
    def __init__(self, tx, ty):
        super().__init__(tx, ty, hp=120, speed=1.1, atk=20, xp_reward=80, aggro_r=220)
        self.size_offset = 8

    @property
    def rect(self):
        return pygame.Rect(self.x - 18, self.y - 18, 36, 36)

    def draw(self, surf, cam_x, cam_y):
        s = make_dragon_mini_surface(self.frame)
        if self.invincible > 0 and self.frame % 4 < 2:
            return
        surf.blit(s, (self.x - cam_x - 24, self.y - cam_y - 28))
        self.draw_hp_bar(surf, cam_x, cam_y, w=36)


# ── Coin ──────────────────────────────────────────────────────────────────────
class Coin:
    def __init__(self, tx, ty, value=10):
        self.x = tx * TILE + TILE//2
        self.y = ty * TILE + TILE//2
        self.value = value
        self.frame = random.randint(0, 60)
        self.bob   = random.uniform(0, math.tau)

    @property
    def rect(self):
        return pygame.Rect(self.x - 8, self.y - 8, 16, 16)

    def draw(self, surf, cam_x, cam_y):
        self.frame += 1
        s = make_coin_surface(self.frame)
        bob = int(math.sin(self.frame * 0.08 + self.bob) * 3)
        surf.blit(s, (self.x - cam_x - 8, self.y - cam_y - 8 + bob))


# ── Portal ────────────────────────────────────────────────────────────────────
class Portal:
    def __init__(self, tx, ty):
        self.x = tx * TILE + TILE//2
        self.y = ty * TILE + TILE//2
        self.frame = 0
        self.active = False  # unlocks when all enemies dead

    @property
    def rect(self):
        return pygame.Rect(self.x - 24, self.y - 24, 48, 48)

    def draw(self, surf, cam_x, cam_y, font_small):
        self.frame += 1
        s = make_portal_surface(self.frame)
        surf.blit(s, (self.x - cam_x - 32, self.y - cam_y - 32))
        label = "ENTER" if self.active else "LOCKED"
        col   = C_PORTAL2 if self.active else (120, 60, 120)
        draw_shadow_text(surf, font_small, label,
                         self.x - cam_x - 18, self.y - cam_y + 20, col)


# ── Camera ─────────────────────────────────────────────────────────────────────
class Camera:
    def __init__(self):
        self.x = self.y = 0

    def update(self, target_x, target_y):
        self.x += (target_x - W//2 - self.x) * 0.12
        self.y += (target_y - H//2 - self.y) * 0.12
        self.x = max(0, min(self.x, MAP_W * TILE - W))
        self.y = max(0, min(self.y, MAP_H * TILE - H))


# ── Draw map ──────────────────────────────────────────────────────────────────
TILE_COLORS = {
    "0": (C_FLOOR, C_FLOOR2),
    "1": (C_WALL,  C_WALL_LIT),
    "2": (C_GRASS, (50, 100, 50)),
    "3": (C_DIRT,  (110, 80, 50)),
    "4": ((30, 60, 160), (40, 80, 200)),
}

def draw_map(surf, game_map, cam_x, cam_y):
    start_tx = max(0, int(cam_x // TILE))
    start_ty = max(0, int(cam_y // TILE))
    end_tx   = min(MAP_W, start_tx + W // TILE + 2)
    end_ty   = min(MAP_H, start_ty + H // TILE + 2)

    for ty in range(start_ty, end_ty):
        for tx in range(start_tx, end_tx):
            cell = game_map[ty][tx]
            rx = tx * TILE - cam_x
            ry = ty * TILE - cam_y
            col_main, col_acc = TILE_COLORS.get(str(cell), (C_FLOOR, C_FLOOR2))
            pygame.draw.rect(surf, col_main, (rx, ry, TILE, TILE))
            if cell == 1:
                # wall shading
                pygame.draw.rect(surf, col_acc,  (rx, ry, TILE, 4))
                pygame.draw.rect(surf, col_acc,  (rx, ry, 4, TILE))
                pygame.draw.rect(surf, (30,20,40),(rx+TILE-2, ry+2, 2, TILE-2))
                pygame.draw.rect(surf, (30,20,40),(rx+2, ry+TILE-2, TILE-2, 2))
            elif cell in (2, 3):
                # texture dots
                if (tx + ty) % 3 == 0:
                    pygame.draw.rect(surf, col_acc, (rx+8, ry+8, 4, 4))
            # grid line
            pygame.draw.rect(surf, (0,0,0), (rx, ry, TILE, TILE), 1)


# ── HUD ──────────────────────────────────────────────────────────────────────
def draw_hud(surf, hero, font, font_small, all_enemies, win, lose, total_coins):
    # panel bg
    pygame.draw.rect(surf, (20, 12, 28), (0, H-56, W, 56))
    pygame.draw.rect(surf, C_WALL_LIT,   (0, H-57, W, 2))

    # HP bar
    draw_shadow_text(surf, font_small, "HP", 12, H-50, C_WHITE)
    pygame.draw.rect(surf, C_HP_BG,  (34, H-50, 120, 12))
    fill = int(120 * hero.hp / hero.max_hp)
    pygame.draw.rect(surf, C_HP_BAR, (34, H-50, fill, 12))
    pygame.draw.rect(surf, C_WHITE,  (34, H-50, 120, 12), 1)
    draw_shadow_text(surf, font_small, f"{hero.hp}/{hero.max_hp}", 38, H-49, C_WHITE)

    # XP bar
    draw_shadow_text(surf, font_small, "XP", 12, H-34, C_WHITE)
    pygame.draw.rect(surf, (20,50,20),  (34, H-34, 120, 10))
    xfill = int(120 * hero.xp / hero.xp_next)
    pygame.draw.rect(surf, C_XP_BAR,   (34, H-34, xfill, 10))
    pygame.draw.rect(surf, C_WHITE,     (34, H-34, 120, 10), 1)

    # stats
    draw_shadow_text(surf, font_small, f"LVL {hero.level}",
                     165, H-50, C_YELLOW)
    draw_shadow_text(surf, font_small, f"ATK {hero.attack}",
                     165, H-34, C_ORANGE)
    draw_shadow_text(surf, font_small, f"💰 {hero.coins}/{total_coins}",
                     230, H-50, C_GOLD)

    # enemies left
    alive = sum(1 for e in all_enemies if e.alive)
    draw_shadow_text(surf, font_small, f"Enemies: {alive}",
                     230, H-34, C_RED if alive else C_GREEN)

    # controls
    draw_shadow_text(surf, font_small, "WASD:move  SPACE:atk  E:portal",
                     400, H-26, (140, 120, 160))

    # win / lose overlay
    if win or lose:
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 160))
        surf.blit(ov, (0, 0))
        if win:
            draw_shadow_text(surf, font, "VICTORY!",
                             W//2 - 80, H//2 - 40, C_GOLD)
            draw_shadow_text(surf, font_small,
                             f"Coins: {hero.coins}  Level: {hero.level}  Press R to restart",
                             W//2 - 160, H//2 + 10, C_WHITE)
        else:
            draw_shadow_text(surf, font, "YOU DIED",
                             W//2 - 80, H//2 - 40, C_RED)
            draw_shadow_text(surf, font_small,
                             "Press R to restart",
                             W//2 - 80, H//2 + 10, C_WHITE)


# ── floating damage numbers ───────────────────────────────────────────────────
class FloatText:
    def __init__(self, x, y, text, color):
        self.x, self.y = x, y
        self.text  = text
        self.color = color
        self.life  = 50

    def update(self): self.life -= 1; self.y -= 0.7

    def draw(self, surf, cam_x, cam_y, font):
        alpha = min(255, self.life * 8)
        t = pygame.Surface((60, 14), pygame.SRCALPHA)
        rendered = font.render(self.text, False, self.color)
        t.blit(rendered, (0, 0))
        t.set_alpha(alpha)
        surf.blit(t, (self.x - cam_x - 12, self.y - cam_y))


# ── Game ──────────────────────────────────────────────────────────────────────
def build_game():
    game_map = []
    for row in RAW_MAP:
        game_map.append([int(c) for c in row])

    hero    = Hero()
    enemies = []
    for tx, ty, etype in ENEMY_SPAWNS:
        if   etype == "slime":       enemies.append(Slime(tx, ty))
        elif etype == "knight":      enemies.append(Knight(tx, ty))
        elif etype == "dragon_mini": enemies.append(DragonMini(tx, ty))

    coins = [Coin(tx, ty) for tx, ty in COIN_SPAWNS]
    portal = Portal(*PORTAL_POS)
    total_coins = sum(c.value for c in coins)
    particles   = []
    float_texts = []
    camera      = Camera()
    return (game_map, hero, enemies, coins, portal,
            total_coins, particles, float_texts, camera)


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Dragon's Keep  —  16-bit 2D RPG")
    clock  = pygame.time.Clock()

    # fonts (using default; looks 16-bit enough at small sizes)
    try:
        font       = pygame.font.SysFont("couriernew", 28, bold=True)
        font_small = pygame.font.SysFont("couriernew", 14, bold=True)
    except Exception:
        font       = pygame.font.Font(None, 28)
        font_small = pygame.font.Font(None, 16)

    (game_map, hero, enemies, coins, portal,
     total_coins, particles, float_texts, camera) = build_game()

    win = lose = False
    last_hp = hero.hp

    running = True
    while running:
        dt = clock.tick(FPS)

        # ── events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE and not win and not lose:
                    prev_hp = {e: e.hp for e in enemies}
                    hero.do_attack(enemies, particles)
                    for e in enemies:
                        if e.hp != prev_hp[e]:
                            dmg = prev_hp[e] - e.hp
                            float_texts.append(FloatText(
                                e.x, e.y - 20,
                                f"-{dmg}", C_RED))
                if event.key == pygame.K_e and not win and not lose:
                    if portal.active and portal.rect.colliderect(hero.rect):
                        win = True
                if event.key == pygame.K_r and (win or lose):
                    (game_map, hero, enemies, coins, portal,
                     total_coins, particles, float_texts, camera) = build_game()
                    win = lose = False

        if not win and not lose:
            keys = pygame.key.get_pressed()
            hero.update(keys, game_map, enemies, coins, particles)

            # detect hero damage → float text
            if hero.hp < last_hp:
                dmg = last_hp - hero.hp
                float_texts.append(FloatText(
                    hero.x, hero.y - 30, f"-{dmg}", C_ORANGE))
            last_hp = hero.hp

            for e in enemies:
                if e.alive:
                    e.update(hero, game_map, particles)

            # check dead enemies → drop extra coin, give xp
            for e in enemies:
                if not e.alive and hasattr(e, '_drop_done') is False:
                    hero.xp += e.xp_reward
                    float_texts.append(FloatText(
                        e.x, e.y - 30,
                        f"+{e.xp_reward}xp", C_GREEN))
                    e._drop_done = True

            portal.active = all(not e.alive for e in enemies)

            particles  = [p for p in particles  if p.life > 0]
            float_texts= [f for f in float_texts if f.life > 0]
            for p in particles:   p.update()
            for f in float_texts: f.update()

            camera.update(hero.x, hero.y)

            if hero.hp <= 0:
                lose = True

        # ── draw
        screen.fill(C_BG)
        cam_x, cam_y = int(camera.x), int(camera.y)

        draw_map(screen, game_map, cam_x, cam_y)

        portal.draw(screen, cam_x, cam_y, font_small)
        for c in coins:    c.draw(screen, cam_x, cam_y)
        for p in particles: p.draw(screen, cam_x, cam_y)

        # sort by y for depth
        drawables = [hero] + [e for e in enemies if e.alive]
        drawables.sort(key=lambda d: d.y)
        for d in drawables:
            d.draw(screen, cam_x, cam_y)

        for f in float_texts:
            f.draw(screen, cam_x, cam_y, font_small)

        draw_hud(screen, hero, font, font_small, enemies, win, lose, total_coins)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()