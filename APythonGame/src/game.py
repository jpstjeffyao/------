# -*- coding: utf-8 -*-
"""
Neon Breaker — 遊戲主類別
負責遊戲主迴圈、狀態機管理、畫布縮放，以及各狀態之間的共享資料。
"""
from __future__ import annotations

import pygame

from src.settings import (
    LOGICAL_WIDTH,
    LOGICAL_HEIGHT,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    TARGET_FPS,
    GAME_TITLE,
)
from src.graphics.colors import DEEP_SPACE
from src.states.base_state import BaseState


class Game:
    """
    遊戲主類別。

    職責：
    - 建立視窗與邏輯畫布
    - 驅動主迴圈（事件 → 更新 → 繪製 → 縮放 → 翻頁）
    - 管理狀態機（堆疊式，支援 push / pop 以實現暫停覆蓋）
    - 維護跨狀態的共享資料字典
    """

    def __init__(self) -> None:
        """初始化 Pygame 子系統、視窗、畫布、時鐘與狀態機。"""

        # --- Pygame 初始化 ---
        pygame.init()

        # --- 顯示設定 ---
        # 邏輯畫布：320×180，遊戲所有繪圖都在此 Surface 上完成
        self.canvas: pygame.Surface = pygame.Surface(
            (LOGICAL_WIDTH, LOGICAL_HEIGHT)
        )
        # 顯示視窗：將邏輯畫布放大至 1280×720
        self.screen: pygame.Surface = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )
        # 設定視窗標題
        pygame.display.set_caption(GAME_TITLE)

        # --- 時鐘 ---
        self.clock: pygame.time.Clock = pygame.time.Clock()

        # --- 狀態機 ---
        # 已註冊的狀態名稱 → 狀態實例
        self._states: dict[str, BaseState] = {}
        # 狀態堆疊，堆頂為目前活躍的狀態（支援暫停覆蓋）
        self._state_stack: list[BaseState] = []

        # --- 共享資料字典（供不同狀態之間傳遞分數、HP 等資訊）---
        self.shared_data: dict[str, object] = {}

        # --- 主迴圈控制旗標 ---
        self.running: bool = True

    # ---------------------------------------------------------------
    # 狀態機 API
    # ---------------------------------------------------------------

    def register_state(self, name: str, state: BaseState) -> None:
        """
        註冊一個狀態至狀態機。

        參數:
            name:  狀態名稱（如 'menu', 'gameplay'）
            state: BaseState 的實例
        """
        self._states[name] = state

    @property
    def current_state(self) -> BaseState | None:
        """取得目前活躍的狀態（堆疊頂端），若堆疊為空則回傳 None。"""
        if self._state_stack:
            return self._state_stack[-1]
        return None

    def switch_state(self, name: str) -> None:
        """
        切換至指定狀態（取代整個堆疊）。
        先呼叫舊狀態的 exit()，再清空堆疊，最後推入新狀態並呼叫 enter()。

        參數:
            name: 目標狀態的註冊名稱
        """
        # 離開目前所有堆疊中的狀態
        while self._state_stack:
            old_state = self._state_stack.pop()
            old_state.exit()

        # 推入新狀態
        new_state = self._states[name]
        self._state_stack.append(new_state)
        new_state.enter()

    def push_state(self, name: str) -> None:
        """
        將新狀態推入堆疊頂端（不移除舊狀態）。
        常用於暫停選單覆蓋在遊戲畫面之上。

        參數:
            name: 目標狀態的註冊名稱
        """
        new_state = self._states[name]
        self._state_stack.append(new_state)
        new_state.enter()

    def pop_state(self) -> None:
        """
        彈出堆疊頂端的狀態並呼叫其 exit()。
        若堆疊仍有狀態，則底下的狀態會重新成為活躍狀態。
        """
        if self._state_stack:
            removed = self._state_stack.pop()
            removed.exit()

    # ---------------------------------------------------------------
    # 主迴圈
    # ---------------------------------------------------------------

    def run(self) -> None:
        """
        啟動遊戲主迴圈。

        迴圈流程：
        1. 取得 dt（秒）
        2. 處理所有 Pygame 事件
        3. 更新目前狀態邏輯
        4. 將邏輯畫布以背景色清空後繪製
        5. 將邏輯畫布放大至視窗大小並翻頁
        """
        while self.running:
            # 計算 delta time（秒），同時鎖定幀率
            dt: float = self.clock.tick(TARGET_FPS) / 1000.0
            # 防止 dt 過大（例如拖動視窗導致卡頓時）
            if dt > 0.05:
                dt = 0.05

            # --- 事件處理 ---
            for event in pygame.event.get():
                # 關閉視窗事件
                if event.type == pygame.QUIT:
                    self.running = False
                # 將事件交給目前活躍狀態處理
                if self.current_state is not None:
                    self.current_state.handle_event(event)

            # --- 更新邏輯 ---
            if self.current_state is not None:
                self.current_state.update(dt)

            # --- 繪製 ---
            # 以深空黑清空邏輯畫布
            self.canvas.fill(DEEP_SPACE)
            if self.current_state is not None:
                self.current_state.draw(self.canvas)

            # 將 320×180 畫布縮放至 1280×720 視窗
            scaled: pygame.Surface = pygame.transform.scale(
                self.canvas, (WINDOW_WIDTH, WINDOW_HEIGHT)
            )
            self.screen.blit(scaled, (0, 0))

            # 翻頁顯示
            pygame.display.flip()

        # 主迴圈結束後清理 Pygame
        pygame.quit()
