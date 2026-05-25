# -*- coding: utf-8 -*-
"""
Neon Breaker — 暫停畫面與遊戲結束畫面
"""
import pygame
from src.states.base_state import BaseState
from src.graphics.effects import draw_neon_text
from src.graphics.colors import NEON_BLUE, NEON_PINK, HOLO_WHITE
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT

class PauseState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.options = ["RESUME", "QUIT TO MENU"]
        self.selected_index = 0

    def enter(self):
        self.selected_index = 0
        # 擷取目前的遊戲畫面作為背景
        self.bg_surf = self.game.canvas.copy()
        dark = pygame.Surface(self.bg_surf.get_size(), pygame.SRCALPHA)
        dark.fill((0, 0, 0, 150))
        self.bg_surf.blit(dark, (0, 0))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_index = min(len(self.options) - 1, self.selected_index + 1)
            elif event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if self.selected_index == 0:
                    self.game.pop_state()
                else:
                    # 清除堆疊回到選單
                    self.game._state_stack.clear()
                    self.game.switch_state('menu')
            elif event.key == pygame.K_ESCAPE:
                self.game.pop_state()

    def draw(self, surface):
        surface.blit(self.bg_surf, (0, 0))
        draw_neon_text(surface, "PAUSED", (LOGICAL_WIDTH//2, 50), NEON_BLUE, 24)
        
        for i, opt in enumerate(self.options):
            color = NEON_BLUE if i == self.selected_index else HOLO_WHITE
            text = f"> {opt} <" if i == self.selected_index else opt
            draw_neon_text(surface, text, (LOGICAL_WIDTH//2, 100 + i * 20), color, 16)


class GameOverState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.options = ["RETRY", "QUIT TO MENU"]
        self.selected_index = 0

    def enter(self):
        self.selected_index = 0
        self.score = self.game.shared_data.get("score", 0)
        self.victory = self.game.shared_data.get("victory", False)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_index = min(len(self.options) - 1, self.selected_index + 1)
            elif event.key in (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE):
                if self.selected_index == 0:
                    self.game.switch_state('gameplay')
                else:
                    self.game.switch_state('menu')

    def draw(self, surface):
        if self.victory:
            surface.fill((0, 10, 0)) # 暗綠色背景
            draw_neon_text(surface, "MISSION CLEARED", (LOGICAL_WIDTH//2, 40), NEON_BLUE, 24)
        else:
            surface.fill((10, 0, 0)) # 暗紅色背景
            draw_neon_text(surface, "MISSION FAILED", (LOGICAL_WIDTH//2, 40), NEON_PINK, 24)
            
        draw_neon_text(surface, f"FINAL SCORE: {self.score}", (LOGICAL_WIDTH//2, 80), HOLO_WHITE, 16)
        
        for i, opt in enumerate(self.options):
            color = (NEON_BLUE if self.victory else NEON_PINK) if i == self.selected_index else HOLO_WHITE
            text = f"> {opt} <" if i == self.selected_index else opt
            draw_neon_text(surface, text, (LOGICAL_WIDTH//2, 120 + i * 20), color, 16)
