# -*- coding: utf-8 -*-
"""
Neon Breaker — 遊戲入口點
初始化 Game 實例、註冊所有狀態，並啟動主迴圈。
"""
from __future__ import annotations

import pygame

from src.game import Game
from src.states.menu_state import MenuState
from src.states.base_state import BaseState
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT
from src.graphics.colors import HOLO_WHITE, DEEP_SPACE

# --- 嘗試匯入 GameplayState（可能尚未實作）---
try:
    from src.states.gameplay_state import GameplayState  # type: ignore[import-not-found]
    _HAS_GAMEPLAY: bool = True
except ImportError:
    _HAS_GAMEPLAY = False


class _PlaceholderGameplayState(BaseState):
    """
    暫時佔位用的遊戲狀態。
    當 GameplayState 模組尚未建立時，顯示 'LOADING...' 提示文字。
    """

    def __init__(self, game: Game) -> None:
        """初始化佔位狀態。"""
        super().__init__(game)
        self._font: pygame.font.Font = pygame.font.Font(None, 16)

    def draw(self, surface: pygame.Surface) -> None:
        """
        繪製 LOADING 提示畫面。

        參數:
            surface: 邏輯畫布
        """
        surface.fill(DEEP_SPACE)
        # 渲染提示文字
        text_surf: pygame.Surface = self._font.render(
            "LOADING...", True, HOLO_WHITE
        )
        # 置中顯示
        x: int = (LOGICAL_WIDTH - text_surf.get_width()) // 2
        y: int = (LOGICAL_HEIGHT - text_surf.get_height()) // 2
        surface.blit(text_surf, (x, y))

    def handle_event(self, event: pygame.event.Event) -> None:
        """
        按任意鍵返回選單。

        參數:
            event: Pygame 事件
        """
        if event.type == pygame.KEYDOWN:
            # 按任意鍵返回主選單
            self.game.switch_state("menu")


def main() -> None:
    """遊戲主函式：建立 Game、註冊狀態、啟動迴圈。"""

    # 建立遊戲實例
    game = Game()

    # --- 註冊選單狀態 ---
    menu_state = MenuState(game)
    game.register_state("menu", menu_state)

    # --- 註冊遊戲狀態（或佔位狀態）---
    if _HAS_GAMEPLAY:
        # GameplayState 已實作，正常註冊
        gameplay_state = GameplayState(game)  # type: ignore[possibly-undefined]
        game.register_state("gameplay", gameplay_state)
    else:
        # 尚未實作，使用佔位狀態
        placeholder = _PlaceholderGameplayState(game)
        game.register_state("gameplay", placeholder)

    # --- 切換至主選單 ---
    game.switch_state("menu")

    # --- 啟動遊戲主迴圈 ---
    game.run()


if __name__ == "__main__":
    main()
