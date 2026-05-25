# -*- coding: utf-8 -*-
"""
Neon Breaker — 狙擊單位
固定位置，高傷害，射擊前有雷射瞄準線提示。
"""
import pygame
from src.entities.enemy import Enemy, EnemyState
from src.graphics.colors import NEON_PINK, dim_color

class Sniper(Enemy):
    def __init__(self, x: float, y: float, config: dict, sprite_factory, bullet_group, pickup_group):
        super().__init__(x, y, config, sprite_factory, "sniper", bullet_group, pickup_group)
        self.aim_time = config.get("aim_time", 1.5)
        self.is_aiming = False
        self.aim_target_pos = pygame.math.Vector2(0, 0)
        
    def _patrol(self, dt: float):
        """狙擊手不移動"""
        self.vel.x = 0

    def _chase(self, dt: float, player):
        """狙擊手不移動，只需轉向"""
        self.vel.x = 0
        self.facing_right = player.pos.x > self.pos.x

    def _attack(self, dt: float, player):
        """射擊前顯示瞄準線"""
        self.vel.x = 0
        self.facing_right = player.pos.x > self.pos.x
        
        if not self.is_aiming:
            # 開始瞄準
            self.is_aiming = True
            self.shoot_timer = self.aim_time
            self.aim_target_pos = pygame.math.Vector2(player.pos)
            
        else:
            # 正在瞄準，鎖定目標位置 (或緩慢追蹤)
            # 這裡簡單設定為鎖定當下玩家位置
            self.aim_target_pos = pygame.math.Vector2(player.pos)
            
            if self.shoot_timer <= 0:
                # 開火!
                self._fire_at_pos(self.aim_target_pos)
                self.is_aiming = False
                self.shoot_timer = 1.0 / self.fire_rate  # 冷卻

    def _fire_at_pos(self, target_pos: pygame.math.Vector2):
        """朝特定位置開火"""
        from src.weapons.projectile import Projectile
        direction = (target_pos - self.pos)
        if direction.length() > 0:
            direction = direction.normalize()
            
        vel = direction * 400 # 狙擊子彈速度很快
        bullet_image = self.sprite_factory.get("bullet_neon_pink")
        
        bullet = Projectile(self.pos, vel, self.damage, 3.0, 0, bullet_image, owner='enemy')
        self.bullet_group.add(bullet)

    def draw(self, surface: pygame.Surface, camera=None):
        """繪製瞄準線"""
        super().draw(surface, camera)
        
        if self.state == EnemyState.ATTACK and self.is_aiming:
            # 繪製雷射瞄準線
            start_pos = self.pos
            end_pos = self.aim_target_pos
            
            if camera:
                start_pos = pygame.math.Vector2(camera.apply(start_pos))
                end_pos = pygame.math.Vector2(camera.apply(end_pos))
                
            # 線條隨時間變亮/變粗
            alpha = int(255 * (1.0 - self.shoot_timer / self.aim_time))
            color = (NEON_PINK[0], NEON_PINK[1], NEON_PINK[2], alpha)
            
            # 使用透明表面繪製線條
            line_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            pygame.draw.line(line_surf, color, start_pos, end_pos, 2)
            surface.blit(line_surf, (0, 0))
