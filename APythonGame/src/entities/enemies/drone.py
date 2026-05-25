# -*- coding: utf-8 -*-
"""
Neon Breaker — 無人機敵人
飛行單位，不受重力影響，呈波浪狀上下浮動。
"""
import math
from src.entities.enemy import Enemy

class Drone(Enemy):
    def __init__(self, x: float, y: float, config: dict, sprite_factory, bullet_group, pickup_group):
        super().__init__(x, y, config, sprite_factory, "drone", bullet_group, pickup_group)
        self.base_y = y
        self.time_alive = 0.0

    def _apply_physics(self, dt: float):
        """覆寫物理，取消重力，加入正弦波浮動"""
        self.pos.x += self.vel.x * dt
        
        # 飛行浮動
        self.time_alive += dt
        self.pos.y = self.base_y + math.sin(self.time_alive * 3) * 15
        
    def _chase(self, dt: float, player):
        """追擊時更新 base_y 以緩慢追蹤玩家高度"""
        super()._chase(dt, player)
        
        # 緩慢垂直追蹤
        if player.pos.y < self.base_y - 10:
            self.base_y -= self.speed * 0.5 * dt
        elif player.pos.y > self.base_y + 10:
            self.base_y += self.speed * 0.5 * dt
