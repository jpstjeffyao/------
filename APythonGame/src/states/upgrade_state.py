# -*- coding: utf-8 -*-
"""
Neon Breaker — 升級與 Boss 動畫狀態
"""
import math
import pygame
from src.states.base_state import BaseState
from src.ui.upgrade_ui import UpgradeUI
from src.graphics.effects import draw_neon_text
from src.graphics.colors import WARNING_ORANGE
from src.settings import LOGICAL_WIDTH

class UpgradeState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.ui = UpgradeUI()

    def enter(self):
        # 取得升級系統與玩家參考
        self.upgrade_sys = self.game.shared_data['upgrade_system']
        self.player = self.game.shared_data['player']
        
        choices = self.upgrade_sys.get_random_choices(3)
        self.ui.show_choices(choices)
        
        # 擷取目前的遊戲畫面作為背景
        self.bg_surf = self.game.canvas.copy()

    def handle_event(self, event):
        selected_id = self.ui.handle_event(event)
        if selected_id:
            self.upgrade_sys.apply_upgrade(selected_id, self.player)
            self.game.pop_state()

    def draw(self, surface):
        surface.blit(self.bg_surf, (0, 0))
        self.ui.draw(surface)


class BossIntroState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.timer = 0.0
        self.duration = 3.0

    def enter(self):
        self.timer = 0.0
        self.boss_name = self.game.shared_data.get('boss_name', 'UNKNOWN ENTITY')
        self.bg_surf = self.game.canvas.copy()
        
        # 播放警告音效等...

    def update(self, dt):
        self.timer += dt
        if self.timer >= self.duration:
            self.game.pop_state()
            # 通知 gameplay_state Boss 已經激活
            self.game.shared_data['boss_active'] = True

    def draw(self, surface):
        surface.blit(self.bg_surf, (0, 0))
        
        # 紅色警報覆蓋
        alarm = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        alpha = int((math.sin(self.timer * 10) * 0.5 + 0.5) * 100)
        alarm.fill((255, 0, 0, alpha))
        surface.blit(alarm, (0, 0))
        
        # 警告文字
        if int(self.timer * 5) % 2 == 0:
            draw_neon_text(surface, "WARNING", (LOGICAL_WIDTH//2, 60), WARNING_ORANGE, 32)
            
        # Boss 名稱滑入
        if self.timer > 1.0:
            progress = min(1.0, (self.timer - 1.0) * 2)
            x_offset = int((1.0 - progress) * 200)
            draw_neon_text(surface, self.boss_name, (LOGICAL_WIDTH//2 + x_offset, 100), WARNING_ORANGE, 20)
