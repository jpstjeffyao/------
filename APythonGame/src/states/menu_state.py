# -*- coding: utf-8 -*-
"""
Neon Breaker — 主選單狀態
呈現 Cyberpunk 霓虹風格的主選單介面，包含：
- 動態星空背景
- 霓虹發光標題文字
- 脈衝動畫選項列表
- 掃描線覆蓋效果
"""
from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import pygame

from src.states.base_state import BaseState
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT
from src.graphics.colors import (
    DEEP_SPACE,
    NEON_BLUE,
    NEON_PINK,
    ELECTRIC_PURPLE,
    HOLO_WHITE,
    CYAN_DIM,
    dim_color,
)

if TYPE_CHECKING:
    from src.game import Game


class MenuState(BaseState):
    """
    主選單狀態。

    負責繪製 Cyberpunk 風格的主選單畫面，
    處理玩家的選單導航（上/下鍵）與確認（Z / Enter）操作。
    """

    # --- 選單選項定義 ---
    MENU_OPTIONS: list[str] = ["START GAME", "QUIT"]

    def __init__(self, game: Game) -> None:
        """
        初始化選單狀態。

        參數:
            game: 遊戲主類別參考
        """
        super().__init__(game)

        # --- 目前選中的選項索引 ---
        self._selected_index: int = 0

        # --- 動畫計時器（秒），用於 sin 波脈衝效果 ---
        self._anim_timer: float = 0.0

        # --- 星空背景：每顆星 [x, y, speed, brightness] ---
        self._stars: list[list[float]] = []

        # --- 掃描線覆蓋 Surface（半透明，只需建立一次）---
        self._scanline_overlay: pygame.Surface | None = None

        # --- 字型（使用 Pygame 預設字型）---
        self._font_title = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 24)
        self._font_subtitle = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 10)
        self._font_menu = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 14)

        # --- 載入封面背景圖 ---
        self._bg_image = None
        import os
        bg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "main.png")
        try:
            img = pygame.image.load(bg_path).convert()
            self._bg_image = pygame.transform.scale(img, (LOGICAL_WIDTH, LOGICAL_HEIGHT))
        except Exception as e:
            print(f"無法載入主選單背景: {e}")

    def enter(self) -> None:
        """進入選單狀態：初始化星空與掃描線。"""
        # 重置選項
        self._selected_index = 0
        self._anim_timer = 0.0

        # --- 生成星空 ---
        self._stars = self._generate_stars(80)

        # --- 建立掃描線覆蓋層 ---
        self._scanline_overlay = self._create_scanline_overlay()

    def exit(self) -> None:
        """離開選單狀態：清理資源。"""
        self._stars.clear()

    # ---------------------------------------------------------------
    # 事件處理
    # ---------------------------------------------------------------

    def handle_event(self, event: pygame.event.Event) -> None:
        """
        處理選單導航事件。

        按鍵:
            上/下方向鍵 — 切換選項
            Z / Enter   — 確認選項
        """
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_UP, pygame.K_w):
            # 選項向上移動（循環）
            self._selected_index = (
                (self._selected_index - 1) % len(self.MENU_OPTIONS)
            )
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            # 選項向下移動（循環）
            self._selected_index = (
                (self._selected_index + 1) % len(self.MENU_OPTIONS)
            )
        elif event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
            # 確認選項
            self._confirm_selection()

    # ---------------------------------------------------------------
    # 更新邏輯
    # ---------------------------------------------------------------

    def update(self, dt: float) -> None:
        """
        每幀更新：推進動畫計時器與星空捲動。

        參數:
            dt: 幀時間差（秒）
        """
        # 累加動畫計時器
        self._anim_timer += dt

        # 更新每顆星的位置（由右向左捲動）
        for star in self._stars:
            star[0] -= star[2] * dt  # x -= speed * dt
            # 當星星超出左邊界，從右邊重生
            if star[0] < 0:
                star[0] = float(LOGICAL_WIDTH)
                star[1] = random.uniform(0, LOGICAL_HEIGHT)

    # ---------------------------------------------------------------
    # 繪製
    # ---------------------------------------------------------------

    def draw(self, surface: pygame.Surface) -> None:
        """
        繪製完整選單畫面。

        繪製順序：
        1. 背景（深空黑）
        2. 星空
        3. 標題（含霓虹發光）
        4. 副標題
        5. 選單選項（含脈衝動畫）
        6. 掃描線覆蓋
        """
        # 1) 繪製背景 (如果有封面圖則繪製，否則填滿深空色)
        if self._bg_image:
            surface.blit(self._bg_image, (0, 0))
            # 加上半透明暗色遮罩以突顯文字
            dark_overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            dark_overlay.fill((0, 0, 0, 150))
            surface.blit(dark_overlay, (0, 0))
        else:
            surface.fill(DEEP_SPACE)

        # 2) 繪製星空
        self._draw_stars(surface)

        # 3) 繪製霓虹發光標題
        self._draw_title(surface)

        # 4) 繪製副標題
        self._draw_subtitle(surface)

        # 5) 繪製選單選項
        self._draw_menu_options(surface)

        # 6) 繪製掃描線覆蓋
        self._draw_scanlines(surface)

    # ---------------------------------------------------------------
    # 內部方法：星空
    # ---------------------------------------------------------------

    @staticmethod
    def _generate_stars(count: int) -> list[list[float]]:
        """
        生成星空資料。

        參數:
            count: 星星數量

        回傳:
            星星列表，每顆星為 [x, y, speed, brightness]
        """
        stars: list[list[float]] = []
        for _ in range(count):
            x: float = random.uniform(0, LOGICAL_WIDTH)
            y: float = random.uniform(0, LOGICAL_HEIGHT)
            # 速度決定視差深度：遠星慢、近星快
            speed: float = random.uniform(5, 30)
            # 亮度對應速度（近 → 亮）
            brightness: float = random.uniform(80, 255)
            stars.append([x, y, speed, brightness])
        return stars

    def _draw_stars(self, surface: pygame.Surface) -> None:
        """
        繪製星空背景。每顆星根據亮度繪製為 1×1 像素。

        參數:
            surface: 目標 Surface
        """
        for star in self._stars:
            x, y, _speed, brightness = star
            b: int = int(brightness)
            # 星星顏色帶一點藍色調，營造冷色太空氛圍
            color: tuple[int, int, int] = (
                max(0, b - 40),
                max(0, b - 20),
                b,
            )
            surface.set_at((int(x), int(y)), color)

    # ---------------------------------------------------------------
    # 內部方法：標題
    # ---------------------------------------------------------------

    def _draw_title(self, surface: pygame.Surface) -> None:
        """
        繪製 'NEON BREAKER' 標題文字，帶霓虹發光效果。
        實現方式：多次繪製相同文字、使用不同透明度模擬發光暈染。

        參數:
            surface: 目標 Surface
        """
        title_text: str = "NEON BREAKER"
        # 標題 Y 座標（畫面上方 1/3 處）
        title_y: int = LOGICAL_HEIGHT // 4

        # --- 發光層（由外到內繪製多層）---
        # 每層使用不同的顏色與透明度
        glow_layers: list[tuple[tuple[int, int, int], int, int]] = [
            # (顏色, alpha 值, 偏移像素)
            (NEON_PINK, 25, 3),        # 最外層：粉紅暈染
            (ELECTRIC_PURPLE, 40, 2),  # 中間層：紫色暈染
            (NEON_BLUE, 60, 1),        # 內層：藍色暈染
        ]

        for glow_color_rgb, alpha, offset in glow_layers:
            # 渲染發光文字到暫存 Surface
            glow_surf: pygame.Surface = self._font_title.render(
                title_text, True, glow_color_rgb
            )
            glow_surf.set_alpha(alpha)
            # 置中計算
            glow_x: int = (LOGICAL_WIDTH - glow_surf.get_width()) // 2
            # 四個方向偏移繪製，模擬發光擴散
            for dx in (-offset, 0, offset):
                for dy in (-offset, 0, offset):
                    surface.blit(glow_surf, (glow_x + dx, title_y + dy))

        # --- 主體文字（最上層，完全不透明）---
        # 使用 sin 波讓顏色在霓虹藍和全息白之間脈衝
        pulse: float = (math.sin(self._anim_timer * 3.0) + 1.0) / 2.0
        title_r: int = int(NEON_BLUE[0] + (HOLO_WHITE[0] - NEON_BLUE[0]) * pulse * 0.3)
        title_g: int = int(NEON_BLUE[1] + (HOLO_WHITE[1] - NEON_BLUE[1]) * pulse * 0.3)
        title_b: int = int(NEON_BLUE[2] + (HOLO_WHITE[2] - NEON_BLUE[2]) * pulse * 0.3)
        title_color: tuple[int, int, int] = (title_r, title_g, title_b)

        title_surf: pygame.Surface = self._font_title.render(
            title_text, True, title_color
        )
        title_x: int = (LOGICAL_WIDTH - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, title_y))

    # ---------------------------------------------------------------
    # 內部方法：副標題
    # ---------------------------------------------------------------

    def _draw_subtitle(self, surface: pygame.Surface) -> None:
        """
        繪製副標題 '// TACTICAL CYBER WARFARE //'。
        使用較暗的霓虹藍，置於標題下方。

        參數:
            surface: 目標 Surface
        """
        subtitle_text: str = "// TACTICAL CYBER WARFARE //"
        subtitle_surf: pygame.Surface = self._font_subtitle.render(
            subtitle_text, True, CYAN_DIM
        )
        sub_x: int = (LOGICAL_WIDTH - subtitle_surf.get_width()) // 2
        # 副標題位於標題下方，留一些間距
        sub_y: int = LOGICAL_HEIGHT // 4 + 20
        surface.blit(subtitle_surf, (sub_x, sub_y))

    # ---------------------------------------------------------------
    # 內部方法：選單選項
    # ---------------------------------------------------------------

    def _draw_menu_options(self, surface: pygame.Surface) -> None:
        """
        繪製選單選項列表。
        選中的選項會以霓虹藍高亮並帶有 sin 波脈衝動畫。

        參數:
            surface: 目標 Surface
        """
        # 起始 Y 座標（畫面下方 60% 處）
        start_y: int = int(LOGICAL_HEIGHT * 0.6)
        # 每個選項之間的垂直間距
        option_spacing: int = 16

        for i, option_text in enumerate(self.MENU_OPTIONS):
            # 計算該選項的 Y 座標
            option_y: int = start_y + i * option_spacing

            if i == self._selected_index:
                # --- 選中狀態：霓虹藍高亮 + sin 波脈衝 ---
                # 脈衝值在 0.0 ~ 1.0 之間循環
                pulse: float = (math.sin(self._anim_timer * 5.0) + 1.0) / 2.0
                # 根據脈衝混合霓虹藍和全息白
                sel_r: int = int(NEON_BLUE[0] + (HOLO_WHITE[0] - NEON_BLUE[0]) * pulse)
                sel_g: int = int(NEON_BLUE[1] + (HOLO_WHITE[1] - NEON_BLUE[1]) * pulse)
                sel_b: int = int(NEON_BLUE[2] + (HOLO_WHITE[2] - NEON_BLUE[2]) * pulse)
                text_color: tuple[int, int, int] = (sel_r, sel_g, sel_b)

                # 繪製選項文字（帶箭頭指示符）
                display_text: str = f"> {option_text} <"

                # 繪製發光底層
                glow_surf: pygame.Surface = self._font_menu.render(
                    display_text, True, NEON_BLUE
                )
                glow_surf.set_alpha(40)
                glow_x: int = (LOGICAL_WIDTH - glow_surf.get_width()) // 2
                surface.blit(glow_surf, (glow_x - 1, option_y - 1))
                surface.blit(glow_surf, (glow_x + 1, option_y + 1))
            else:
                # --- 未選中狀態：暗色顯示 ---
                text_color = dim_color(HOLO_WHITE, 0.4)
                display_text = f"  {option_text}  "

            # 渲染文字
            text_surf: pygame.Surface = self._font_menu.render(
                display_text, True, text_color
            )
            text_x: int = (LOGICAL_WIDTH - text_surf.get_width()) // 2
            surface.blit(text_surf, (text_x, option_y))

    # ---------------------------------------------------------------
    # 內部方法：掃描線
    # ---------------------------------------------------------------

    @staticmethod
    def _create_scanline_overlay() -> pygame.Surface:
        """
        建立掃描線覆蓋 Surface。
        每隔 2 像素繪製一條半透明暗色水平線，模擬 CRT 掃描線效果。

        回傳:
            含掃描線的半透明 Surface
        """
        overlay: pygame.Surface = pygame.Surface(
            (LOGICAL_WIDTH, LOGICAL_HEIGHT), pygame.SRCALPHA
        )
        # 掃描線顏色：半透明黑色
        scanline_color: tuple[int, int, int, int] = (0, 0, 0, 30)
        for y in range(0, LOGICAL_HEIGHT, 2):
            pygame.draw.line(overlay, scanline_color, (0, y), (LOGICAL_WIDTH, y))
        return overlay

    def _draw_scanlines(self, surface: pygame.Surface) -> None:
        """
        將掃描線覆蓋層繪製到畫面上。

        參數:
            surface: 目標 Surface
        """
        if self._scanline_overlay is not None:
            surface.blit(self._scanline_overlay, (0, 0))

    # ---------------------------------------------------------------
    # 內部方法：選單確認
    # ---------------------------------------------------------------

    def _confirm_selection(self) -> None:
        """根據目前選中的選項執行對應操作。"""
        selected: str = self.MENU_OPTIONS[self._selected_index]

        if selected == "START GAME":
            # 切換至遊戲狀態
            self.game.switch_state("gameplay")
        elif selected == "QUIT":
            # 結束遊戲
            self.game.running = False
