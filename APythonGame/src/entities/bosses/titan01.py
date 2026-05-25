# -*- coding: utf-8 -*-
"""
Neon Breaker — Titan-01 Boss
第一關 Boss：大型機甲，擁有飛彈與雷射攻擊。
"""
import pygame
import math
import random
from src.entities.boss import Boss
from src.weapons.projectile import Projectile

class Titan01(Boss):
    def __init__(self, x: float, y: float, config: dict, sprite_factory, bullet_group, effect_group):
        super().__init__(x, y, config, sprite_factory, "titan01", bullet_group, effect_group)
        self.base_y = y
        self.time_alive = 0.0
        self.vel.x = 30  # 初始移動速度
        
    def _move(self, dt: float):
        """在畫面上方左右緩慢漂浮"""
        self.time_alive += dt
        self.pos.x += self.vel.x * dt
        self.pos.y = self.base_y + math.sin(self.time_alive * 2) * 10
        
        # 簡單的螢幕邊界反彈 (邏輯座標)
        if self.pos.x > 280:
            self.vel.x = -abs(self.vel.x)
        elif self.pos.x < 180:
            self.vel.x = abs(self.vel.x)

    def _phase1_attack(self, dt: float, player):
        """Phase 1: 定期發射飛彈"""
        self.timer_1 += dt
        if self.timer_1 > 3.0:
            self.timer_1 = 0
            self._fire_missiles(player, count=3)

    def _phase2_attack(self, dt: float, player):
        """Phase 2: 飛彈增多 + 雷射掃射"""
        self.timer_1 += dt
        if self.timer_1 > 2.5:
            self.timer_1 = 0
            self._fire_missiles(player, count=5)
            
        self.timer_2 += dt
        if self.timer_2 > 4.0:
            self.timer_2 = 0
            self._fire_laser(player)

    def _phase3_attack(self, dt: float, player):
        """Phase 3: 加速 + 爆發圓形彈幕"""
        self.timer_1 += dt
        if self.timer_1 > 2.0:
            self.timer_1 = 0
            self._fire_missiles(player, count=5)
            
        self.timer_2 += dt
        if self.timer_2 > 2.5:
            self.timer_2 = 0
            self._fire_burst()

    def _fire_missiles(self, player, count: int):
        """扇形發射飛彈"""
        bullet_img = self.sprite_factory.get("bullet_missile")
        base_angle = math.pi / 2  # 往下
        spread = math.pi / 3      # 擴散角
        
        for i in range(count):
            angle = base_angle - spread/2 + (spread/(max(1, count-1))) * i
            vel = pygame.math.Vector2(math.cos(angle), math.sin(angle)) * 100
            
            p = Projectile(self.pos, vel, 15, 5.0, 0, bullet_img, owner='enemy')
            self.bullet_group.add(p)

    def _fire_laser(self, player):
        """發射穿透雷射"""
        bullet_img = self.sprite_factory.get("bullet_beam")
        dir_vec = (player.pos - self.pos).normalize()
        vel = dir_vec * 300
        p = Projectile(self.pos, vel, 20, 2.0, 99, bullet_img, owner='enemy')
        self.bullet_group.add(p)

    def _fire_burst(self):
        """圓形彈幕"""
        bullet_img = self.sprite_factory.get("bullet_neon_pink")
        count = 12
        for i in range(count):
            angle = (2 * math.pi / count) * i
            vel = pygame.math.Vector2(math.cos(angle), math.sin(angle)) * 80
            p = Projectile(self.pos, vel, 10, 4.0, 0, bullet_img, owner='enemy')
            self.bullet_group.add(p)
