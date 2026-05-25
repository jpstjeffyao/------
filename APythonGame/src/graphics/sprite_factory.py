# -*- coding: utf-8 -*-
"""
Neon Breaker — 程式化圖形產生器
所有遊戲 Sprite 都在初始化時以程式碼動態生成（Procedural Art）。
"""

import pygame
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT
from src.graphics.colors import (
    NEON_BLUE, NEON_PINK, ELECTRIC_PURPLE, WARNING_ORANGE, ENERGY_GREEN,
    STEEL_GRAY, DARK_STEEL, HOLO_WHITE, glow_color
)

class SpriteFactory:
    """單例模式的 Sprite 工廠"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SpriteFactory, cls).__new__(cls)
            cls._instance.sprites = {}
            cls._instance.initialized = False
        return cls._instance

    def create_all(self):
        """生成所有遊戲所需的 Sprite，緩存到 self.sprites 字典中。"""
        if self.initialized:
            return

        self._create_player_sprites()
        self._create_enemy_sprites()
        self._create_boss_sprites()
        self._create_projectile_sprites()
        self._create_pickup_sprites()
        
        # 為了效能，將所有生成的 surface 轉換為具有 alpha 通道的最佳化格式
        for key, surface_or_list in self.sprites.items():
            if isinstance(surface_or_list, list):
                self.sprites[key] = [s.convert_alpha() for s in surface_or_list]
            else:
                self.sprites[key] = surface_or_list.convert_alpha()

        self.initialized = True

    def get(self, name: str, frame: int = 0) -> pygame.Surface:
        """取得指定的 Sprite 或動畫幀"""
        item = self.sprites.get(name)
        if item is None:
            # 回傳預設的紫色方塊防止當機
            surf = pygame.Surface((16, 16), pygame.SRCALPHA)
            surf.fill((255, 0, 255))
            return surf
            
        if isinstance(item, list):
            return item[frame % len(item)]
        return item

    def get_frames(self, name: str) -> list[pygame.Surface]:
        """取得指定名稱的所有動畫幀"""
        item = self.sprites.get(name)
        if isinstance(item, list):
            return item
        return [item] if item else []

    def _create_player_sprites(self):
        """生成玩家 (Astra) Sprite"""
        # 16x24 pixels
        w, h = 16, 24
        
        # idle 幀
        idle_frames = []
        for i in range(2):
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            offset_y = i  # 呼吸動畫的微小上下浮動
            
            # 頭髮 (Neon Blue)
            pygame.draw.rect(surf, NEON_BLUE, (3, 2 + offset_y, 10, 8))
            # 臉部 (Dark)
            pygame.draw.rect(surf, DARK_STEEL, (4, 4 + offset_y, 8, 6))
            # 眼罩/護目鏡 (Cyan)
            pygame.draw.rect(surf, (0, 255, 255), (5, 6 + offset_y, 6, 2))
            
            # 身體/戰術服 (Dark Blue/Teal)
            pygame.draw.rect(surf, (20, 40, 60), (4, 10 + offset_y, 8, 8))
            # 裝甲點綴 (Neon Blue)
            pygame.draw.rect(surf, NEON_BLUE, (5, 12 + offset_y, 6, 2))
            
            # 腿部
            pygame.draw.rect(surf, (20, 20, 30), (5, 18 + offset_y, 2, 6 - offset_y))
            pygame.draw.rect(surf, (20, 20, 30), (9, 18 + offset_y, 2, 6 - offset_y))
            
            # 武器 (手持)
            pygame.draw.rect(surf, STEEL_GRAY, (8, 12 + offset_y, 8, 3))
            
            idle_frames.append(surf)
            
        self.sprites['player_idle'] = idle_frames
        
        # run 幀
        run_frames = []
        for i in range(4):
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            # 身體稍微前傾
            # 頭髮
            pygame.draw.rect(surf, NEON_BLUE, (4, 3, 10, 8))
            # 臉
            pygame.draw.rect(surf, DARK_STEEL, (5, 5, 8, 6))
            # 眼罩
            pygame.draw.rect(surf, (0, 255, 255), (6, 7, 6, 2))
            # 身體
            pygame.draw.rect(surf, (20, 40, 60), (5, 11, 8, 8))
            # 武器
            pygame.draw.rect(surf, STEEL_GRAY, (9, 13, 7, 3))
            
            # 跑步腿部動畫
            if i == 0:
                pygame.draw.rect(surf, (20, 20, 30), (4, 19, 3, 5))  # 前腿
                pygame.draw.rect(surf, (20, 20, 30), (9, 17, 3, 5))  # 後腿
            elif i == 1:
                pygame.draw.rect(surf, (20, 20, 30), (6, 19, 3, 5))
                pygame.draw.rect(surf, (20, 20, 30), (7, 19, 3, 5))
            elif i == 2:
                pygame.draw.rect(surf, (20, 20, 30), (9, 19, 3, 5))  # 前腿換邊
                pygame.draw.rect(surf, (20, 20, 30), (4, 17, 3, 5))
            else:
                pygame.draw.rect(surf, (20, 20, 30), (7, 19, 3, 5))
                pygame.draw.rect(surf, (20, 20, 30), (6, 19, 3, 5))
                
            run_frames.append(surf)
            
        self.sprites['player_run'] = run_frames
        
        # jump 幀
        jump_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(jump_surf, NEON_BLUE, (3, 1, 10, 8))
        pygame.draw.rect(jump_surf, DARK_STEEL, (4, 3, 8, 6))
        pygame.draw.rect(jump_surf, (0, 255, 255), (5, 5, 6, 2))
        pygame.draw.rect(jump_surf, (20, 40, 60), (4, 9, 8, 8))
        pygame.draw.rect(jump_surf, STEEL_GRAY, (8, 11, 8, 3))
        # 蜷縮的腿
        pygame.draw.rect(jump_surf, (20, 20, 30), (4, 17, 4, 3))
        pygame.draw.rect(jump_surf, (20, 20, 30), (9, 16, 4, 3))
        self.sprites['player_jump'] = [jump_surf]
        
        # dash 幀 (稍微拉長)
        dash_surf = pygame.Surface((w+4, h), pygame.SRCALPHA)
        pygame.draw.rect(dash_surf, NEON_BLUE, (1, 4, 14, 6))
        pygame.draw.rect(dash_surf, DARK_STEEL, (6, 5, 8, 5))
        pygame.draw.rect(dash_surf, (0, 255, 255), (8, 6, 6, 2))
        pygame.draw.rect(dash_surf, (20, 40, 60), (4, 10, 10, 6))
        pygame.draw.rect(dash_surf, STEEL_GRAY, (10, 11, 8, 2))
        pygame.draw.rect(dash_surf, (20, 20, 30), (2, 16, 8, 2)) # 拖曳的腿
        self.sprites['player_dash'] = [dash_surf]

    def _create_enemy_sprites(self):
        """生成敵人 Sprite"""
        # Drone (10x8)
        drone_frames = []
        for i in range(2):
            surf = pygame.Surface((10, 8), pygame.SRCALPHA)
            y_off = i
            # 核心
            pygame.draw.rect(surf, DARK_STEEL, (2, 1+y_off, 6, 6))
            # 眼睛
            pygame.draw.rect(surf, NEON_PINK, (6, 3+y_off, 2, 2))
            # 翅膀
            pygame.draw.rect(surf, STEEL_GRAY, (0, 3+y_off, 2, 2))
            pygame.draw.rect(surf, STEEL_GRAY, (8, 3+y_off, 2, 2))
            drone_frames.append(surf)
        self.sprites['drone'] = drone_frames

        # Android (10x16)
        android_frames = []
        for i in range(2):
            surf = pygame.Surface((10, 16), pygame.SRCALPHA)
            y_off = i
            # 身體
            pygame.draw.rect(surf, STEEL_GRAY, (2, 4+y_off, 6, 8))
            # 頭
            pygame.draw.rect(surf, DARK_STEEL, (3, 1+y_off, 4, 3))
            # 紅色面甲
            pygame.draw.rect(surf, NEON_PINK, (5, 2+y_off, 2, 1))
            # 槍臂
            pygame.draw.rect(surf, (80, 80, 80), (0, 6+y_off, 4, 2))
            # 腿
            pygame.draw.rect(surf, DARK_STEEL, (2, 12+y_off, 2, 4-y_off))
            pygame.draw.rect(surf, DARK_STEEL, (6, 12+y_off, 2, 4-y_off))
            android_frames.append(surf)
        self.sprites['android'] = android_frames

        # Sniper (10x14)
        sniper_frames = []
        for i in range(2):
            surf = pygame.Surface((10, 14), pygame.SRCALPHA)
            # 瘦長身體
            pygame.draw.rect(surf, (40, 40, 50), (3, 2, 4, 8))
            # 眼睛發光
            pygame.draw.rect(surf, NEON_PINK, (5, 3, 2, 2))
            # 狙擊槍
            pygame.draw.rect(surf, STEEL_GRAY, (0, 6, 10, 2))
            # 腿
            pygame.draw.rect(surf, DARK_STEEL, (3, 10, 2, 4))
            pygame.draw.rect(surf, DARK_STEEL, (5, 10, 2, 4))
            sniper_frames.append(surf)
        self.sprites['sniper'] = sniper_frames

        # Heavy Mech (16x20)
        heavy_frames = []
        for i in range(2):
            surf = pygame.Surface((16, 20), pygame.SRCALPHA)
            y_off = i % 2
            # 寬大身體
            pygame.draw.rect(surf, DARK_STEEL, (2, 2+y_off, 12, 12))
            # 裝甲
            pygame.draw.rect(surf, STEEL_GRAY, (1, 4+y_off, 14, 8))
            # 眼睛
            pygame.draw.rect(surf, WARNING_ORANGE, (4, 6+y_off, 8, 2))
            # 腿
            pygame.draw.rect(surf, (30, 30, 30), (2, 14+y_off, 4, 6-y_off))
            pygame.draw.rect(surf, (30, 30, 30), (10, 14+y_off, 4, 6-y_off))
            heavy_frames.append(surf)
        self.sprites['heavy_mech'] = heavy_frames

    def _create_boss_sprites(self):
        """生成 Boss Sprite"""
        # Titan-01 (40x36)
        titan_frames = []
        for i in range(2):
            surf = pygame.Surface((40, 36), pygame.SRCALPHA)
            y_off = i * 2
            # 主體
            pygame.draw.rect(surf, DARK_STEEL, (10, 5+y_off, 20, 20))
            # 裝甲板
            pygame.draw.rect(surf, STEEL_GRAY, (5, 10+y_off, 30, 10))
            # 飛彈莢艙
            pygame.draw.rect(surf, (50, 50, 60), (2, 2+y_off, 8, 12))
            pygame.draw.rect(surf, (50, 50, 60), (30, 2+y_off, 8, 12))
            # 核心發光
            pygame.draw.rect(surf, WARNING_ORANGE, (15, 12+y_off, 10, 6))
            pygame.draw.rect(surf, HOLO_WHITE, (17, 14+y_off, 6, 2))
            # 腿
            pygame.draw.rect(surf, DARK_STEEL, (8, 25+y_off, 8, 11-y_off))
            pygame.draw.rect(surf, DARK_STEEL, (24, 25+y_off, 8, 11-y_off))
            titan_frames.append(surf)
        self.sprites['titan01'] = titan_frames

        # EVE Guardian (36x40)
        eve_frames = []
        for i in range(2):
            surf = pygame.Surface((36, 40), pygame.SRCALPHA)
            y_off = i * 2
            # 外圍軌道/屏障結構
            pygame.draw.ellipse(surf, ELECTRIC_PURPLE, (2, 4+y_off, 32, 32), 2)
            # 核心方塊 (菱形)
            points = [(18, 10+y_off), (26, 20+y_off), (18, 30+y_off), (10, 20+y_off)]
            pygame.draw.polygon(surf, DARK_STEEL, points)
            # 中心眼睛
            pygame.draw.circle(surf, NEON_PINK, (18, 20+y_off), 4)
            pygame.draw.circle(surf, HOLO_WHITE, (18, 20+y_off), 1)
            eve_frames.append(surf)
        self.sprites['eve_guardian'] = eve_frames

    def _create_projectile_sprites(self):
        """生成投射物 Sprite"""
        # Neon Blue Bullet (Player)
        surf = pygame.Surface((8, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, glow_color(NEON_BLUE, 0.4), (0, 0, 8, 6))
        pygame.draw.rect(surf, NEON_BLUE, (2, 2, 4, 2))
        pygame.draw.rect(surf, HOLO_WHITE, (3, 2, 2, 2))
        self.sprites['bullet_neon_blue'] = surf

        # Neon Pink Bullet (Enemy)
        surf = pygame.Surface((8, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, glow_color(NEON_PINK, 0.4), (0, 0, 8, 6))
        pygame.draw.rect(surf, NEON_PINK, (2, 2, 4, 2))
        pygame.draw.rect(surf, HOLO_WHITE, (3, 2, 2, 2))
        self.sprites['bullet_neon_pink'] = surf

        # Plasma (6x6)
        surf = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(surf, glow_color(WARNING_ORANGE, 0.5), (5, 5), 5)
        pygame.draw.circle(surf, WARNING_ORANGE, (5, 5), 3)
        pygame.draw.circle(surf, HOLO_WHITE, (5, 5), 1)
        self.sprites['bullet_plasma'] = surf

        # Beam (8x1 -> drawn a bit larger for glow)
        surf = pygame.Surface((10, 3), pygame.SRCALPHA)
        pygame.draw.rect(surf, glow_color(ELECTRIC_PURPLE, 0.6), (0, 0, 10, 3))
        pygame.draw.rect(surf, HOLO_WHITE, (1, 1, 8, 1))
        self.sprites['bullet_beam'] = surf

        # Missile (5x3)
        surf = pygame.Surface((9, 5), pygame.SRCALPHA)
        pygame.draw.rect(surf, glow_color(WARNING_ORANGE, 0.3), (0, 1, 9, 3))
        pygame.draw.rect(surf, STEEL_GRAY, (2, 1, 5, 3))
        pygame.draw.rect(surf, NEON_PINK, (7, 1, 2, 3))  # 彈頭
        self.sprites['bullet_missile'] = surf

    def _create_pickup_sprites(self):
        """生成掉落物 Sprite"""
        # HP
        surf = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(surf, glow_color(ENERGY_GREEN, 0.4), (5, 5), 5)
        pygame.draw.rect(surf, ENERGY_GREEN, (4, 2, 2, 6))
        pygame.draw.rect(surf, ENERGY_GREEN, (2, 4, 6, 2))
        self.sprites['pickup_hp'] = surf

        # Energy/Coin
        surf = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(surf, glow_color(NEON_BLUE, 0.4), (5, 5), 5)
        pygame.draw.polygon(surf, NEON_BLUE, [(5, 2), (7, 5), (5, 8), (3, 5)])
        self.sprites['pickup_energy'] = surf
