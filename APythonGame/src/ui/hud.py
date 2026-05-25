# -*- coding: utf-8 -*-
"""
Neon Breaker — 遊戲 HUD
繪製血量、武器、分數、波次等資訊。
"""
import pygame
from src.graphics.colors import HP_GREEN, HP_YELLOW, HP_RED, HP_BG, UI_TEXT, UI_BG, NEON_BLUE, WARNING_ORANGE, HOLO_WHITE
from src.graphics.effects import draw_neon_text

class HUD:
    def __init__(self):
        self.font_small = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 12)
        self.font_medium = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 16)
        self.font_large = pygame.font.SysFont(['microsoftjhenghei', 'simhei', 'arial'], 24)

    def draw(self, surface: pygame.Surface, player, wave_manager, boss=None, combo_count=0):
        self._draw_hp_bar(surface, player)
        self._draw_weapon_info(surface, player)
        self._draw_score(surface, player)
        self._draw_wave_info(surface, wave_manager)
        
        if boss:
            self._draw_boss_hp(surface, boss)
            
        if combo_count > 2:
            draw_neon_text(surface, f"{combo_count} COMBO!", (260, 50), NEON_BLUE, 16)

    def _draw_hp_bar(self, surface, player):
        x, y = 10, 10
        w, h = 100, 8
        
        # 背景
        pygame.draw.rect(surface, HP_BG, (x, y, w, h))
        
        # 血量
        hp_ratio = max(0, player.hp / player.max_hp)
        color = HP_GREEN
        if hp_ratio < 0.3:
            color = HP_RED
        elif hp_ratio < 0.6:
            color = HP_YELLOW
            
        pygame.draw.rect(surface, color, (x, y, int(w * hp_ratio), h))
        pygame.draw.rect(surface, HOLO_WHITE, (x, y, w, h), 1) # 邊框
        
        # 數值
        hp_text = self.font_small.render(f"{int(player.hp)}/{int(player.max_hp)}", True, HOLO_WHITE)
        surface.blit(hp_text, (x + w + 5, y))
        
        # Dash 冷卻指示器
        dash_y = y + 12
        dash_ratio = 1.0 - (player.dash_cooldown_timer / player.dash_cooldown)
        dash_color = NEON_BLUE if dash_ratio >= 1.0 else (100, 100, 100)
        pygame.draw.rect(surface, HP_BG, (x, dash_y, 40, 3))
        pygame.draw.rect(surface, dash_color, (x, dash_y, int(40 * dash_ratio), 3))

    def _draw_weapon_info(self, surface, player):
        weapon_name = player.get_weapon_name()
        draw_neon_text(surface, weapon_name, (10, 160), NEON_BLUE, 12, align="topleft")

    def _draw_score(self, surface, player):
        draw_neon_text(surface, f"SCORE: {player.score}", (310, 10), HOLO_WHITE, 12, align="topright")

    def _draw_wave_info(self, surface, wave_manager):
        if not wave_manager.is_boss_wave:
            text = wave_manager.get_current_wave_info()
            draw_neon_text(surface, text, (160, 10), NEON_BLUE, 16, align="center")

    def _draw_boss_hp(self, surface, boss):
        x, y = 60, 25
        w, h = 200, 6
        
        # 背景
        pygame.draw.rect(surface, HP_BG, (x, y, w, h))
        
        # 血量
        hp_ratio = max(0, boss.hp / boss.max_hp)
        pygame.draw.rect(surface, WARNING_ORANGE, (x, y, int(w * hp_ratio), h))
        pygame.draw.rect(surface, HOLO_WHITE, (x, y, w, h), 1) # 邊框
        
        # Boss 名稱
        draw_neon_text(surface, boss.name, (160, y + 12), WARNING_ORANGE, 12, align="center")
