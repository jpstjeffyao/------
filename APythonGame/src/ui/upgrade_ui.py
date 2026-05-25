# -*- coding: utf-8 -*-
"""
Neon Breaker — 升級選擇介面
三選一的卡片式升級介面。
"""
import pygame
from src.graphics.effects import draw_neon_text
from src.graphics.colors import UI_BG, HOLO_WHITE, NEON_BLUE, DARK_STEEL
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT

class UpgradeUI:
    def __init__(self):
        self.choices = []
        self.selected_index = 0
        
        # 卡片設定
        self.card_w = 80
        self.card_h = 100
        self.gap = 20
        self.start_x = (LOGICAL_WIDTH - (self.card_w * 3 + self.gap * 2)) // 2
        self.start_y = (LOGICAL_HEIGHT - self.card_h) // 2
        
        self.font_title = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 14)
        self.font_desc = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 12)

    def show_choices(self, choices: list):
        self.choices = choices
        self.selected_index = 1 # 預設選中間

    def handle_event(self, event: pygame.event.Event):
        """處理方向鍵與確認"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_RIGHT:
                self.selected_index = min(len(self.choices) - 1, self.selected_index + 1)
            elif event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if self.choices:
                    return self.choices[self.selected_index].id
        return None

    def draw(self, surface: pygame.Surface):
        # 半透明黑色背景
        bg = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 150))
        surface.blit(bg, (0, 0))
        
        draw_neon_text(surface, "SELECT UPGRADE", (LOGICAL_WIDTH//2, 30), NEON_BLUE, 20)
        
        for i, choice in enumerate(self.choices):
            x = self.start_x + i * (self.card_w + self.gap)
            y = self.start_y
            rect = pygame.Rect(x, y, self.card_w, self.card_h)
            
            # 判斷是否選中
            is_selected = (i == self.selected_index)
            border_color = NEON_BLUE if is_selected else DARK_STEEL
            
            # 卡片背景
            pygame.draw.rect(surface, UI_BG, rect)
            pygame.draw.rect(surface, border_color, rect, 2 if is_selected else 1)
            
            # 稀有度顏色裝飾
            pygame.draw.rect(surface, choice.icon_color, (x, y, self.card_w, 4))
            
            # 圖示區 (圓形)
            pygame.draw.circle(surface, choice.icon_color, (x + self.card_w//2, y + 30), 15, 2)
            
            # 文字
            title = self.font_title.render(choice.name, True, HOLO_WHITE)
            title_rect = title.get_rect(center=(x + self.card_w//2, y + 60))
            surface.blit(title, title_rect)
            
            # 描述文字 (簡易自動換行或縮小)
            # 由於 Pygame 不原生支援換行，這裡假設描述都很短
            desc = self.font_desc.render(choice.description, True, (180, 180, 180))
            desc_rect = desc.get_rect(center=(x + self.card_w//2, y + 80))
            surface.blit(desc, desc_rect)
