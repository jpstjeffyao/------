# -*- coding: utf-8 -*-
"""
Neon Breaker — 電漿砲
高傷害、低射速的爆裂型武器，子彈命中或消亡時產生範圍爆炸。
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame
from pygame.math import Vector2

from src.weapons.weapon_base import Weapon
from src.weapons.projectile import Projectile

if TYPE_CHECKING:
    from src.graphics.sprite_factory import SpriteFactory


class PlasmaCannon(Weapon):
    """
    電漿砲 — 爆裂型重武器。

    射擊模式：單發大型電漿球
    特性：低射速、高傷害、命中/消亡時產生範圍爆炸
    """

    def __init__(self) -> None:
        """從全域設定載入電漿砲參數。"""
        super().__init__("plasma_cannon")
        # 電漿砲專屬：爆炸半徑
        self.explosion_radius: int = self.config.get("explosion_radius", 20)

    def fire(
        self,
        pos: Vector2,
        direction: float,
        bullet_group: pygame.sprite.Group,
        sprite_factory: SpriteFactory,
        **kwargs: Any,
    ) -> None:
        """
        發射電漿球。命中或存活時間到期時將產生爆炸。

        參數:
            pos:            槍口位置
            direction:      射擊方向（1.0=右, -1.0=左）
            bullet_group:   子彈精靈群組
            sprite_factory: 精靈工廠
        """
        # 檢查冷卻
        if not self.can_fire():
            return

        # 計算子彈速度
        speed_x: float = self.bullet_speed * direction
        if "parent_vel" in kwargs:
            speed_x += kwargs["parent_vel"].x
        vel = Vector2(speed_x, 0)

        # 建立帶爆炸效果的投射物
        bullet = Projectile(
            pos=Vector2(pos),
            vel=vel,
            damage=self.damage,
            lifetime=self.bullet_lifetime,
            size=self.bullet_size,
            color=self.get_color(),
            piercing=self.piercing,
            owner="player",
            sprite_factory=sprite_factory,
            sprite_name="bullet_plasma",
            explosion_radius=self.explosion_radius,  # 傳入爆炸半徑
            explosion_group=kwargs.get("explosion_group"),
        )

        # 加入群組
        bullet_group.add(bullet)

        # 重設冷卻
        self.cooldown_timer = self.cooldown
