# -*- coding: utf-8 -*-
"""
Neon Breaker — EVE Guardian Boss
第二關 Boss：浮游 AI 核心，擅長幾何彈幕與瞬移。
"""
import pygame
import math
import random
from src.entities.boss import Boss
from src.weapons.projectile import Projectile
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT

class EveGuardian(Boss):
    def __init__(self, x: float, y: float, config: dict, sprite_factory, bullet_group, effect_group):
        super().__init__(x, y, config, sprite_factory, "eve_guardian", bullet_group, effect_group)
        self.time_alive = 0.0
        self.target_pos = pygame.math.Vector2(x, y)
        self.spiral_angle = 0.0
        
    def _move(self, dt: float):
        """平滑移動到目標位置"""
        self.time_alive += dt
        
        # Lerp 到 target_pos
        self.pos += (self.target_pos - self.pos) * 2 * dt
        
        # 加上浮動
        self.pos.y += math.sin(self.time_alive * 4) * 0.5

    def _phase1_attack(self, dt: float, player):
        """Phase 1: 圓形彈幕"""
        self.timer_1 += dt
        if self.timer_1 > 2.0:
            self.timer_1 = 0
            self._fire_burst(16)

    def _phase2_attack(self, dt: float, player):
        """Phase 2: 瞬移 + 瞄準三連發"""
        self.timer_1 += dt
        if self.timer_1 > 3.0:
            self.timer_1 = 0
            # 隨機選擇新位置
            nx = random.randint(150, 300)
            ny = random.randint(50, 130)
            self.target_pos = pygame.math.Vector2(nx, ny)
            
        self.timer_2 += dt
        if self.timer_2 > 1.5:
            self.timer_2 = 0
            self._fire_aimed(player)

    def _phase3_attack(self, dt: float, player):
        """Phase 3: 螺旋彈幕"""
        self.timer_1 += dt
        if self.timer_1 > 0.2:  # 連續發射
            self.timer_1 = 0
            self._fire_spiral()
            
        self.timer_2 += dt
        if self.timer_2 > 5.0:
            self.timer_2 = 0
            # 隨機移動
            nx = random.randint(150, 300)
            ny = random.randint(50, 130)
            self.target_pos = pygame.math.Vector2(nx, ny)

    def _fire_burst(self, count: int):
        bullet_img = self.sprite_factory.get("bullet_neon_pink")
        for i in range(count):
            angle = (2 * math.pi / count) * i
            vel = pygame.math.Vector2(math.cos(angle), math.sin(angle)) * 100
            p = Projectile(self.pos, vel, 15, 5.0, 0, bullet_img, owner='enemy')
            self.bullet_group.add(p)

    def _fire_aimed(self, player):
        """朝玩家發射 3 發散彈"""
        bullet_img = self.sprite_factory.get("bullet_plasma")
        direction = (player.pos - self.pos).normalize()
        base_angle = math.atan2(direction.y, direction.x)
        
        for offset in [-0.2, 0, 0.2]:
            angle = base_angle + offset
            vel = pygame.math.Vector2(math.cos(angle), math.sin(angle)) * 150
            p = Projectile(self.pos, vel, 20, 4.0, 0, bullet_img, owner='enemy')
            self.bullet_group.add(p)
            
    def _fire_spiral(self):
        """發射旋轉的彈幕"""
        self.spiral_angle += 0.5  # 旋轉速度
        bullet_img = self.sprite_factory.get("bullet_neon_pink")
        
        # 雙向螺旋
        for offset in [0, math.pi]:
            angle = self.spiral_angle + offset
            vel = pygame.math.Vector2(math.cos(angle), math.sin(angle)) * 120
            p = Projectile(self.pos, vel, 10, 4.0, 0, bullet_img, owner='enemy')
            self.bullet_group.add(p)
