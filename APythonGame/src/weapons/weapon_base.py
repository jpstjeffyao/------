# -*- coding: utf-8 -*-
"""
Neon Breaker — 武器基礎類別
所有武器的抽象基底類別，定義共用介面與冷卻邏輯。
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

import pygame
from pygame.math import Vector2

from src.settings import WEAPONS
from src.graphics.colors import COLOR_MAP

if TYPE_CHECKING:
    from src.graphics.sprite_factory import SpriteFactory

# 預設動畫幀速率（秒/幀）
_DEFAULT_FRAME_RATE: float = 0.1


class Weapon:
    """
    武器基底類別。

    管理射擊冷卻、傷害數值、子彈屬性以及升級機制。
    所有具體武器（步槍、電漿砲等）皆繼承此類別並覆寫 fire()。
    """

    def __init__(self, weapon_key: str) -> None:
        """
        初始化武器。

        參數:
            weapon_key: 武器設定鍵名（對應 settings.WEAPONS 的鍵）
        """
        # 從全域設定載入武器參數
        config: dict[str, Any] = WEAPONS[weapon_key]
        self.config: dict[str, Any] = config

        # === 基本屬性 ===
        self.weapon_key: str = weapon_key              # 武器識別鍵
        self.name: str = config["name"]                # 顯示名稱（中文）
        self.damage: int = config["damage"]            # 基礎傷害值
        self.fire_rate: float = config["fire_rate"]    # 每秒射擊次數
        self.bullet_speed: int = config["bullet_speed"]  # 子彈飛行速度
        self.bullet_size: tuple[int, int] = config["bullet_size"]  # 子彈尺寸
        self.bullet_lifetime: float = config["bullet_lifetime"]    # 子彈存活時間
        self.pattern: str = config["pattern"]          # 射擊模式
        self.spread: float = config.get("spread", 0)   # 散射角度（度）
        self.piercing: int = config.get("piercing", 0)  # 穿透次數
        self.color_key: str = config["color_key"]      # 子彈顏色鍵名

        # === 冷卻系統 ===
        self.cooldown: float = 1.0 / self.fire_rate    # 兩次射擊間的最小間隔（秒）
        self.cooldown_timer: float = 0.0               # 當前冷卻剩餘時間

        # === 升級系統 ===
        self.level: int = 1                            # 武器等級（初始為 1）

    # ------------------------------------------------------------------
    # 公開方法
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """
        每幀更新：遞減冷卻計時器。

        參數:
            dt: 上一幀經過的時間（秒）
        """
        if self.cooldown_timer > 0:
            self.cooldown_timer -= dt

    def can_fire(self) -> bool:
        """
        判斷武器是否可以射擊（冷卻結束）。

        回傳:
            True 表示可以射擊
        """
        return self.cooldown_timer <= 0

    def fire(
        self,
        pos: Vector2,
        direction: float,
        bullet_group: pygame.sprite.Group,
        sprite_factory: SpriteFactory,
        **kwargs: Any,
    ) -> None:
        """
        發射子彈。子類別需覆寫此方法以實作特定射擊邏輯。

        參數:
            pos:            射擊起點（槍口位置）
            direction:      射擊方向（1.0=右, -1.0=左）
            bullet_group:   子彈所屬的精靈群組
            sprite_factory: 精靈工廠（取得子彈圖像用）
            **kwargs:       額外參數（如敵人群組等）
        """
        # 基底類別僅重設冷卻；具體子彈生成由子類別處理
        self.cooldown_timer = self.cooldown

    def upgrade(self) -> None:
        """
        升級武器：等級 +1，傷害提升 10%。
        """
        self.level += 1
        # 每級傷害增加 10%（以原始傷害為基底）
        self.damage = int(self.config["damage"] * (1.0 + 0.1 * (self.level - 1)))

    def get_color(self) -> tuple[int, int, int]:
        """
        取得此武器對應的 RGB 顏色。

        回傳:
            RGB 顏色元組
        """
        return COLOR_MAP.get(self.color_key, (255, 255, 255))

    # ------------------------------------------------------------------
    # 輔助方法
    # ------------------------------------------------------------------

    def _apply_spread(self, base_angle: float) -> float:
        """
        在基礎角度上加入隨機散射。

        參數:
            base_angle: 基礎射擊角度（弧度）

        回傳:
            加入散射後的角度
        """
        if self.spread <= 0:
            return base_angle
        import random
        offset = random.uniform(-self.spread, self.spread)
        return base_angle + math.radians(offset)

    def __repr__(self) -> str:
        return f"<Weapon '{self.name}' Lv{self.level} dmg={self.damage}>"
