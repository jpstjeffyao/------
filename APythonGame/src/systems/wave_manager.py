# -*- coding: utf-8 -*-
"""
Neon Breaker — 波次管理器
控制敵人的生成節奏與難度曲線。
"""
from dataclasses import dataclass
from typing import List, Tuple
import random

@dataclass
class Wave:
    # list of (enemy_type, count, delay_between_spawns)
    enemies: List[Tuple[str, int, float]]
    completed: bool = False

class WaveManager:
    def __init__(self):
        self.current_wave_index = 0
        self.spawn_timer = 0.0
        self.wave_complete = False
        self.is_boss_wave = False
        
        # 目前正在生成的敵人類型狀態
        self.current_spawning_type = None
        self.spawning_count_left = 0
        self.spawning_delay = 0.0
        self.enemy_list_index = 0
        
        self.enemies_remaining = 0  # 畫面上還剩幾個敵人
        
        self._init_waves()

    def _init_waves(self):
        """定義關卡 1 的波次"""
        self.waves = [
            Wave([("drone", 3, 1.0)]),
            Wave([("drone", 4, 0.8), ("android", 2, 2.0)]),
            Wave([("android", 3, 1.5), ("sniper", 1, 3.0)]),
            Wave([("drone", 2, 1.0), ("android", 3, 1.5), ("sniper", 2, 2.0)]),
            Wave([("android", 4, 1.0), ("sniper", 2, 1.5), ("heavy_mech", 1, 5.0)]),
        ]

    def update(self, dt: float, enemy_group, player, sprite_factory, spawner):
        self.enemies_remaining = len(enemy_group)
        
        if self.is_all_waves_complete():
            self.is_boss_wave = True
            return
            
        if self.wave_complete:
            return

        wave = self.waves[self.current_wave_index]
        
        # 檢查是否需要開始生成新的敵人類型
        if self.spawning_count_left <= 0:
            if self.enemy_list_index < len(wave.enemies):
                item = wave.enemies[self.enemy_list_index]
                self.current_spawning_type = item[0]
                self.spawning_count_left = item[1]
                self.spawning_delay = item[2]
                self.enemy_list_index += 1
                self.spawn_timer = 0.0
            else:
                # 所有敵人都已生成完畢，等待玩家清場
                if self.enemies_remaining == 0:
                    wave.completed = True
                    self.wave_complete = True
                return

        # 處理生成邏輯
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawning_delay:
            self.spawn_timer = 0.0
            self.spawning_count_left -= 1
            # 呼叫 Spawner
            spawner.spawn_wave_enemy(self.current_spawning_type, player, sprite_factory, enemy_group)

    def advance_wave(self):
        """進入下一波"""
        self.current_wave_index += 1
        self.wave_complete = False
        self.enemy_list_index = 0
        self.spawning_count_left = 0

    def get_current_wave_info(self) -> str:
        return f"WAVE {self.current_wave_index + 1}"
        
    def is_all_waves_complete(self) -> bool:
        return self.current_wave_index >= len(self.waves)
