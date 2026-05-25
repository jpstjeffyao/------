# -*- coding: utf-8 -*-
"""
Neon Breaker — 飛彈發射器
發射追蹤飛彈，自動鎖定最近敵人，命中後產生爆炸。
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Optional

import pygame
from pygame.math import Vector2

from src.weapons.weapon_base import Weapon
from src.weapons.projectile import HomingProjectile

if TYPE_CHECKING:
    from src.graphics.sprite_factory import SpriteFactory


class MissileLauncher(Weapon):
    """
    飛彈發射器 — 智慧追蹤武器。

    射擊模式：追蹤飛彈
    特性：飛彈自動追蹤最近敵人、命中後爆炸
    """

    def __init__(self) -> None:
        """從全域設定載入飛彈發射器參數。"""
        super().__init__("missile_launcher")
        # 飛彈專屬參數
        self.homing_strength: float = self.config.get("homing_strength", 3.0)
        self.explosion_radius: int = self.config.get("explosion_radius", 15)

    def fire(
        self,
        pos: Vector2,
        direction: float,
        bullet_group: pygame.sprite.Group,
        sprite_factory: SpriteFactory,
        **kwargs: Any,
    ) -> None:
        """
        發射追蹤飛彈。

        參數:
            pos:            槍口位置
            direction:      射擊方向（1.0=右, -1.0=左）
            bullet_group:   子彈精靈群組
            sprite_factory: 精靈工廠
            **kwargs:
                enemy_group: 敵人精靈群組（用於尋找追蹤目標）
        """
        # 檢查冷卻
        if not self.can_fire():
            return

        # 計算初始速度（飛彈朝射擊方向發射）
        speed_x: float = self.bullet_speed * direction
        vel = Vector2(speed_x, 0)

        # 從敵人群組中尋找最近的目標
        enemy_group: Optional[pygame.sprite.Group] = kwargs.get("enemy_group")
        target: Optional[pygame.sprite.Sprite] = self._find_nearest_target(pos, enemy_group)

        # 建立追蹤飛彈
        missile = HomingProjectile(
            pos=Vector2(pos),
            vel=vel,
            damage=self.damage,
            lifetime=self.bullet_lifetime,
            size=self.bullet_size,
            color=self.get_color(),
            homing_strength=self.homing_strength,
            target=target,
            piercing=self.piercing,
            owner="player",
            sprite_factory=sprite_factory,
            sprite_name="bullet_missile",
            explosion_radius=self.explosion_radius,
        )

        # 加入群組
        bullet_group.add(missile)

        # 重設冷卻
        self.cooldown_timer = self.cooldown

    # ------------------------------------------------------------------
    # 私有輔助方法
    # ------------------------------------------------------------------

    @staticmethod
    def _find_nearest_target(
        pos: Vector2,
        enemy_group: Optional[pygame.sprite.Group],
    ) -> Optional[pygame.sprite.Sprite]:
        """
        在敵人群組中尋找距離最近的敵人。

        參數:
            pos:         射擊起點
            enemy_group: 敵人精靈群組

        回傳:
            最近的敵人精靈，若無敵人則回傳 None
        """
        if enemy_group is None or len(enemy_group) == 0:
            return None

        nearest: Optional[pygame.sprite.Sprite] = None
        min_dist_sq: float = float("inf")

        for enemy in enemy_group:
            # 計算距離平方（避免開根號以提升效能）
            enemy_pos = Vector2(enemy.rect.centerx, enemy.rect.centery)
            dist_sq: float = (enemy_pos - pos).length_squared()
            if dist_sq < min_dist_sq:
                min_dist_sq = dist_sq
                nearest = enemy

        return nearest
