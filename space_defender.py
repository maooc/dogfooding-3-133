import pygame
import random
import math
from pygame import gfxdraw

pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 255, 50)
PURPLE = (200, 50, 255)
CYAN = (50, 255, 255)
ORANGE = (255, 150, 50)
PINK = (255, 150, 200)

PLAYER_SPEED = 7
BULLET_SPEED = 12
ENEMY_BASE_SPEED = 2
WAVE_INTERVAL = 30000

current_keys = None

def create_player_surface():
    surface = pygame.Surface((50, 40), pygame.SRCALPHA)
    points = [(25, 0), (50, 40), (25, 30), (0, 40)]
    pygame.draw.polygon(surface, CYAN, points)
    pygame.draw.polygon(surface, WHITE, points, 2)
    pygame.draw.circle(surface, BLUE, (25, 20), 8)
    pygame.draw.circle(surface, WHITE, (25, 20), 8, 1)
    engine_glow = pygame.Surface((20, 15), pygame.SRCALPHA)
    for i in range(15):
        alpha = int(255 * (1 - i / 15))
        pygame.draw.ellipse(engine_glow, (255, 150, 50, alpha), (5 - i//2, i, 10 + i, 10 - i//2))
    surface.blit(engine_glow, (15, 30))
    return surface

def create_player_shield_surface():
    surface = pygame.Surface((80, 70), pygame.SRCALPHA)
    pygame.draw.ellipse(surface, (100, 200, 255, 100), (0, 10, 80, 60))
    pygame.draw.ellipse(surface, (150, 220, 255, 150), (5, 15, 70, 50), 2)
    return surface

def create_enemy_surface(enemy_type):
    surface = pygame.Surface((40, 35), pygame.SRCALPHA)
    if enemy_type == 'straight':
        points = [(20, 0), (40, 25), (30, 35), (10, 35), (0, 25)]
        pygame.draw.polygon(surface, RED, points)
        pygame.draw.polygon(surface, ORANGE, points, 2)
        pygame.draw.circle(surface, YELLOW, (20, 18), 6)
    else:
        points = [(0, 0), (40, 0), (35, 20), (40, 35), (0, 35), (5, 20)]
        pygame.draw.polygon(surface, PURPLE, points)
        pygame.draw.polygon(surface, PINK, points, 2)
        pygame.draw.circle(surface, YELLOW, (20, 17), 5)
    return surface

def create_bullet_surface():
    surface = pygame.Surface((6, 20), pygame.SRCALPHA)
    pygame.draw.ellipse(surface, YELLOW, (0, 0, 6, 20))
    pygame.draw.ellipse(surface, WHITE, (1, 2, 4, 16))
    return surface

def create_powerup_surface(powerup_type):
    surface = pygame.Surface((30, 30), pygame.SRCALPHA)
    if powerup_type == 'power':
        pygame.draw.circle(surface, ORANGE, (15, 15), 15)
        pygame.draw.circle(surface, YELLOW, (15, 15), 10)
        pygame.draw.polygon(surface, WHITE, [(15, 5), (20, 15), (15, 25), (10, 15)])
    else:
        pygame.draw.circle(surface, BLUE, (15, 15), 15)
        pygame.draw.circle(surface, CYAN, (15, 15), 10)
        pygame.draw.arc(surface, WHITE, (5, 5, 20, 20), 0, 3.14, 3)
    return surface

def create_explosion_frames():
    frames = []
    for i in range(8):
        size = 20 + i * 5
        surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        for j in range(3):
            alpha = int(255 * (1 - i / 8) * (1 - j / 3))
            radius = size - j * 5
            color = (255, 150 - j * 30, 50, alpha)
            pygame.draw.circle(surface, color, (size, size), max(1, radius))
        frames.append(surface)
    return frames

def create_sound(frequency, duration, volume=0.3):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = bytes(int(volume * 127 * (1 + math.sin(2 * math.pi * frequency * t / sample_rate))) 
                for t in range(n_samples))
    sound = pygame.mixer.Sound(buffer=buf)
    sound.set_volume(volume)
    return sound

shoot_sound = None
explosion_sound = None
powerup_sound = None

def init_sounds():
    global shoot_sound, explosion_sound, powerup_sound
    shoot_sound = create_sound(880, 0.05, 0.2)
    explosion_sound = create_sound(220, 0.15, 0.3)
    powerup_sound = create_sound(660, 0.1, 0.3)

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.base_image = create_player_surface()
        self.shield_image = create_player_shield_surface()
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 10
        self.speed = PLAYER_SPEED
        self.lives = 3
        self.powered_up = False
        self.power_timer = 0
        self.shielded = False
        self.shield_timer = 0
        self.invincible = False
        self.invincible_timer = 0
        self.visible = True
        
    def update(self):
        global current_keys
        if current_keys is None:
            return
            
        if current_keys[pygame.K_LEFT] or current_keys[pygame.K_a]:
            self.rect.x -= self.speed
        if current_keys[pygame.K_RIGHT] or current_keys[pygame.K_d]:
            self.rect.x += self.speed
            
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer <= 0:
                self.powered_up = False
                
        if self.shield_timer > 0:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.shielded = False
                self.invincible = False
                
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0 and not self.shielded:
                self.invincible = False
                
        self.visible = True
        if self.invincible and not self.shielded:
            self.visible = (pygame.time.get_ticks() % 200) >= 100
            
        self._update_image()
        
    def _update_image(self):
        if self.shielded:
            self.image = pygame.Surface((80, 70), pygame.SRCALPHA)
            self.image.blit(self.shield_image, (0, 0))
            player_x = (80 - 50) // 2
            player_y = 15
            if self.visible:
                self.image.blit(self.base_image, (player_x, player_y))
            self.rect = self.image.get_rect(center=(self.rect.centerx, self.rect.centery))
        else:
            if self.visible:
                self.image = self.base_image.copy()
            else:
                self.image = pygame.Surface((50, 40), pygame.SRCALPHA)
            self.rect = self.image.get_rect(center=(self.rect.centerx, self.rect.centery))
            
    def power_up(self):
        self.powered_up = True
        self.power_timer = FPS * 10
        
    def activate_shield(self):
        self.shielded = True
        self.invincible = True
        self.shield_timer = FPS * 5
        
    def hit(self):
        if self.invincible:
            return False
        self.lives -= 1
        self.invincible = True
        self.invincible_timer = FPS * 2
        return True

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, offset_x=0):
        super().__init__()
        self.image = create_bullet_surface()
        self.rect = self.image.get_rect()
        self.rect.centerx = x + offset_x
        self.rect.bottom = y
        self.speed = BULLET_SPEED
        
    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_type, speed_multiplier=1.0):
        super().__init__()
        self.enemy_type = enemy_type
        self.image = create_enemy_surface(enemy_type)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = -self.rect.height
        self.speed_y = ENEMY_BASE_SPEED * speed_multiplier
        self.speed_x = 0
        self.points = 100 if enemy_type == 'straight' else 150
        self.passed_bottom = False
        
        if enemy_type == 'diagonal':
            self.speed_x = random.choice([-2, 2]) * speed_multiplier
            
    def update(self):
        self.rect.y += self.speed_y
        
        if self.enemy_type == 'diagonal':
            self.rect.x += self.speed_x
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.speed_x *= -1
                
        if self.rect.top > SCREEN_HEIGHT and not self.passed_bottom:
            self.passed_bottom = True

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, powerup_type):
        super().__init__()
        self.powerup_type = powerup_type
        self.image = create_powerup_surface(powerup_type)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y
        self.speed = 2
        
    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    frames = None
    
    def __init__(self, x, y):
        super().__init__()
        if Explosion.frames is None:
            Explosion.frames = create_explosion_frames()
        self.frame_index = 0
        self.image = Explosion.frames[0]
        self.rect = self.image.get_rect(center=(x, y))
        self.animation_speed = 2
        self.frame_counter = 0
        
    def update(self):
        self.frame_counter += 1
        if self.frame_counter >= self.animation_speed:
            self.frame_counter = 0
            self.frame_index += 1
            if self.frame_index >= len(Explosion.frames):
                self.kill()
            else:
                center = self.rect.center
                self.image = Explosion.frames[self.frame_index]
                self.rect = self.image.get_rect(center=center)

class Star(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.speed = random.uniform(0.5, 2)
        self.size = max(1, int(self.speed))
        self.brightness = int(100 + self.speed * 50)
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        gfxdraw.filled_circle(self.image, self.size, self.size, self.size, 
                              (self.brightness, self.brightness, self.brightness))
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        
    def update(self):
        self.y += self.speed
        if self.y > SCREEN_HEIGHT:
            self.y = 0
            self.x = random.randint(0, SCREEN_WIDTH)
        self.rect.center = (int(self.x), int(self.y))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("太空防御战 - Space Defender")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        
        init_sounds()
        
        self.all_sprites = pygame.sprite.LayeredUpdates()
        self.stars = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        
        for _ in range(100):
            star = Star()
            self.stars.add(star)
            self.all_sprites.add(star, layer=0)
        
        self.player = Player()
        self.all_sprites.add(self.player, layer=2)
        
        self.score = 0
        self.wave = 1
        self.enemies_spawned = 0
        self.enemies_per_wave = 5
        self.last_wave_time = pygame.time.get_ticks()
        self.spawn_timer = 0
        self.game_over = False
        self.paused = False
        self.shoot_cooldown = 0
        self.game_started = False
        
    def spawn_enemy(self):
        speed_mult = 1 + (self.wave - 1) * 0.2
        enemy_type = random.choice(['straight', 'diagonal'])
        enemy = Enemy(enemy_type, speed_mult)
        self.enemies.add(enemy)
        self.all_sprites.add(enemy, layer=1)
        self.enemies_spawned += 1
        
    def spawn_powerup(self, x, y):
        if random.random() < 0.15:
            powerup_type = random.choice(['power', 'shield'])
            powerup = PowerUp(x, y, powerup_type)
            self.powerups.add(powerup)
            self.all_sprites.add(powerup, layer=1)
            
    def shoot(self):
        if self.shoot_cooldown <= 0:
            if self.player.powered_up:
                bullet1 = Bullet(self.player.rect.centerx, self.player.rect.top, -10)
                bullet2 = Bullet(self.player.rect.centerx, self.player.rect.top, 10)
                self.bullets.add(bullet1, bullet2)
                self.all_sprites.add(bullet1, bullet2, layer=1)
            else:
                bullet = Bullet(self.player.rect.centerx, self.player.rect.top)
                self.bullets.add(bullet)
                self.all_sprites.add(bullet, layer=1)
            if shoot_sound:
                shoot_sound.play()
            self.shoot_cooldown = 10
            
    def check_collisions(self):
        for bullet in list(self.bullets):
            hit_enemies = pygame.sprite.spritecollide(bullet, self.enemies, True)
            if hit_enemies:
                bullet.kill()
                for enemy in hit_enemies:
                    self.score += enemy.points
                    explosion = Explosion(enemy.rect.centerx, enemy.rect.centery)
                    self.all_sprites.add(explosion, layer=3)
                    if explosion_sound:
                        explosion_sound.play()
                    self.spawn_powerup(enemy.rect.centerx, enemy.rect.centery)
            
        enemy_hits = pygame.sprite.spritecollide(self.player, self.enemies, True)
        for enemy in enemy_hits:
            if self.player.hit():
                explosion = Explosion(enemy.rect.centerx, enemy.rect.centery)
                self.all_sprites.add(explosion, layer=3)
                if explosion_sound:
                    explosion_sound.play()
                if self.player.lives <= 0:
                    self.game_over = True
                    
        powerup_hits = pygame.sprite.spritecollide(self.player, self.powerups, True)
        for powerup in powerup_hits:
            if powerup.powerup_type == 'power':
                self.player.power_up()
            else:
                self.player.activate_shield()
            if powerup_sound:
                powerup_sound.play()
            self.score += 50
            
        for enemy in list(self.enemies):
            if enemy.passed_bottom:
                if self.player.hit():
                    if self.player.lives <= 0:
                        self.game_over = True
                enemy.kill()
                        
    def update_wave(self):
        current_time = pygame.time.get_ticks()
        
        if current_time - self.last_wave_time >= WAVE_INTERVAL:
            self.wave += 1
            self.enemies_spawned = 0
            self.enemies_per_wave = 5 + self.wave * 2
            self.last_wave_time = current_time
            
        if self.enemies_spawned < self.enemies_per_wave:
            self.spawn_timer += 1
            spawn_interval = max(30, 60 - self.wave * 5)
            if self.spawn_timer >= spawn_interval:
                self.spawn_timer = 0
                self.spawn_enemy()
                
    def draw_ui(self):
        score_text = self.font.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        lives_text = self.font.render(f"生命: {self.player.lives}", True, WHITE)
        self.screen.blit(lives_text, (10, 50))
        
        wave_text = self.font.render(f"波次: {self.wave}", True, WHITE)
        self.screen.blit(wave_text, (SCREEN_WIDTH - 120, 10))
        
        if self.player.powered_up:
            power_text = self.font.render("火力增强!", True, ORANGE)
            self.screen.blit(power_text, (SCREEN_WIDTH // 2 - 50, 10))
            
        if self.player.shielded:
            shield_text = self.font.render("护盾激活!", True, CYAN)
            self.screen.blit(shield_text, (SCREEN_WIDTH // 2 - 50, 40))
            
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.big_font.render("游戏结束", True, RED)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, text_rect)
        
        score_text = self.font.render(f"最终分数: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)
        
        restart_text = self.font.render("按 R 重新开始 | 按 ESC 退出", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(restart_text, restart_rect)
        
    def draw_start_screen(self):
        title = self.big_font.render("太空防御战", True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font.render("Space Defender", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 50))
        self.screen.blit(subtitle, subtitle_rect)
        
        instructions = [
            "← → 或 A D: 移动飞船",
            "空格键: 发射子弹",
            "P: 暂停游戏",
            "",
            "按空格键开始游戏"
        ]
        
        for i, text in enumerate(instructions):
            inst_text = self.font.render(text, True, WHITE)
            inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50 + i * 35))
            self.screen.blit(inst_text, inst_rect)
            
    def draw_pause_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.big_font.render("暂停", True, YELLOW)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(pause_text, pause_rect)
        
    def reset_game(self):
        for sprite in list(self.all_sprites):
            if not isinstance(sprite, (Star, Player)):
                sprite.kill()
        
        self.player = Player()
        self.all_sprites.add(self.player, layer=2)
        
        self.score = 0
        self.wave = 1
        self.enemies_spawned = 0
        self.enemies_per_wave = 5
        self.last_wave_time = pygame.time.get_ticks()
        self.spawn_timer = 0
        self.game_over = False
        self.shoot_cooldown = 0
        
    def run(self):
        global current_keys
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if not self.game_started:
                        if event.key == pygame.K_SPACE:
                            self.game_started = True
                        elif event.key == pygame.K_ESCAPE:
                            running = False
                    elif self.game_over:
                        if event.key == pygame.K_r:
                            self.reset_game()
                        elif event.key == pygame.K_ESCAPE:
                            running = False
                    else:
                        if event.key == pygame.K_p:
                            self.paused = not self.paused
                        elif event.key == pygame.K_ESCAPE:
                            running = False
                            
            current_keys = pygame.key.get_pressed()
            
            self.screen.fill(BLACK)
            
            if not self.game_started:
                self.stars.update()
                self.all_sprites.draw(self.screen)
                self.draw_start_screen()
            elif self.game_over:
                self.stars.update()
                self.all_sprites.draw(self.screen)
                self.draw_ui()
                self.draw_game_over()
            elif self.paused:
                self.all_sprites.draw(self.screen)
                self.draw_ui()
                self.draw_pause_screen()
            else:
                if current_keys[pygame.K_SPACE]:
                    self.shoot()
                    
                if self.shoot_cooldown > 0:
                    self.shoot_cooldown -= 1
                    
                self.update_wave()
                
                self.all_sprites.update()
                
                self.check_collisions()
                
                self.all_sprites.draw(self.screen)
                
                self.draw_ui()
                
            pygame.display.flip()
            self.clock.tick(FPS)
            
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
