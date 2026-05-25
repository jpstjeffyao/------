# -*- coding: utf-8 -*-
"""
Neon Breaker — 升級系統 (Roguelite 輕量版)
管理升級項目池與套用邏輯。
"""
from dataclasses import dataclass
from typing import Callable
import random
from src.graphics.colors import RARITY_COMMON, RARITY_UNCOMMON, RARITY_RARE, RARITY_EPIC

@dataclass
class UpgradeData:
    id: str
    name: str
    description: str
    rarity: str
    icon_color: tuple
    apply_func: Callable

class UpgradeSystem:
    def __init__(self):
        self.acquired = []
        self._init_pool()
        
    def _init_pool(self):
        self.pool = [
            UpgradeData("hp_up", "裝甲強化", "最大生命值 +20", "common", RARITY_COMMON, 
                        lambda p: setattr(p, 'max_hp', p.max_hp + 20) or setattr(p, 'hp', p.hp + 20)),
            UpgradeData("speed_up", "疾風步", "移動速度 +15%", "common", RARITY_COMMON,
                        lambda p: setattr(p, 'speed', p.speed * 1.15)),
            UpgradeData("dmg_up", "武器超頻", "所有武器傷害 +20%", "uncommon", RARITY_UNCOMMON,
                        lambda p: [setattr(w, 'damage', int(w.damage * 1.2)) for w in p.weapons]),
            UpgradeData("dash_cd", "反應神經", "閃避冷卻 -25%", "uncommon", RARITY_UNCOMMON,
                        lambda p: setattr(p, 'dash_cooldown', p.dash_cooldown * 0.75)),
            UpgradeData("pierce_up", "貫穿彈頭", "子彈穿透數 +1", "rare", RARITY_RARE,
                        lambda p: [setattr(w, 'piercing', w.piercing + 1) for w in p.weapons if hasattr(w, 'piercing')]),
            UpgradeData("fire_rate", "連發組件", "射速 +25%", "uncommon", RARITY_UNCOMMON,
                        lambda p: [(setattr(w, 'fire_rate', w.fire_rate * 1.25), setattr(w, 'cooldown', 1.0 / (w.fire_rate))) for w in p.weapons]),
            UpgradeData("extra_jump", "重力靴", "最大跳躍次數 +1", "rare", RARITY_RARE,
                        lambda p: setattr(p, 'max_jumps', p.max_jumps + 1)),
        ]

    def get_random_choices(self, count: int = 3) -> list:
        """隨機取得 N 個升級選項"""
        # 在完整版中這裡會根據稀有度權重抽卡
        # 輕量版直接 random sample
        available = [u for u in self.pool if u.id not in self.acquired or u.rarity == "common"]
        if not available:
            return []
        
        sample_size = min(count, len(available))
        return random.sample(available, sample_size)

    def apply_upgrade(self, upgrade_id: str, player):
        """套用升級效果"""
        for u in self.pool:
            if u.id == upgrade_id:
                u.apply_func(player)
                self.acquired.append(upgrade_id)
                break
