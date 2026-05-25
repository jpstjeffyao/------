# -*- coding: utf-8 -*-
"""
Neon Breaker — Cyberpunk 調色盤
定義所有遊戲中使用的顏色常數，以 Cyberpunk 霓虹風格為主。
"""

# === 主要背景色 ===
DEEP_SPACE = (10, 10, 26)          # 深空黑 — 主背景色
DARK_BG = (15, 15, 35)             # 暗背景 — 次要背景
DARKER_BG = (8, 8, 20)             # 更暗背景 — 最深層

# === 霓虹主色 ===
NEON_BLUE = (0, 240, 255)          # 霓虹藍 — 玩家/友方
NEON_PINK = (255, 45, 120)         # 霓虹粉 — 敵人/危險
ELECTRIC_PURPLE = (179, 71, 217)   # 電紫 — 技能/特殊
ENERGY_GREEN = (57, 255, 20)       # 能量綠 — HP/治療
WARNING_ORANGE = (255, 107, 53)    # 警告橙 — 爆炸/Boss

# === 輔助色 ===
STEEL_GRAY = (74, 85, 104)         # 鋼灰 — 機械/結構
HOLO_WHITE = (224, 231, 255)       # 全息白 — UI 文字
DARK_STEEL = (40, 45, 60)          # 暗鋼 — 暗色機械
CYAN_DIM = (0, 150, 170)           # 暗青 — 暗色版霓虹藍

# === UI 色 ===
UI_BG = (20, 22, 40, 200)          # UI 背景（半透明）
UI_BORDER = (0, 200, 220)          # UI 邊框
UI_TEXT = (224, 231, 255)          # UI 文字
UI_HIGHLIGHT = (255, 255, 100)     # UI 高亮

# === HP 條色 ===
HP_GREEN = (57, 255, 20)           # 高 HP
HP_YELLOW = (255, 255, 0)          # 中 HP
HP_RED = (255, 50, 50)             # 低 HP
HP_BG = (30, 30, 50)               # HP 條背景

# === 稀有度色 ===
RARITY_COMMON = (180, 180, 200)    # 普通 — 灰白
RARITY_UNCOMMON = (57, 255, 20)    # 不常見 — 綠
RARITY_RARE = (0, 160, 255)        # 稀有 — 藍
RARITY_EPIC = (179, 71, 217)       # 史詩 — 紫

# === 顏色名稱映射（用於設定檔對應）===
COLOR_MAP = {
    "neon_blue": NEON_BLUE,
    "neon_pink": NEON_PINK,
    "electric_purple": ELECTRIC_PURPLE,
    "energy_green": ENERGY_GREEN,
    "warning_orange": WARNING_ORANGE,
    "steel_gray": STEEL_GRAY,
    "holo_white": HOLO_WHITE,
}


def glow_color(color: tuple, intensity: float = 0.5) -> tuple:
    """
    產生發光效果的半透明顏色。
    用於霓虹發光層的繪製。

    參數:
        color: 原始 RGB 顏色
        intensity: 發光強度（0.0~1.0）

    回傳:
        RGBA 顏色元組
    """
    # 計算發光顏色（混合白色使其更亮）
    r = min(255, int(color[0] + (255 - color[0]) * intensity * 0.3))
    g = min(255, int(color[1] + (255 - color[1]) * intensity * 0.3))
    b = min(255, int(color[2] + (255 - color[2]) * intensity * 0.3))
    a = int(100 * intensity)  # 透明度
    return (r, g, b, a)


def dim_color(color: tuple, factor: float = 0.5) -> tuple:
    """
    產生暗化版本的顏色。

    參數:
        color: 原始 RGB 顏色
        factor: 暗化因子（0.0=全黑, 1.0=原色）

    回傳:
        RGB 顏色元組
    """
    return (
        int(color[0] * factor),
        int(color[1] * factor),
        int(color[2] * factor),
    )
