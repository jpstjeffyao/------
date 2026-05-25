# -*- coding: utf-8 -*-
"""
Neon Breaker — 粒子特效系統
管理各種爆炸、火花、飛行軌跡等粒子效果。
"""
import pygame
import random
import math
from src.settings import MAX_PARTICLES

class Particle(pygame.sprite.Sprite):
    def __init__(self, pos: tuple[float, float], vel: tuple[float, float], color: tuple[int, int, int], lifetime: float, size: float):
        super().__init__()
        self.pos = pygame.math.Vector2(pos)
        self.vel = pygame.math.Vector2(vel)
        self.color = color
        self.lifetime = max(0.1, lifetime)
        self.age = 0.0
        self.start_size = size
        
        self.image = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (size, size), size)
        self.rect = self.image.get_rect(center=self.pos)

    def update(self, dt: float):
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
            
        self.pos += self.vel * dt
        self.rect.center = self.pos
        
        # 漸漸變小和變透明
        progress = self.age / self.lifetime
        current_size = max(1, int(self.start_size * (1 - progress)))
        alpha = int(255 * (1 - progress))
        
        self.image = pygame.Surface((current_size*2, current_size*2), pygame.SRCALPHA)
        c = (self.color[0], self.color[1], self.color[2], alpha)
        pygame.draw.circle(self.image, c, (current_size, current_size), current_size)


class Fragment(pygame.sprite.Sprite):
    """
    實體碎裂的圖片碎片特效，帶有旋轉、重力與淡出效果。
    """
    def __init__(self, image: pygame.Surface, pos: tuple[float, float], vel: tuple[float, float], lifetime: float):
        super().__init__()
        self.original_image = image
        self.image = image
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.math.Vector2(pos)
        self.vel = pygame.math.Vector2(vel)
        self.lifetime = lifetime
        self.age = 0.0
        self.angle = 0.0
        self.spin = random.uniform(-360, 360)  # 每秒旋轉角度

    def update(self, dt: float):
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
            
        # 受重力影響
        self.vel.y += 500 * dt
        self.pos += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        
        # 旋轉與淡出
        self.angle += self.spin * dt
        progress = self.age / self.lifetime
        alpha = int(255 * (1 - progress))
        
        rotated = pygame.transform.rotate(self.original_image, self.angle)
        rotated.set_alpha(alpha)
        self.image = rotated
        self.rect = self.image.get_rect(center=self.rect.center)



class ParticleEmitter:
    def __init__(self, particle_group: pygame.sprite.Group):
        self.group = particle_group
        
    def emit(self, pos: tuple[float, float], count: int, color: tuple[int, int, int], speed_range: tuple[float, float], lifetime_range: tuple[float, float], size_range: tuple[float, float]):
        """全向散射粒子"""
        for _ in range(count):
            if len(self.group) >= MAX_PARTICLES:
                break
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(*speed_range)
            vel = (math.cos(angle) * speed, math.sin(angle) * speed)
            lifetime = random.uniform(*lifetime_range)
            size = random.uniform(*size_range)
            
            p = Particle(pos, vel, color, lifetime, size)
            self.group.add(p)

    def explosion_particles(self, pos: tuple[float, float], color: tuple[int, int, int]):
        self.emit(pos, 15, color, (50, 150), (0.2, 0.5), (2, 4))
        # 核心白色火花
        self.emit(pos, 5, (255, 255, 255), (20, 80), (0.1, 0.3), (1, 2))

    def hit_particles(self, pos: tuple[float, float], color: tuple[int, int, int]):
        self.emit(pos, 5, color, (30, 80), (0.1, 0.3), (1, 2))

    def death_particles(self, pos: tuple[float, float]):
        self.emit(pos, 20, (255, 107, 53), (40, 120), (0.3, 0.6), (2, 5))
        self.emit(pos, 10, (100, 100, 100), (20, 60), (0.5, 1.0), (3, 6))

    def dash_particles(self, pos: tuple[float, float], direction: int):
        vel_x = -direction * random.uniform(50, 100)
        vel_y = random.uniform(-20, 20)
        p = Particle(pos, (vel_x, vel_y), (0, 240, 255), 0.3, 2)
        self.group.add(p)

    def enemy_death(self, enemy: pygame.sprite.Sprite):
        """敵人死亡時產生爆炸火花與碎片"""
        # 1. 產生原本的爆炸粒子
        self.death_particles(enemy.pos)
        
        # 2. 產生圖像碎片特效
        try:
            w, h = enemy.image.get_size()
            if w > 1 and h > 1:
                # 將圖片切分為 4 塊
                half_w, half_h = w // 2, h // 2
                if half_w > 0 and half_h > 0:
                    for dx in [0, half_w]:
                        for dy in [0, half_h]:
                            rect = pygame.Rect(dx, dy, half_w, half_h)
                            sub_img = enemy.image.subsurface(rect).copy()
                            
                            # 隨機噴飛速度 (往上或往兩側)
                            vel_x = random.uniform(-150, 150)
                            vel_y = random.uniform(-250, -50)
                            
                            # 計算碎片的起始世界座標
                            pos_x = enemy.rect.left + dx + half_w / 2
                            pos_y = enemy.rect.top + dy + half_h / 2
                            
                            frag = Fragment(sub_img, (pos_x, pos_y), (vel_x, vel_y), random.uniform(0.6, 1.2))
                            if len(self.group) < MAX_PARTICLES:
                                self.group.add(frag)
        except Exception:
            pass
