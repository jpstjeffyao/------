# -*- coding: utf-8 -*-
"""
Neon Breaker — 重裝單位
高血量，有核心弱點暴露機制。
"""
import pygame
from src.entities.enemy import Enemy
from src.graphics.colors import WARNING_ORANGE

class HeavyMech(Enemy):
    def __init__(self, x: float, y: float, config: dict, sprite_factory, bullet_group, pickup_group):
        super().__init__(x, y, config, sprite_factory, "heavy_mech", bullet_group, pickup_group)
        self.is_weakened = False
        
    def take_damage(self, amount: int):
        # 弱點暴露時受到雙倍傷害
        if self.is_weakened:
            amount *= 2
            
        super().take_damage(amount)
        
        # 血量低於 50% 時暴露弱點
        if self.hp < self.max_hp * 0.5 and not self.is_weakened:
            self.is_weakened = True
            self.speed *= 1.5 # 暴怒加速
            
    def _fire_at(self, player):
        """發射較大且慢的衝擊波子彈"""
        from src.weapons.projectile import Projectile
        direction = (player.pos - self.pos)
        if direction.length() > 0:
            direction = direction.normalize()
            
        vel = direction * 100 
        bullet_image = self.sprite_factory.get("bullet_plasma") # 使用電漿彈圖示代替
        
        bullet = Projectile(self.pos, vel, self.damage, 4.0, 0, bullet_image, owner='enemy')
        self.bullet_group.add(bullet)
        
    def draw(self, surface: pygame.Surface, camera=None):
        super().draw(surface, camera)
        
        # 若暴露弱點，額外繪製警告光芒
        if self.is_weakened:
            draw_pos = self.rect.center
            if camera:
                draw_pos = camera.apply(self.pos)
                
            pygame.draw.circle(surface, WARNING_ORANGE, (int(draw_pos[0]), int(draw_pos[1])), 8, 2)
