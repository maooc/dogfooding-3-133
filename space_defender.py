import pygame
import random
import math

pygame.init()

SCREEN_WIDTH = 480
SCREEN_HEIGHT = 700
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 255, 50)
CYAN = (50, 255, 255)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("太空防御")
clock = pygame.time.Clock()

def create_player_image():
    surf = pygame.Surface((50, 40), pygame.SRCALPHA)
    pygame.draw.polygon(surf, BLUE, [(25, 0), (0, 40), (50, 40)])
    pygame.draw.polygon(surf, CYAN, [(25, 5), (10, 35), (40, 35)])
    pygame.draw.rect(surf, RED, (20, 35, 10, 8))
    return surf

def create_enemy_image():
    surf = pygame.Surface((40, 35), pygame.SRCALPHA)
    pygame.draw.polygon(surf, RED, [(20, 35), (0, 0), (40, 0)])
    pygame.draw.polygon(surf, YELLOW, [(20, 25), (8, 5), (32, 5)])
    return surf

def create_bullet_image():
    surf = pygame.Surface((6, 20), pygame.SRCALPHA)
    pygame.draw.rect(surf, YELLOW, (0, 0, 6, 20))
    return surf

def create_powerup_image(p_type):
    surf = pygame.Surface((30, 30), pygame.SRCALPHA)
    if p_type == "double":
        pygame.draw.circle(surf, GREEN, (15, 15), 14)
        pygame.draw.rect(surf, BLACK, (8, 10, 5, 10))
        pygame.draw.rect(surf, BLACK, (17, 10, 5, 10))
    else:
        pygame.draw.circle(surf, CYAN, (15, 15), 14)
        for i in range(8):
            angle = i * math.pi / 4
            x = 15 + int(8 * math.cos(angle))
            y = 15 + int(8 * math.sin(angle))
            pygame.draw.circle(surf, WHITE, (x, y), 2)
    return surf

def draw_star_background():
    for _ in range(50):
        x = random.randint(0, SCREEN_WIDTH)
        y = random.randint(0, SCREEN_HEIGHT)
        size = random.randint(1, 3)
        pygame.draw.circle(screen, WHITE, (x, y), size)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = create_player_image()
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 20
        self.speed = 7
        self.shoot_delay = 180
        self.last_shot = pygame.time.get_ticks()
        self.lives = 3
        self.double_fire = False
        self.double_fire_end = 0
        self.shield = False
        self.shield_end = 0
        self.invincible = False
        self.invincible_end = 0

    def update(self):
        now = pygame.time.get_ticks()
        if self.double_fire and now > self.double_fire_end:
            self.double_fire = False
        if self.shield and now > self.shield_end:
            self.shield = False
        if self.invincible and now > self.invincible_end:
            self.invincible = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed

        if keys[pygame.K_SPACE]:
            self.shoot()

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            if self.double_fire:
                bullet1 = Bullet(self.rect.centerx - 12, self.rect.top)
                bullet2 = Bullet(self.rect.centerx + 12, self.rect.top)
                all_sprites.add(bullet1, bullet2)
                bullets.add(bullet1, bullet2)
            else:
                bullet = Bullet(self.rect.centerx, self.rect.top)
                all_sprites.add(bullet)
                bullets.add(bullet)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = create_bullet_image()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = -14

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, speed_multiplier=1):
        super().__init__()
        self.image = create_enemy_image()
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randint(-80, -40)
        self.move_type = random.choice(["straight", "diagonal"])
        self.speed_y = random.randint(2, 5) * speed_multiplier
        self.speed_x = random.choice([-2, 2]) * speed_multiplier if self.move_type == "diagonal" else 0
        self.passed_line = False

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x
        
        if self.move_type == "diagonal":
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.speed_x *= -1
        
        if self.rect.top > SCREEN_HEIGHT and not self.passed_line:
            self.passed_line = True

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.type = random.choice(["double", "shield"])
        self.image = create_powerup_image(self.type)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = 3

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
powerups = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

score = 0
wave = 1
wave_timer = pygame.time.get_ticks()
wave_interval = 30000
enemies_per_wave = 5
speed_multiplier = 1.0

font = pygame.font.Font(None, 36)

def spawn_wave():
    global enemies_per_wave, speed_multiplier
    for _ in range(enemies_per_wave):
        enemy = Enemy(speed_multiplier)
        all_sprites.add(enemy)
        enemies.add(enemy)
    enemies_per_wave += 2
    speed_multiplier += 0.15

spawn_wave()

running = True
game_over = False

while running:
    clock.tick(FPS)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_r:
                game_over = False
                score = 0
                wave = 1
                enemies_per_wave = 5
                speed_multiplier = 1.0
                player.lives = 3
                player.double_fire = False
                player.shield = False
                all_sprites.empty()
                enemies.empty()
                bullets.empty()
                powerups.empty()
                player = Player()
                all_sprites.add(player)
                spawn_wave()
                wave_timer = pygame.time.get_ticks()

    if not game_over:
        all_sprites.update()

        now = pygame.time.get_ticks()
        if now - wave_timer > wave_interval:
            wave_timer = now
            wave += 1
            spawn_wave()

        for bullet in bullets:
            hit_enemies = pygame.sprite.spritecollide(bullet, enemies, True)
            for enemy in hit_enemies:
                bullet.kill()
                score += 100
                if random.random() < 0.15:
                    powerup = PowerUp(enemy.rect.centerx, enemy.rect.centery)
                    all_sprites.add(powerup)
                    powerups.add(powerup)

        escaped = []
        for e in enemies:
            if e.passed_line:
                escaped.append(e)
                player.lives -= 1
                if player.lives <= 0:
                    game_over = True
        for e in escaped:
            e.kill()

        hits = pygame.sprite.spritecollide(player, enemies, True)
        for hit in hits:
            if not player.shield and not player.invincible:
                player.lives -= 1
                player.invincible = True
                player.invincible_end = pygame.time.get_ticks() + 2000
                if player.lives <= 0:
                    game_over = True

        hits = pygame.sprite.spritecollide(player, powerups, True)
        for hit in hits:
            if hit.type == "double":
                player.double_fire = True
                player.double_fire_end = pygame.time.get_ticks() + 10000
            else:
                player.shield = True
                player.shield_end = pygame.time.get_ticks() + 8000

    screen.fill(BLACK)
    draw_star_background()
    all_sprites.draw(screen)

    score_text = font.render(f"分数: {score}", True, WHITE)
    lives_text = font.render(f"生命: {player.lives}", True, WHITE)
    wave_text = font.render(f"波次: {wave}", True, WHITE)
    
    screen.blit(score_text, (10, 10))
    screen.blit(lives_text, (10, 50))
    screen.blit(wave_text, (SCREEN_WIDTH - 120, 10))

    if player.double_fire:
        text = font.render("双发火力!", True, GREEN)
        screen.blit(text, (10, 90))
    if player.shield:
        text = font.render("护盾激活!", True, CYAN)
        screen.blit(text, (10, 130))

    if game_over:
        game_over_font = pygame.font.Font(None, 72)
        text = game_over_font.render("游戏结束", True, RED)
        screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2 - 50))
        restart_text = font.render("按 R 键重新开始", True, WHITE)
        screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 30))

    pygame.display.flip()

pygame.quit()
