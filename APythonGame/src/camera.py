# -*- coding: utf-8 -*-
"""
Neon Breaker — 攝影機系統
負責橫向捲軸追蹤、平滑跟隨（Lerp）以及螢幕震動效果。
所有運算都在邏輯座標空間（320×180）中進行。
"""
from __future__ import annotations

import random

import pygame

from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT


class Camera:
    """
    2D 攝影機。

    功能：
    - 平滑跟隨目標（Lerp 插值）
    - 螢幕震動（隨時間衰減的隨機偏移）
    - 世界座標 → 螢幕座標轉換
    """

    def __init__(self) -> None:
        """初始化攝影機位置與震動參數。"""

        # --- 攝影機偏移量（世界座標中攝影機左上角位置）---
        self.offset_x: float = 0.0
        self.offset_y: float = 0.0

        # --- 平滑追蹤參數 ---
        # Lerp 速度，數值越大追蹤越快（0.0~1.0 範圍外的會被 dt 修正）
        self.lerp_speed: float = 5.0

        # --- 螢幕震動參數 ---
        self._shake_intensity: float = 0.0    # 目前震動強度（像素）
        self._shake_duration: float = 0.0     # 震動剩餘時間（秒）
        self._shake_timer: float = 0.0        # 震動已經過時間（秒）
        self._shake_offset_x: float = 0.0     # 目前震動 X 偏移
        self._shake_offset_y: float = 0.0     # 目前震動 Y 偏移

    def follow(self, target: pygame.math.Vector2) -> None:
        """
        設定攝影機中心跟隨目標位置（即時跳轉，不含平滑）。
        通常用於初始化或傳送時的瞬間定位。

        參數:
            target: 目標的世界座標位置（Vector2）
        """
        # 計算讓目標置中所需的攝影機偏移
        self.offset_x = target.x - LOGICAL_WIDTH / 2
        self.offset_y = target.y - LOGICAL_HEIGHT / 2

    def follow_smooth(self, target: pygame.math.Vector2, dt: float) -> None:
        """
        以 Lerp 平滑插值跟隨目標。
        每幀呼叫一次，攝影機會逐漸靠近目標位置。

        參數:
            target: 目標的世界座標位置
            dt:     幀時間差（秒）
        """
        # 計算目標偏移
        target_offset_x: float = target.x - LOGICAL_WIDTH / 2
        target_offset_y: float = target.y - LOGICAL_HEIGHT / 2

        # 使用 Lerp 插值：offset += (target - offset) * speed * dt
        # 確保 lerp 因子不超過 1.0，避免過衝
        lerp_factor: float = min(1.0, self.lerp_speed * dt)
        self.offset_x += (target_offset_x - self.offset_x) * lerp_factor
        self.offset_y += (target_offset_y - self.offset_y) * lerp_factor

    def apply(self, world_pos: pygame.math.Vector2) -> tuple[float, float]:
        """
        將世界座標轉換為螢幕座標（含震動偏移）。

        參數:
            world_pos: 實體的世界座標位置

        回傳:
            (screen_x, screen_y) 螢幕座標元組（float）
        """
        screen_x: float = world_pos.x - self.offset_x + self._shake_offset_x
        screen_y: float = world_pos.y - self.offset_y + self._shake_offset_y
        return (screen_x, screen_y)

    def apply_rect(self, rect: pygame.Rect) -> pygame.Rect:
        """
        將世界座標的 Rect 轉換為螢幕座標的 Rect（含震動偏移）。

        參數:
            rect: 世界座標中的矩形

        回傳:
            新的螢幕座標 Rect
        """
        return pygame.Rect(
            int(rect.x - self.offset_x + self._shake_offset_x),
            int(rect.y - self.offset_y + self._shake_offset_y),
            rect.width,
            rect.height,
        )

    def screen_shake(self, intensity: float, duration: float) -> None:
        """
        觸發螢幕震動效果。

        參數:
            intensity: 震動強度（最大偏移像素數）
            duration:  震動持續時間（秒）
        """
        # 若新的震動比目前殘餘的更強，才覆蓋（避免弱震動覆蓋強震動）
        if intensity >= self._shake_intensity:
            self._shake_intensity = intensity
            self._shake_duration = duration
            self._shake_timer = 0.0

    def update(self, dt: float) -> None:
        """
        更新螢幕震動效果。每幀呼叫一次。

        參數:
            dt: 幀時間差（秒）
        """
        if self._shake_duration > 0.0:
            self._shake_timer += dt

            if self._shake_timer >= self._shake_duration:
                # 震動結束，重置所有震動參數
                self._shake_intensity = 0.0
                self._shake_duration = 0.0
                self._shake_timer = 0.0
                self._shake_offset_x = 0.0
                self._shake_offset_y = 0.0
            else:
                # 計算衰減進度（0.0 → 1.0）
                progress: float = self._shake_timer / self._shake_duration
                # 強度隨時間線性衰減
                current_intensity: float = self._shake_intensity * (1.0 - progress)
                # 產生隨機偏移
                self._shake_offset_x = random.uniform(
                    -current_intensity, current_intensity
                )
                self._shake_offset_y = random.uniform(
                    -current_intensity, current_intensity
                )
        else:
            # 無震動時確保偏移為零
            self._shake_offset_x = 0.0
            self._shake_offset_y = 0.0

    def reset(self) -> None:
        """重置攝影機至初始狀態（位置歸零、震動清除）。"""
        self.offset_x = 0.0
        self.offset_y = 0.0
        self._shake_intensity = 0.0
        self._shake_duration = 0.0
        self._shake_timer = 0.0
        self._shake_offset_x = 0.0
        self._shake_offset_y = 0.0
