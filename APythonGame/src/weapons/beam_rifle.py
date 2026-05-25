# -*- coding: utf-8 -*-
"""
Neon Breaker — 光束步槍
極高射速的穿透型武器，發射細長光束片段穿透所有敵人。
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame
from pygame.math import Vector2

from src.weapons.weapon_base import Weapon
from src.weapons.projectile import Projectile

if TYPE_CHECKING:
    from src.graphics.sprite_factory import SpriteFactory


class BeamRifle(Weapon):
    """
    光束步槍 — 穿透型精準武器。

    射擊模式：高速光束片段
    特性：極高射速、低單發傷害、穿透所有敵人 (piercing=99)
    """

    def __init__(self) -> None:
        """從全域設定載入光束步槍參數。"""
        super().__init__("beam_rifle")

    def fire(
        self,
        pos: Vector2,
        direction: float,
        bullet_group: pygame.sprite.Group,
        sprite_factory: SpriteFactory,
        **kwargs: Any,
    ) -> None:
        """
        發射光束片段。穿透次數極高，可貫穿所有敵人。

        參數:
            pos:            槍口位置
            direction:      射擊方向（1.0=右, -1.0=左）
            bullet_group:   子彈精靈群組
            sprite_factory: 精靈工廠
        """
        # 檢查冷卻
        if not self.can_fire():
            return

        # 計算光束速度（較快）
        speed_x: float = self.bullet_speed * direction
        vel = Vector2(speed_x, 0)

        # 建立高穿透光束投射物
        beam = Projectile(
            pos=Vector2(pos),
            vel=vel,
            damage=self.damage,
            lifetime=self.bullet_lifetime,
            size=self.bullet_size,
            color=self.get_color(),
            piercing=self.piercing,  # 從設定載入，預設 99
            owner="player",
            sprite_factory=sprite_factory,
            sprite_name="bullet_beam",
        )

        # 加入群組
        bullet_group.add(beam)

        # 重設冷卻
        self.cooldown_timer = self.cooldown
