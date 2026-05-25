# -*- coding: utf-8 -*-
"""
Neon Breaker — 狀態基礎類別
所有遊戲狀態（選單、遊戲、暫停等）都繼承自此類別。
"""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pygame
    from src.game import Game


class BaseState:
    """
    遊戲狀態基礎類別。
    提供狀態生命週期方法：enter, exit, update, draw, handle_event。
    """

    def __init__(self, game: Game) -> None:
        """
        初始化狀態。

        參數:
            game: Game 主類別的參考，用於存取共享資源
        """
        self.game = game

    def enter(self) -> None:
        """進入此狀態時觸發，用於初始化狀態資源。"""
        pass

    def exit(self) -> None:
        """離開此狀態時觸發，用於清理狀態資源。"""
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        """
        處理單一輸入事件。

        參數:
            event: Pygame 事件物件
        """
        pass

    def update(self, dt: float) -> None:
        """
        更新遊戲邏輯。

        參數:
            dt: 距離上一幀的時間差（秒）
        """
        pass

    def draw(self, surface: pygame.Surface) -> None:
        """
        繪製畫面內容到指定的 Surface。

        參數:
            surface: 目標繪製表面（邏輯畫布 320×180）
        """
        pass
