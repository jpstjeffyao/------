# -*- coding: utf-8 -*-
"""
Neon Breaker — 視覺特效工具
包含發光效果、霓虹文字、殘影、閃爍等特效組件與函式。
"""

import pygame
from src.graphics.colors import glow_color, HOLO_WHITE

def draw_glow(surface: pygame.Surface, pos: tuple[float, float], color: tuple[int, int, int], radius: int) -> None:
    """
    在指定位置繪製圓形發光效果
    """
    x, y = int(pos[0]), int(pos[1])
    # 建立一個具有透明通道的暫時表面
    glow_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    
    # 繪製多個同心圓，透明度向外遞減
    steps = 3
    for i in range(steps):
        current_radius = radius - (radius // steps) * i
        alpha = int(100 / steps * (i + 1))  # 越小圈越不透明
        c = (color[0], color[1], color[2], alpha)
        pygame.draw.circle(glow_surf, c, (radius, radius), current_radius)
        
    surface.blit(glow_surf, (x - radius, y - radius), special_flags=pygame.BLEND_ALPHA_SDL2)

def draw_neon_text(surface: pygame.Surface, text: str, pos: tuple[int, int], color: tuple[int, int, int], font_size: int = 8, glow: bool = True, align: str = "center") -> None:
    """
    繪製具有霓虹發光效果的文字
    """
    # 使用系統字型支援中文
    font = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], font_size)
    
    # 繪製主文字 (白色)
    text_surf_white = font.render(text, True, HOLO_WHITE)
    # 繪製發光文字 (彩色)
    text_surf_color = font.render(text, True, color)
    
    # 根據對齊方式計算位置
    rect = text_surf_white.get_rect()
    if align == "center":
        rect.center = pos
    elif align == "topleft":
        rect.topleft = pos
    elif align == "topright":
        rect.topright = pos
        
    if glow:
        # 繪製周圍發光層
        offsets = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
        for dx, dy in offsets:
            glow_surf = text_surf_color.copy()
            glow_surf.set_alpha(60)
            surface.blit(glow_surf, (rect.x + dx, rect.y + dy))
            
    # 繪製中心亮白
    surface.blit(text_surf_white, rect)

def draw_scanlines(surface: pygame.Surface, alpha: int = 20) -> None:
    """
    繪製 CRT 掃描線效果覆蓋層
    """
    w, h = surface.get_size()
    scanline_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    
    # 每 2 像素畫一條水平黑線
    for y in range(0, h, 2):
        pygame.draw.line(scanline_surf, (0, 0, 0, alpha), (0, y), (w, y))
        
    surface.blit(scanline_surf, (0, 0))


class DashGhost(pygame.sprite.Sprite):
    """
    衝刺時產生的殘影效果
    """
    def __init__(self, image: pygame.Surface, pos: tuple[float, float], duration: float = 0.2):
        super().__init__()
        # 複製並轉換為藍色調發光
        self.image = image.copy()
        self.image.fill((0, 200, 255, 100), special_flags=pygame.BLEND_RGBA_MULT)
        self.rect = self.image.get_rect(center=pos)
        self.lifetime = duration
        self.age = 0.0
        self.original_alpha = 150

    def update(self, dt: float):
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
        else:
            # 逐漸變透明
            alpha = int(self.original_alpha * (1.0 - (self.age / self.lifetime)))
            self.image.set_alpha(alpha)


class HitFlash:
    """
    管理實體受擊時的白色閃爍特效
    """
    def __init__(self, duration: float = 0.05):
        self.duration = duration
        self.timer = 0.0
        self.is_flashing = False

    def trigger(self):
        self.is_flashing = True
        self.timer = self.duration

    def update(self, dt: float):
        if self.is_flashing:
            self.timer -= dt
            if self.timer <= 0:
                self.is_flashing = False

    def apply(self, surface: pygame.Surface) -> pygame.Surface:
        """回傳閃爍白色的表面"""
        if self.is_flashing:
            flash_surf = surface.copy()
            flash_surf.fill((255, 255, 255, 255), special_flags=pygame.BLEND_RGBA_MAX)
            return flash_surf
        return surface


class MuzzleFlash(pygame.sprite.Sprite):
    """
    槍口火焰特效，跟隨父實體移動以保持同步。
    """
    def __init__(self, parent: pygame.sprite.Sprite, offset_right: float, offset_left: float, offset_y: float, color: tuple[int, int, int], facing_right: bool):
        super().__init__()
        self.parent = parent
        self.offset_right = offset_right
        self.offset_left = offset_left
        self.offset_y = offset_y
        self.facing_right = facing_right
        
        self.image = pygame.Surface((12, 8), pygame.SRCALPHA)
        # 繪製火焰 (外圍使用傳入顏色，中心白色)
        pygame.draw.ellipse(self.image, (*color[:3], 200), (0, 0, 12, 8))
        pygame.draw.ellipse(self.image, (255, 255, 255, 255), (2, 2, 8, 4))
        
        if not facing_right:
            self.image = pygame.transform.flip(self.image, True, False)
            
        self.rect = self.image.get_rect()
        self.lifetime = 0.05
        self.age = 0.0

    def update(self, dt: float):
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
            
        # 同步更新位置
        # 動態計算 X 偏移量與翻轉，確保角色瞬間轉向時火焰不會留在背後
        parent_facing = getattr(self.parent, "facing_right", self.facing_right)
        offset_x = self.offset_right if parent_facing else self.offset_left
        
        center_x = self.parent.pos.x + offset_x
        center_y = self.parent.pos.y + self.offset_y
        self.rect.center = (int(center_x), int(center_y))
        
        # 根據父實體方向翻轉圖像
        if parent_facing != self.facing_right:
            self.image = pygame.transform.flip(self.image, True, False)
            self.facing_right = parent_facing
