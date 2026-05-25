# -*- coding: utf-8 -*-
"""
Neon Breaker — 突擊機器人
地面單位，連發射擊。
"""
from src.entities.enemy import Enemy

class Android(Enemy):
    def __init__(self, x: float, y: float, config: dict, sprite_factory, bullet_group, pickup_group):
        super().__init__(x, y, config, sprite_factory, "android", bullet_group, pickup_group)
        self.burst_count = 0
        
    def _fire_at(self, player):
        """覆寫射擊，改為連射模式"""
        # 三連發 (由 update 配合 timer 達成，這裡簡單化處理為單發，但間隔較短)
        # 依靠 fire_rate 設定為較高數值 (例如 2.0 代表每秒 2 發)
        super()._fire_at(player)
