# -*- coding: utf-8 -*-
"""
Neon Breaker — 突擊步槍
標準自動武器，射速快、傷害中等、無穿透。
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame
from pygame.math import Vector2

from src.weapons.weapon_base import Weapon
from src.weapons.projectile import Projectile

if TYPE_CHECKING:
    from src.graphics.sprite_factory import SpriteFactory


class AssaultRifle(Weapon):
    """
    突擊步槍 — Astra 的預設武器。

    射擊模式：單發直射
    特性：高射速、中等傷害、無穿透
    """

    def __init__(self) -> None:
        """從全域設定載入突擊步槍參數。"""
        super().__init__("assault_rifle")

    def fire(
        self,
        pos: Vector2,
        direction: float,
        bullet_group: pygame.sprite.Group,
        sprite_factory: SpriteFactory,
        **kwargs: Any,
    ) -> None:
        """
        發射單發子彈。

        參數:
            pos:            槍口位置
            direction:      射擊方向（1.0=右, -1.0=左）
            bullet_group:   子彈精靈群組
            sprite_factory: 精靈工廠
        """
        # 檢查冷卻
        if not self.can_fire():
            return

        # 計算子彈速度向量
        speed_x: float = self.bullet_speed * direction
        if "parent_vel" in kwargs:
            speed_x += kwargs["parent_vel"].x
        vel = Vector2(speed_x, 0)

        # 建立標準投射物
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
            sprite_name="bullet_neon_blue",
        )

        # 加入群組
        bullet_group.add(bullet)

        # 重設冷卻計時器
        self.cooldown_timer = self.cooldown
