# -*- coding: utf-8 -*-
"""
Neon Breaker — 全域設定常數
定義螢幕尺寸、FPS、玩家屬性、武器屬性、敵人屬性等所有遊戲常數。
"""

# === 顯示設定 ===
LOGICAL_WIDTH = 320        # 邏輯解析度寬度（像素藝術用低解析度）
LOGICAL_HEIGHT = 180       # 邏輯解析度高度
WINDOW_SCALE = 4           # 視窗放大倍數
WINDOW_WIDTH = LOGICAL_WIDTH * WINDOW_SCALE    # 1280
WINDOW_HEIGHT = LOGICAL_HEIGHT * WINDOW_SCALE  # 720
TARGET_FPS = 60            # 目標幀率
GAME_TITLE = "NEON BREAKER"  # 遊戲標題

# === 物理設定 ===
GRAVITY = 600              # 重力加速度（像素/秒²）
TERMINAL_VELOCITY = 400    # 最大下墜速度

# === 玩家設定 ===
PLAYER_SPEED = 120         # 水平移動速度（像素/秒）
PLAYER_JUMP_FORCE = -280   # 跳躍力（向上為負）
PLAYER_MAX_HP = 100        # 最大生命值
PLAYER_DASH_SPEED = 350    # 衝刺速度（像素/秒）
PLAYER_DASH_DURATION = 0.15  # 衝刺持續時間（秒）
PLAYER_DASH_COOLDOWN = 0.8   # 衝刺冷卻時間（秒）
PLAYER_INVINCIBLE_TIME = 0.3  # 受傷後無敵時間（秒）
PLAYER_MAX_JUMPS = 2       # 最大跳躍次數（含二段跳）
PLAYER_SIZE = (12, 20)     # 玩家碰撞箱尺寸（像素）

# === 武器設定 ===
WEAPONS = {
    "assault_rifle": {
        "name": "突擊步槍",
        "damage": 8,
        "fire_rate": 8.0,       # 每秒發射次數
        "bullet_speed": 400,    # 子彈速度（像素/秒）
        "bullet_size": (4, 2),  # 子彈尺寸
        "bullet_lifetime": 2.0, # 子彈存活時間（秒）
        "pattern": "single",    # 射擊模式
        "spread": 0,            # 散射角度
        "piercing": 0,          # 穿透次數
        "color_key": "neon_blue",  # 子彈顏色鍵
    },
    "plasma_cannon": {
        "name": "電漿砲",
        "damage": 25,
        "fire_rate": 2.0,
        "bullet_speed": 250,
        "bullet_size": (6, 6),
        "bullet_lifetime": 3.0,
        "pattern": "single",
        "spread": 0,
        "piercing": 0,
        "explosion_radius": 20,  # 爆炸半徑
        "color_key": "warning_orange",
    },
    "beam_rifle": {
        "name": "光束步槍",
        "damage": 3,            # 每 tick 傷害
        "fire_rate": 30.0,      # 持續射擊（高射速模擬光束）
        "bullet_speed": 600,
        "bullet_size": (8, 1),
        "bullet_lifetime": 0.5,
        "pattern": "beam",
        "spread": 0,
        "piercing": 99,         # 穿透所有敵人
        "color_key": "electric_purple",
    },
    "missile_launcher": {
        "name": "飛彈發射器",
        "damage": 20,
        "fire_rate": 1.5,
        "bullet_speed": 150,
        "bullet_size": (5, 3),
        "bullet_lifetime": 4.0,
        "pattern": "homing",    # 追蹤模式
        "spread": 0,
        "piercing": 0,
        "homing_strength": 3.0, # 追蹤轉向強度
        "explosion_radius": 15,
        "color_key": "neon_pink",
    },
}

# === 敵人設定 ===
ENEMIES = {
    "drone": {
        "name": "無人機",
        "hp": 15,
        "speed": 80,
        "damage": 5,
        "score": 100,
        "fire_rate": 1.5,
        "vision_range": 400,
        "shoot_range": 80,
        "size": (10, 8),
    },
    "android": {
        "name": "突擊機器人",
        "hp": 30,
        "speed": 50,
        "damage": 8,
        "score": 200,
        "fire_rate": 2.0,
        "vision_range": 400,
        "shoot_range": 70,
        "size": (10, 16),
    },
    "sniper": {
        "name": "狙擊單位",
        "hp": 20,
        "speed": 0,
        "damage": 20,
        "score": 300,
        "fire_rate": 0.5,
        "vision_range": 500,
        "shoot_range": 350,
        "size": (10, 14),
        "aim_time": 1.5,       # 瞄準時間（秒）
    },
    "heavy_mech": {
        "name": "重裝單位",
        "hp": 80,
        "speed": 25,
        "damage": 15,
        "score": 500,
        "fire_rate": 0.8,
        "vision_range": 400,
        "shoot_range": 60,
        "size": (16, 20),
    },
}

# === Boss 設定 ===
BOSSES = {
    "titan01": {
        "name": "Titan-01",
        "hp": 300,
        "score": 5000,
        "size": (40, 36),
        "phases": [
            {"threshold": 1.0, "name": "Phase 1"},   # HP 100%~60%
            {"threshold": 0.6, "name": "Phase 2"},    # HP 60%~30%
            {"threshold": 0.3, "name": "Phase 3"},    # HP 30%~0%
        ],
    },
    "eve_guardian": {
        "name": "EVE Guardian",
        "hp": 500,
        "score": 10000,
        "size": (36, 40),
        "phases": [
            {"threshold": 1.0, "name": "Phase 1"},
            {"threshold": 0.6, "name": "Phase 2"},
            {"threshold": 0.3, "name": "Phase 3"},
        ],
    },
}

# === 升級設定 ===
UPGRADE_CHOICES_COUNT = 3   # 每次升級提供的選項數量

# === 粒子設定 ===
MAX_PARTICLES = 200         # 粒子數量上限

# === 地板設定 ===
GROUND_Y = 160             # 地面 Y 座標（邏輯座標）
