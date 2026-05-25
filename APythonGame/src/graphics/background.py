# -*- coding: utf-8 -*-
"""
Neon Breaker — 視差捲動背景系統
程式化生成背景圖層並處理視差滾動效果。
"""

import pygame
import random
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT
from src.graphics.colors import DEEP_SPACE, DARK_STEEL, STEEL_GRAY, NEON_BLUE, NEON_PINK, dim_color

class ParallaxLayer:
    """單層視差背景"""
    def __init__(self, surface: pygame.Surface, speed_multiplier: float):
        self.surface = surface
        self.speed = speed_multiplier
        self.width = surface.get_width()
        self.scroll_x = 0.0

    def update(self, dt: float, base_scroll_speed: float):
        # 根據基礎速度和圖層速度乘數更新捲動量
        self.scroll_x += base_scroll_speed * self.speed * dt
        # 保持在寬度範圍內
        self.scroll_x %= self.width

    def draw(self, target_surface: pygame.Surface):
        # 繪製兩次以實現無縫連接
        x = -int(self.scroll_x)
        target_surface.blit(self.surface, (x, 0))
        target_surface.blit(self.surface, (x + self.width, 0))


class ParallaxBackground:
    """視差背景管理器"""
    def __init__(self):
        self.layers = []
        self.base_scroll_speed = 50.0  # 預設自動向左捲動的速度
        self._generate_layers()
        
    def _generate_layers(self):
        """程式化生成所有背景圖層"""
        w, h = LOGICAL_WIDTH * 2, LOGICAL_HEIGHT  # 產生兩倍寬度以供捲動

        # Layer 1: 深空星星 (最慢)
        layer1_surf = pygame.Surface((w, h))
        layer1_surf.fill(DEEP_SPACE)
        for _ in range(100):
            x, y = random.randint(0, w-1), random.randint(0, h-1)
            color = random.choice([(255, 255, 255), (150, 200, 255), (200, 200, 255)])
            layer1_surf.set_at((x, y), color)
        self.layers.append(ParallaxLayer(layer1_surf, 0.1))

        # Layer 2: 遠景空間站輪廓 (慢)
        layer2_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        color2 = dim_color(DARK_STEEL, 0.6)
        # 畫一些方形剪影當作建築物
        for x in range(0, w, 80):
            bw = random.randint(30, 70)
            bh = random.randint(50, 120)
            pygame.draw.rect(layer2_surf, color2, (x, h - bh, bw, bh))
            # 偶爾畫根天線
            if random.random() > 0.5:
                pygame.draw.line(layer2_surf, color2, (x + bw//2, h - bh), (x + bw//2, h - bh - 20))
        self.layers.append(ParallaxLayer(layer2_surf, 0.2))

        # Layer 3: 中景管線與結構 (中等)
        layer3_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        color3 = dim_color(STEEL_GRAY, 0.5)
        neon_color = dim_color(NEON_BLUE, 0.5)
        for x in range(0, w, 100):
            bw = random.randint(40, 90)
            bh = random.randint(60, 140)
            pygame.draw.rect(layer3_surf, color3, (x, h - bh, bw, bh))
            # 霓虹線條裝飾
            if random.random() > 0.3:
                pygame.draw.line(layer3_surf, neon_color, (x, h - bh + 10), (x + bw, h - bh + 10), 2)
        self.layers.append(ParallaxLayer(layer3_surf, 0.4))

        # Layer 4: 近景霓虹燈與細節 (快)
        layer4_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for x in range(0, w, 150):
            # 近景平台
            bw = random.randint(80, 120)
            bh = random.randint(20, 40)
            pygame.draw.rect(layer4_surf, DARK_STEEL, (x, h - bh, bw, bh))
            # 霓虹邊緣
            pygame.draw.rect(layer4_surf, NEON_PINK, (x, h - bh, bw, 2))
        self.layers.append(ParallaxLayer(layer4_surf, 0.7))

    def update(self, dt: float, player_vel_x: float = 0):
        """
        更新捲動。
        綜合考慮自動捲動速度和玩家移動速度的影響。
        """
        # 相機捲動速度 = 基礎自動捲動 + 玩家移動的相對速度
        total_scroll_speed = self.base_scroll_speed + player_vel_x * 0.5
        
        for layer in self.layers:
            layer.update(dt, total_scroll_speed)

    def draw(self, surface: pygame.Surface):
        """繪製所有背景層"""
        for layer in self.layers:
            layer.draw(surface)
