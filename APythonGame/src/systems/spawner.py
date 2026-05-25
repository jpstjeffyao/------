# -*- coding: utf-8 -*-
"""
Neon Breaker — 實體生成器
負責生成敵人與掉落物。
"""
import pygame
import random
from src.settings import ENEMIES, LOGICAL_WIDTH, GROUND_Y

class Pickup(pygame.sprite.Sprite):
    def __init__(self, x: float, y: float, pickup_type: str, value: int, image: pygame.Surface):
        super().__init__()
        self.pickup_type = pickup_type
        self.value = value
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.base_y = y
        self.time_alive = 0.0
        self.lifetime = 10.0 # 10秒後消失

    def update(self, dt: float):
        self.time_alive += dt
        if self.time_alive >= self.lifetime:
            self.kill()
            return
            
        # 套用重力，讓掉落物掉到地面
        from src.settings import GRAVITY, GROUND_Y
        import math
        
        if not hasattr(self, 'vel_y'):
            self.vel_y = -150  # 稍微往上拋的初速
            
        self.vel_y += GRAVITY * dt
        self.base_y += self.vel_y * dt
        
        # 碰到地面就停下來
        if self.base_y > GROUND_Y - 10:
            self.base_y = GROUND_Y - 10
            self.vel_y = -self.vel_y * 0.5  # 輕微彈跳
            if abs(self.vel_y) < 20:
                self.vel_y = 0
                
        # 加上懸浮的上下浮動視覺效果
        self.pos.y = self.base_y + math.sin(self.time_alive * 5) * 5
        self.rect.center = (int(self.pos.x), int(self.pos.y))

        # 閃爍快消失時
        if self.lifetime - self.time_alive < 3.0:
            if int(self.time_alive * 10) % 2 == 0:
                self.image.set_alpha(100)
            else:
                self.image.set_alpha(255)

class Spawner:
    @staticmethod
    def spawn_enemy(enemy_type: str, x: float, y: float, config: dict, sprite_factory, bullet_group, pickup_group, enemy_group):
        from src.entities.enemies.drone import Drone
        from src.entities.enemies.android import Android
        from src.entities.enemies.sniper import Sniper
        from src.entities.enemies.heavy_mech import HeavyMech

        if enemy_type == "drone":
            enemy = Drone(x, y, config, sprite_factory, bullet_group, pickup_group)
        elif enemy_type == "android":
            enemy = Android(x, y, config, sprite_factory, bullet_group, pickup_group)
        elif enemy_type == "sniper":
            enemy = Sniper(x, y, config, sprite_factory, bullet_group, pickup_group)
        elif enemy_type == "heavy_mech":
            enemy = HeavyMech(x, y, config, sprite_factory, bullet_group, pickup_group)
        else:
            return None
            
        enemy_group.add(enemy)
        return enemy

    @staticmethod
    def spawn_wave_enemy(enemy_type: str, player, sprite_factory, enemy_group):
        """在螢幕外圍生成敵人"""
        if enemy_type not in ENEMIES:
            return None
            
        config = ENEMIES[enemy_type]
        
        # 決定生成位置 (通常在螢幕右側外)
        x = player.pos.x + LOGICAL_WIDTH / 2 + 50
        
        if enemy_type == "drone":
            y = random.uniform(30, 100) # 空中
        elif enemy_type == "sniper":
            y = GROUND_Y - 40 # 高台或地面
        else:
            y = GROUND_Y - 20 # 地面
            
        return Spawner.spawn_enemy(enemy_type, x, y, config, sprite_factory, 
                                   player.game_ref.enemy_bullets, 
                                   player.game_ref.pickups, 
                                   enemy_group)

    @staticmethod
    def spawn_pickup(x: float, y: float, pickup_type: str, sprite_factory, pickup_group):
        if pickup_type == "hp":
            img = sprite_factory.get("pickup_hp")
            val = 20
        else:
            img = sprite_factory.get("pickup_energy")
            val = 50
            
        p = Pickup(x, y, pickup_type, val, img)
        pickup_group.add(p)
        return p
