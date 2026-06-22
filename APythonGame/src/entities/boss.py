# -*- coding: utf-8 -*-
"""
Neon Breaker — Boss 基礎類別
處理多階段切換、無敵狀態、HP 繪製等通用邏輯。
"""

import pygame
from enum import Enum, auto
from src.settings import LOGICAL_WIDTH

class BossPhase(Enum):
    PHASE_1 = auto()
    PHASE_2 = auto()
    PHASE_3 = auto()
    TRANSITION = auto()

class Boss(pygame.sprite.Sprite):
    def __init__(self, x: float, y: float, config: dict, sprite_factory, sprite_name: str, bullet_group, effect_group):
        super().__init__()
        self.sprite_factory = sprite_factory
        self.sprite_name = sprite_name
        self.bullet_group = bullet_group
        self.effect_group = effect_group

        self.name = config.get("name", "BOSS")
        self.max_hp = config.get("hp", 1000)
        self.hp = self.max_hp
        self.score = config.get("score", 5000)
        self.size = config.get("size", (40, 40))
        
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        
        # 取得動畫幀
        self.frames = self.sprite_factory.get_frames(self.sprite_name)
        if not self.frames:
            surf = pygame.Surface(self.size)
            surf.fill((255, 0, 0))
            self.frames = [surf]
        self.frame_index = 0
        self.frame_timer = 0.0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=self.pos)

        # 階段設定
        self.phase = BossPhase.PHASE_1
        self.next_phase = None
        
        # 解析 threshold 設定
        phases_config = config.get("phases", [])
        self.phase_thresholds = {}
        for p in phases_config:
            if p["name"] == "Phase 2":
                self.phase_thresholds[BossPhase.PHASE_2] = p["threshold"]
            elif p["name"] == "Phase 3":
                self.phase_thresholds[BossPhase.PHASE_3] = p["threshold"]

        # 狀態控制
        self.is_invincible = False
        self.transition_timer = 0.0
        self.transition_duration = 2.0
        self.hit_flash_timer = 0.0
        
        # 攻擊計時器等可供子類使用
        self.timer_1 = 0.0
        self.timer_2 = 0.0

    def update(self, dt: float, player: pygame.sprite.Sprite):
        """更新 Boss 狀態"""
        self.hit_flash_timer -= dt
        
        # 動畫
        self.frame_timer += dt
        if self.frame_timer > 0.2:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]
            
        # 階段轉換中
        if self.phase == BossPhase.TRANSITION:
            self.transition_timer -= dt
            if self.transition_timer <= 0:
                self._enter_next_phase()
            return

        self._check_phase_transition()
        
        if not player.is_alive():
            return
            
        # 執行階段攻擊
        if self.phase == BossPhase.PHASE_1:
            self._phase1_attack(dt, player)
        elif self.phase == BossPhase.PHASE_2:
            self._phase2_attack(dt, player)
        elif self.phase == BossPhase.PHASE_3:
            self._phase3_attack(dt, player)
            
        self._move(dt, player)
        self.rect.center = self.pos

    def _check_phase_transition(self):
        """檢查是否達到下一階段的血量閾值"""
        hp_ratio = self.hp / self.max_hp
        
        # 降序檢查
        if BossPhase.PHASE_3 in self.phase_thresholds and hp_ratio <= self.phase_thresholds[BossPhase.PHASE_3] and self.phase.value < BossPhase.PHASE_3.value:
            self.phase = BossPhase.TRANSITION
            self.next_phase = BossPhase.PHASE_3
            self.is_invincible = True
            self.transition_timer = self.transition_duration
            self._on_phase_change()
        elif BossPhase.PHASE_2 in self.phase_thresholds and hp_ratio <= self.phase_thresholds[BossPhase.PHASE_2] and self.phase.value < BossPhase.PHASE_2.value:
            self.phase = BossPhase.TRANSITION
            self.next_phase = BossPhase.PHASE_2
            self.is_invincible = True
            self.transition_timer = self.transition_duration
            self._on_phase_change()

    def _enter_next_phase(self):
        self.phase = self.next_phase
        self.is_invincible = False
        self.timer_1 = 0.0
        self.timer_2 = 0.0

    def take_damage(self, amount: int):
        if self.is_invincible:
            return
            
        self.hp -= amount
        self.hit_flash_timer = 0.1
        if self.hp <= 0:
            self.hp = 0
            self.kill()
            
    # --- 子類需實作的方法 ---
    def _phase1_attack(self, dt: float, player: pygame.sprite.Sprite):
        pass
    def _phase2_attack(self, dt: float, player: pygame.sprite.Sprite):
        pass
    def _phase3_attack(self, dt: float, player: pygame.sprite.Sprite):
        pass
    def _move(self, dt: float, player: pygame.sprite.Sprite):
        pass
    def _on_phase_change(self):
        """階段切換時的視覺/音效回饋"""
        pass

    def draw(self, surface: pygame.Surface, camera=None):
        draw_pos = self.rect.topleft
        if camera:
            draw_pos = camera.apply_rect(self.rect).topleft

        if self.hit_flash_timer > 0 or (self.phase == BossPhase.TRANSITION and int(self.transition_timer * 10) % 2 == 0):
            # 閃白 (受擊或轉換階段時閃爍)
            flash = self.image.copy()
            flash.fill((255, 255, 255, 255), special_flags=pygame.BLEND_RGBA_MAX)
            surface.blit(flash, draw_pos)
        else:
            surface.blit(self.image, draw_pos)
