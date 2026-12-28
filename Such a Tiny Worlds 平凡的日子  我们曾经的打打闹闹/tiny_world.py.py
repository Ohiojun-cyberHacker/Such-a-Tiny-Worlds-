import pygame
import random
import sys
import math

pygame.init()

W, H = 800, 560
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Tiny World")
clock = pygame.time.Clock()

font = pygame.font.SysFont(["microsoftyahei", "simhei", "pingfangsc", "arial"], 22)

BG_COLOR = (28, 32, 42)
ARENA_COLOR = (40, 46, 60)
BORDER_COLOR = (120, 140, 175)
PLAYER_COLOR = (90, 175, 255)
STAR_COLOR = (255, 210, 60)
ENEMY_COLOR = (235, 90, 105)
WALL_COLOR = (110, 118, 138)
SAFE_COLOR = (70, 190, 130)
WHITE = (245, 245, 245)

arena = pygame.Rect(60, 70, W - 120, H - 100)

safe_zone = pygame.Rect(100, 110, 120, 110)

walls = [
    pygame.Rect(280, 170, 110, 26),
    pygame.Rect(460, 310, 26, 110),
    pygame.Rect(270, 370, 120, 26),
]

player = pygame.Rect(safe_zone.centerx - 16, safe_zone.centery - 16, 32, 32)

def load_pic(filename, size):
    try:
        img = pygame.image.load(filename).convert_alpha()
        return pygame.transform.scale(img, size)
    except Exception:
        return None

player_img = load_pic("player.png", (32, 32))

enemy_imgs = [
    load_pic("enemy1.png", (56, 56)),
    load_pic("enemy2.png", (56, 56)),
    load_pic("enemy3.png", (56, 56)),
    load_pic("enemy4.png", (56, 56)),
]

def make_enemies():
    return [
        {"rect": pygame.Rect(arena.right - 90, arena.top + 30, 56, 56), "chase": True, "vx": 0, "vy": 0, "img": enemy_imgs[0]},
        {"rect": pygame.Rect(arena.right - 90, arena.bottom - 90, 56, 56), "chase": True, "vx": 0, "vy": 0, "img": enemy_imgs[1]},
        {"rect": pygame.Rect(arena.left + 30, arena.bottom - 90, 56, 56), "chase": False, "vx": 2.5, "vy": -2.0, "img": enemy_imgs[2]},
        {"rect": pygame.Rect(arena.centerx + 80, arena.centery - 90, 56, 56), "chase": False, "vx": -2.0, "vy": 2.5, "img": enemy_imgs[3]},
    ]

enemies = make_enemies()

def new_star():
    while True:
        x = random.randint(arena.left + 20, arena.right - 20)
        y = random.randint(arena.top + 20, arena.bottom - 20)
        r = pygame.Rect(x - 10, y - 10, 20, 20)
        if not r.colliderect(safe_zone) and not any(r.colliderect(w) for w in walls):
            return r

def reset_game():
    global score, dead, star, enemies
    player.topleft = (safe_zone.centerx - 16, safe_zone.centery - 16)
    enemies = make_enemies()
    star = new_star()
    score = 0
    dead = False

star = new_star()
score = 0
dead = False
enemy_speed = 2.0

while True:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and dead:
                reset_game()

    if not dead:
        keys = pygame.key.get_pressed()
        speed = 4

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            player.x -= speed
            for w in walls:
                if player.colliderect(w):
                    player.left = w.right
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            player.x += speed
            for w in walls:
                if player.colliderect(w):
                    player.right = w.left
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            player.y -= speed
            for w in walls:
                if player.colliderect(w):
                    player.top = w.bottom
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            player.y += speed
            for w in walls:
                if player.colliderect(w):
                    player.bottom = w.top

        player.clamp_ip(arena)

        if player.colliderect(star):
            score += 1
            star = new_star()

        in_safe = player.colliderect(safe_zone)

        for e in enemies:
            r = e["rect"]

            if e["chase"]:
                dx = player.centerx - r.centerx
                dy = player.centery - r.centery
                dist = math.hypot(dx, dy)
                vx = (dx / dist) * enemy_speed if dist > 0 else 0
                vy = (dy / dist) * enemy_speed if dist > 0 else 0
            else:
                vx = e["vx"]
                vy = e["vy"]

            r.x += vx
            for w in walls:
                if r.colliderect(w):
                    if vx > 0:
                        r.right = w.left
                    elif vx < 0:
                        r.left = w.right
                    if not e["chase"]:
                        e["vx"] = -e["vx"]

            r.y += vy
            for w in walls:
                if r.colliderect(w):
                    if vy > 0:
                        r.bottom = w.top
                    elif vy < 0:
                        r.top = w.bottom
                    if not e["chase"]:
                        e["vy"] = -e["vy"]

            if not e["chase"]:
                if r.left < arena.left:
                    r.left = arena.left
                    e["vx"] = -e["vx"]
                elif r.right > arena.right:
                    r.right = arena.right
                    e["vx"] = -e["vx"]

                if r.top < arena.top:
                    r.top = arena.top
                    e["vy"] = -e["vy"]
                elif r.bottom > arena.bottom:
                    r.bottom = arena.bottom
                    e["vy"] = -e["vy"]
            else:
                r.clamp_ip(arena)

            if not in_safe and player.colliderect(r):
                dead = True

    screen.fill(BG_COLOR)

    pygame.draw.rect(screen, ARENA_COLOR, arena)
    pygame.draw.rect(screen, BORDER_COLOR, arena, width=2)

    pygame.draw.rect(screen, SAFE_COLOR, safe_zone)
    pygame.draw.rect(screen, (140, 240, 185), safe_zone, width=2)

    for w in walls:
        pygame.draw.rect(screen, WALL_COLOR, w)

    pygame.draw.circle(screen, STAR_COLOR, star.center, 10)

    for e in enemies:
        r = e["rect"]
        if e["img"] is not None:
            screen.blit(e["img"], r.topleft)
        else:
            pygame.draw.ellipse(screen, ENEMY_COLOR, r)

    if player_img is not None:
        screen.blit(player_img, player.topleft)
    else:
        pygame.draw.rect(screen, PLAYER_COLOR, player)

    if dead:
        info = font.render(f"你死了！分数: {score}  按 R 重开", True, WHITE)
    else:
        info = font.render(f"分数: {score}", True, WHITE)
    screen.blit(info, (60, 30))

    pygame.display.flip()

