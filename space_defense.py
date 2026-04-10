#!/usr/bin/env python3
"""
太空防御射击游戏
使用 Pygame 实现的太空射击游戏
"""

import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass

# 初始化 Pygame
pygame.init()
pygame.mixer.init()

# 游戏常量
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
ORANGE = (255, 165, 0)
DARK_BLUE = (20, 20, 60)


class PowerUpType(Enum):
    """道具类型"""
    DOUBLE_FIRE = 1  # 双发火力
    SHIELD = 2       # 护盾


@dataclass
class GameState:
    """游戏状态"""
    score: int = 0
    lives: int = 3
    wave: int = 1
    wave_timer: int = 0
    wave_interval: int = 1800  # 30秒 * 60fps
    game_over: bool = False
    paused: bool = False


def create_player_surface():
    """动态生成玩家飞船图片"""
    surface = pygame.Surface((40, 50), pygame.SRCALPHA)
    # 飞船主体（三角形）
    points = [(20, 0), (0, 40), (20, 35), (40, 40)]
    pygame.draw.polygon(surface, CYAN, points)
    pygame.draw.polygon(surface, WHITE, points, 2)
    # 驾驶舱
    pygame.draw.circle(surface, BLUE, (20, 20), 6)
    # 引擎火焰
    flame_points = [(10, 42), (20, 55), (30, 42)]
    pygame.draw.polygon(surface, ORANGE, flame_points)
    return surface


def create_enemy_surface(enemy_type=1):
    """动态生成敌机图片"""
    surface = pygame.Surface((35, 35), pygame.SRCALPHA)
    if enemy_type == 1:
        # 直线型敌机 - 菱形
        points = [(17, 0), (35, 17), (17, 35), (0, 17)]
        pygame.draw.polygon(surface, RED, points)
        pygame.draw.polygon(surface, YELLOW, points, 2)
        # 核心
        pygame.draw.circle(surface, ORANGE, (17, 17), 8)
    else:
        # 斜线型敌机 - 六角形
        center = (17, 17)
        radius = 16
        points = []
        for i in range(6):
            angle = math.pi / 3 * i - math.pi / 2
            x = center[0] + radius * math.cos(angle)
            y = center[1] + radius * math.sin(angle)
            points.append((x, y))
        pygame.draw.polygon(surface, MAGENTA, points)
        pygame.draw.polygon(surface, WHITE, points, 2)
        # 核心
        pygame.draw.circle(surface, RED, (17, 17), 6)
    return surface


def create_bullet_surface(is_player=True):
    """动态生成子弹图片"""
    if is_player:
        surface = pygame.Surface((6, 16), pygame.SRCALPHA)
        pygame.draw.rect(surface, YELLOW, (0, 0, 6, 16))
        pygame.draw.rect(surface, WHITE, (2, 0, 2, 16))
    else:
        surface = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(surface, RED, (5, 5), 5)
        pygame.draw.circle(surface, ORANGE, (5, 5), 3)
    return surface


def create_powerup_surface(powerup_type):
    """动态生成道具图片"""
    surface = pygame.Surface((30, 30), pygame.SRCALPHA)
    if powerup_type == PowerUpType.DOUBLE_FIRE:
        # 双发火力 - 绿色闪电
        pygame.draw.circle(surface, GREEN, (15, 15), 14)
        pygame.draw.circle(surface, WHITE, (15, 15), 14, 2)
        # 绘制闪电
        lightning = [(15, 5), (10, 15), (18, 15), (12, 25)]
        pygame.draw.lines(surface, YELLOW, False, lightning, 3)
    else:
        # 护盾 - 蓝色盾牌
        pygame.draw.circle(surface, BLUE, (15, 15), 14)
        pygame.draw.circle(surface, CYAN, (15, 15), 14, 2)
        # 绘制盾牌
        shield_rect = pygame.Rect(8, 8, 14, 18)
        pygame.draw.arc(surface, WHITE, shield_rect, 0, math.pi, 3)
    return surface


def create_star_surface():
    """动态生成星星背景"""
    surface = pygame.Surface((2, 2), pygame.SRCALPHA)
    pygame.draw.circle(surface, WHITE, (1, 1), 1)
    return surface


def create_explosion_surface(size):
    """动态生成爆炸效果"""
    surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
    colors = [YELLOW, ORANGE, RED]
    for i, color in enumerate(colors):
        r = size - i * size // 3
        pygame.draw.circle(surface, color, (size, size), r)
    return surface


def generate_sounds():
    """动态生成音效 - 使用简单的 beep 音效"""
    sounds = {}
    
    # 创建简单的 beep 音效
    def create_beep_sound(frequency=440, duration_ms=100, volume=0.3):
        """使用 pygame 的混音器创建简单的 beep 音"""
        # 生成简单的方波音效
        sample_rate = 22050
        samples = bytearray()
        period = int(sample_rate / frequency)
        for i in range(int(sample_rate * duration_ms / 1000)):
            # 方波
            value = 127 if (i % period) < (period // 2) else 0
            samples.append(value)
        return pygame.mixer.Sound(buffer=bytes(samples))
    
    try:
        # 射击音效 - 高频短音
        sounds['shoot'] = create_beep_sound(800, 80, 0.3)
        sounds['shoot'].set_volume(0.3)
        
        # 爆炸音效 - 低频音
        sounds['explosion'] = create_beep_sound(200, 200, 0.4)
        sounds['explosion'].set_volume(0.4)
        
        # 道具音效 - 中频音
        sounds['powerup'] = create_beep_sound(600, 150, 0.3)
        sounds['powerup'].set_volume(0.3)
    except Exception:
        # 如果音频生成失败，使用空声音
        sounds['shoot'] = pygame.mixer.Sound(buffer=bytes(100))
        sounds['explosion'] = pygame.mixer.Sound(buffer=bytes(100))
        sounds['powerup'] = pygame.mixer.Sound(buffer=bytes(100))
    
    return sounds


class Player(pygame.sprite.Sprite):
    """玩家飞船类"""
    
    def __init__(self, sounds):
        super().__init__()
        self.original_image = create_player_surface()
        self.image = self.original_image
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 10
        
        self.speed = 8
        self.shoot_delay = 200  # 射击间隔（毫秒）
        self.last_shot = 0
        self.sounds = sounds
        
        # 道具状态
        self.double_fire = False
        self.double_fire_timer = 0
        self.shield = False
        self.shield_timer = 0
        self.invincible = False
        self.invincible_timer = 0
        
        # 护盾动画
        self.shield_surface = pygame.Surface((60, 60), pygame.SRCALPHA)
        pygame.draw.circle(self.shield_surface, (100, 200, 255, 100), (30, 30), 28)
        pygame.draw.circle(self.shield_surface, CYAN, (30, 30), 28, 2)
    
    def update(self):
        """更新玩家状态"""
        keys = pygame.key.get_pressed()
        
        # 左右移动
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        
        # 限制在屏幕内
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        
        # 更新道具状态
        current_time = pygame.time.get_ticks()
        
        if self.double_fire and current_time - self.double_fire_timer > 10000:  # 10秒
            self.double_fire = False
        
        if self.shield and current_time - self.shield_timer > 8000:  # 8秒
            self.shield = False
        
        if self.invincible and current_time - self.invincible_timer > 2000:  # 2秒无敌
            self.invincible = False
            self.image = self.original_image
        
        # 无敌闪烁效果
        if self.invincible:
            if (current_time // 100) % 2 == 0:
                self.image = self.original_image
            else:
                self.image = pygame.Surface((40, 50), pygame.SRCALPHA)
    
    def shoot(self, all_sprites, bullets):
        """发射子弹"""
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot > self.shoot_delay:
            self.last_shot = current_time
            self.sounds['shoot'].play()
            
            if self.double_fire:
                # 双发子弹
                bullet1 = Bullet(self.rect.left + 5, self.rect.top, -1, True)
                bullet2 = Bullet(self.rect.right - 5, self.rect.top, -1, True)
                all_sprites.add(bullet1, bullet2)
                bullets.add(bullet1, bullet2)
            else:
                # 单发子弹
                bullet = Bullet(self.rect.centerx, self.rect.top, -1, True)
                all_sprites.add(bullet)
                bullets.add(bullet)
    
    def activate_double_fire(self):
        """激活双发火力"""
        self.double_fire = True
        self.double_fire_timer = pygame.time.get_ticks()
    
    def activate_shield(self):
        """激活护盾"""
        self.shield = True
        self.shield_timer = pygame.time.get_ticks()
    
    def hit(self):
        """被击中"""
        if self.shield:
            self.shield = False
            self.invincible = True
            self.invincible_timer = pygame.time.get_ticks()
            return False  # 没死
        elif not self.invincible:
            self.invincible = True
            self.invincible_timer = pygame.time.get_ticks()
            return True  # 扣血
        return False
    
    def draw_shield(self, surface):
        """绘制护盾"""
        if self.shield:
            shield_rect = self.shield_surface.get_rect(center=self.rect.center)
            surface.blit(self.shield_surface, shield_rect)


class Bullet(pygame.sprite.Sprite):
    """子弹类"""
    
    def __init__(self, x, y, direction, is_player=True):
        super().__init__()
        self.image = create_bullet_surface(is_player)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = 12 if is_player else 5
        self.direction = direction  # -1 向上, 1 向下
        self.is_player = is_player
    
    def update(self):
        """更新子弹位置"""
        self.rect.y += self.speed * self.direction
        
        # 移除屏幕外的子弹
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    """敌机类"""
    
    def __init__(self, wave, enemy_type=1):
        super().__init__()
        self.enemy_type = enemy_type
        self.image = create_enemy_surface(enemy_type)
        self.rect = self.image.get_rect()
        
        # 随机位置从顶部出现
        self.rect.x = random.randint(50, SCREEN_WIDTH - 50)
        self.rect.y = -50
        
        # 根据波次增加速度
        base_speed = 2 + wave * 0.3
        self.speed_y = random.uniform(base_speed, base_speed + 2)
        
        if enemy_type == 2:
            # 斜线型敌机
            self.speed_x = random.choice([-1, 1]) * random.uniform(1, 3)
        else:
            self.speed_x = 0
        
        self.health = 1 + wave // 3
        self.score_value = 10 * enemy_type + wave * 5
    
    def update(self):
        """更新敌机位置"""
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x
        
        # 斜线型敌机碰到边缘反弹
        if self.enemy_type == 2:
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.speed_x *= -1
        
        # 移除屏幕底部的敌机
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
            return True  # 表示敌机穿过了底线
        return False


class PowerUp(pygame.sprite.Sprite):
    """道具类"""
    
    def __init__(self, x, y, powerup_type):
        super().__init__()
        self.powerup_type = powerup_type
        self.image = create_powerup_surface(powerup_type)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = 3
    
    def update(self):
        """更新道具位置"""
        self.rect.y += self.speed
        
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Explosion(pygame.sprite.Sprite):
    """爆炸效果类"""
    
    def __init__(self, x, y, size=30):
        super().__init__()
        self.images = []
        for i in range(3):
            img = create_explosion_surface(size - i * 8)
            self.images.append(img)
        self.image = self.images[0]
        self.rect = self.image.get_rect(center=(x, y))
        self.frame = 0
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 50
    
    def update(self):
        """更新爆炸动画"""
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame >= len(self.images):
                self.kill()
            else:
                self.image = self.images[self.frame]


class StarField:
    """星空背景类"""
    
    def __init__(self, num_stars=100):
        self.stars = []
        for _ in range(num_stars):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            speed = random.uniform(0.5, 3)
            brightness = random.randint(100, 255)
            self.stars.append({
                'x': x, 'y': y, 
                'speed': speed, 
                'brightness': brightness
            })
        self.surface = create_star_surface()
    
    def update(self):
        """更新星空"""
        for star in self.stars:
            star['y'] += star['speed']
            if star['y'] > SCREEN_HEIGHT:
                star['y'] = 0
                star['x'] = random.randint(0, SCREEN_WIDTH)
    
    def draw(self, surface):
        """绘制星空"""
        for star in self.stars:
            color = (star['brightness'], star['brightness'], star['brightness'])
            pygame.draw.circle(surface, color, 
                             (int(star['x']), int(star['y'])), 1)


class Game:
    """游戏主类"""
    
    def __init__(self):
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("太空防御 - Space Defense")
        self.clock = pygame.time.Clock()
        
        # 生成音效
        self.sounds = generate_sounds()
        
        # 游戏状态
        self.state = GameState()
        
        # 创建精灵组
        self.all_sprites = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        
        # 创建玩家
        self.player = Player(self.sounds)
        self.all_sprites.add(self.player)
        
        # 星空背景
        self.starfield = StarField(150)
        
        # 字体
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        # 生成第一波敌人
        self.spawn_wave()
    
    def spawn_wave(self):
        """生成一波敌人"""
        num_enemies = 5 + self.state.wave * 2
        for i in range(num_enemies):
            enemy_type = 1 if random.random() > 0.3 else 2
            enemy = Enemy(self.state.wave, enemy_type)
            # 错开出现时间
            enemy.rect.y = -50 - i * 60
            self.all_sprites.add(enemy)
            self.enemies.add(enemy)
    
    def spawn_powerup(self, x, y):
        """随机生成道具"""
        if random.random() < 0.15:  # 15%概率
            powerup_type = random.choice(list(PowerUpType))
            powerup = PowerUp(x, y, powerup_type)
            self.all_sprites.add(powerup)
            self.powerups.add(powerup)
    
    def create_explosion(self, x, y, size=30):
        """创建爆炸效果"""
        explosion = Explosion(x, y, size)
        self.all_sprites.add(explosion)
        self.explosions.add(explosion)
        self.sounds['explosion'].play()
    
    def handle_events(self):
        """处理输入事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                if event.key == pygame.K_p:
                    self.state.paused = not self.state.paused
                
                if event.key == pygame.K_r and self.state.game_over:
                    self.reset_game()
                
                if event.key == pygame.K_SPACE and not self.state.paused and not self.state.game_over:
                    self.player.shoot(self.all_sprites, self.bullets)
        
        # 持续射击（按住空格）
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and not self.state.paused and not self.state.game_over:
            self.player.shoot(self.all_sprites, self.bullets)
        
        return True
    
    def update(self):
        """更新游戏逻辑"""
        if self.state.paused or self.state.game_over:
            return

        # 更新波次计时器
        self.state.wave_timer += 1
        if self.state.wave_timer >= self.state.wave_interval:
            self.state.wave_timer = 0
            self.state.wave += 1
            self.spawn_wave()

        # 更新星空
        self.starfield.update()

        # 更新所有精灵
        self.all_sprites.update()

        # 检查敌机是否穿过底线 - 使用list复制避免漏检
        for enemy in list(self.enemies):
            if enemy.rect.top > SCREEN_HEIGHT:
                enemy.kill()
                self.state.lives -= 1
                if self.state.lives <= 0:
                    self.state.game_over = True

        # 碰撞检测：子弹击中敌机 - 使用spritecollide逐个检测
        for bullet in self.bullets:
            hit_enemies = pygame.sprite.spritecollide(bullet, self.enemies, False, pygame.sprite.collide_circle)
            for enemy in hit_enemies:
                bullet.kill()
                enemy.health -= 1
                if enemy.health <= 0:
                    self.create_explosion(enemy.rect.centerx, enemy.rect.centery)
                    self.state.score += enemy.score_value
                    self.spawn_powerup(enemy.rect.centerx, enemy.rect.centery)
                    enemy.kill()
                break  # 一颗子弹只打一个敌机

        # 碰撞检测：玩家吃到道具
        powerup_hits = pygame.sprite.spritecollide(self.player, self.powerups,
                                                    True, pygame.sprite.collide_circle)
        for powerup in powerup_hits:
            self.sounds['powerup'].play()
            if powerup.powerup_type == PowerUpType.DOUBLE_FIRE:
                self.player.activate_double_fire()
            elif powerup.powerup_type == PowerUpType.SHIELD:
                self.player.activate_shield()
            self.state.score += 50

        # 碰撞检测：敌机撞到玩家
        enemy_hits = pygame.sprite.spritecollide(self.player, self.enemies,
                                                  True, pygame.sprite.collide_circle)
        for enemy in enemy_hits:
            self.create_explosion(enemy.rect.centerx, enemy.rect.centery)
            if self.player.hit():
                self.state.lives -= 1
                if self.state.lives <= 0:
                    self.state.game_over = True
    
    def draw(self):
        """绘制游戏画面"""
        # 绘制背景
        self.screen.fill(DARK_BLUE)
        self.starfield.draw(self.screen)
        
        # 绘制所有精灵
        self.all_sprites.draw(self.screen)
        
        # 绘制玩家护盾
        self.player.draw_shield(self.screen)
        
        # 绘制UI
        self.draw_ui()
        
        # 绘制暂停/游戏结束界面
        if self.state.paused:
            self.draw_pause_screen()
        elif self.state.game_over:
            self.draw_game_over_screen()
        
        pygame.display.flip()
    
    def draw_ui(self):
        """绘制用户界面"""
        # 分数
        score_text = self.font_medium.render(f"分数: {self.state.score}", 
                                             True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # 生命
        lives_text = self.font_medium.render(f"生命: {self.state.lives}", 
                                             True, WHITE)
        self.screen.blit(lives_text, (10, 50))
        
        # 波次
        wave_text = self.font_medium.render(f"波次: {self.state.wave}", 
                                            True, YELLOW)
        self.screen.blit(wave_text, (SCREEN_WIDTH - 150, 10))
        
        # 下一波倒计时
        time_left = max(0, (self.state.wave_interval - self.state.wave_timer) // 60)
        timer_text = self.font_small.render(f"下一波: {time_left}s", 
                                            True, CYAN)
        self.screen.blit(timer_text, (SCREEN_WIDTH - 150, 50))
        
        # 道具状态
        y_offset = 90
        if self.player.double_fire:
            power_text = self.font_small.render("双发火力", True, GREEN)
            self.screen.blit(power_text, (10, y_offset))
            y_offset += 25
        if self.player.shield:
            power_text = self.font_small.render("护盾激活", True, BLUE)
            self.screen.blit(power_text, (10, y_offset))
    
    def draw_pause_screen(self):
        """绘制暂停界面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font_large.render("暂 停", True, YELLOW)
        text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(pause_text, text_rect)
        
        hint_text = self.font_small.render("按 P 继续", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(hint_text, hint_rect)
    
    def draw_game_over_screen(self):
        """绘制游戏结束界面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        over_text = self.font_large.render("游戏结束", True, RED)
        text_rect = over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(over_text, text_rect)
        
        score_text = self.font_medium.render(f"最终得分: {self.state.score}", 
                                             True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
        self.screen.blit(score_text, score_rect)
        
        wave_text = self.font_medium.render(f"到达波次: {self.state.wave}", 
                                            True, YELLOW)
        wave_rect = wave_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(wave_text, wave_rect)
        
        restart_text = self.font_small.render("按 R 重新开始", True, CYAN)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(restart_text, restart_rect)
    
    def reset_game(self):
        """重置游戏"""
        self.state = GameState()
        
        # 清空精灵组
        self.all_sprites.empty()
        self.bullets.empty()
        self.enemies.empty()
        self.powerups.empty()
        self.explosions.empty()
        
        # 重新创建玩家
        self.player = Player(self.sounds)
        self.all_sprites.add(self.player)
        
        # 生成第一波敌人
        self.spawn_wave()
    
    def run(self):
        """游戏主循环"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
