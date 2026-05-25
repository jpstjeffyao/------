# -*- coding: utf-8 -*-
"""
Neon Breaker — 玩家角色 Astra
可操控的主角，支援移動、跳躍、二段跳、衝刺、射擊、切換武器。
所有位置使用浮點數運算，僅在繪製時轉為整數。
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import pygame
from pygame.math import Vector2

from src.settings import (
    LOGICAL_WIDTH,
    GRAVITY,
    TERMINAL_VELOCITY,
    PLAYER_SPEED,
    PLAYER_JUMP_FORCE,
    PLAYER_MAX_HP,
    PLAYER_DASH_SPEED,
    PLAYER_DASH_DURATION,
    PLAYER_DASH_COOLDOWN,
    PLAYER_INVINCIBLE_TIME,
    PLAYER_MAX_JUMPS,
    PLAYER_SIZE,
    GROUND_Y,
)
from src.weapons.assault_rifle import AssaultRifle
from src.weapons.plasma_cannon import PlasmaCannon
from src.weapons.weapon_base import Weapon

if TYPE_CHECKING:
    from src.graphics.sprite_factory import SpriteFactory

# === 動畫常數 ===
_ANIM_SPEED_IDLE: float = 0.5       # 待機動畫：每幀持續秒數
_ANIM_SPEED_RUN: float = 0.12       # 跑步動畫：每幀持續秒數
_FLICKER_INTERVAL: float = 0.06     # 無敵閃爍間隔（秒）


class Player(pygame.sprite.Sprite):
    """
    玩家角色 — Astra。

    操作方式:
      - ← → : 水平移動
      - ↑    : 跳躍 / 二段跳
      - Z    : 射擊（當前武器）
      - X    : 衝刺（附帶短暫無敵）
      - C    : 切換武器
    """

    # ------------------------------------------------------------------
    # 初始化
    # ------------------------------------------------------------------

    def __init__(
        self,
        x: float,
        y: float,
        sprite_factory: SpriteFactory,
        bullet_group: pygame.sprite.Group,
        effect_group: pygame.sprite.Group,
    ) -> None:
        """
        初始化玩家。

        參數:
            x:              初始 X 座標
            y:              初始 Y 座標
            sprite_factory: 精靈工廠（取得玩家動畫用）
            bullet_group:   子彈精靈群組（射擊時將子彈加入此群組）
            effect_group:   特效精靈群組（衝刺殘影、槍口火焰等）
        """
        super().__init__()

        # === 外部參考 ===
        self.sprite_factory: SpriteFactory = sprite_factory
        self.bullet_group: pygame.sprite.Group = bullet_group
        self.effect_group: pygame.sprite.Group = effect_group

        # === 位置與物理 ===
        self.pos: Vector2 = Vector2(x, y)          # 浮點座標
        self.vel: Vector2 = Vector2(0.0, 0.0)      # 速度向量
        self.speed: float = float(PLAYER_SPEED)    # 水平移動速度
        self.facing_right: bool = True              # 面朝方向
        self.on_ground: bool = False                # 是否站在地面
        self.jump_count: int = 0                    # 已使用跳躍次數
        self.max_jumps: int = PLAYER_MAX_JUMPS      # 最大跳躍次數 (可被升級)

        # === 生命值 ===
        self.max_hp: int = PLAYER_MAX_HP
        self.hp: int = self.max_hp

        # === 衝刺系統 ===
        self.is_dashing: bool = False               # 是否正在衝刺
        self.dash_timer: float = 0.0                # 衝刺剩餘時間
        self.dash_cooldown: float = PLAYER_DASH_COOLDOWN # 衝刺冷卻時間 (可被升級修改)
        self.dash_cooldown_timer: float = 0.0       # 衝刺冷卻剩餘時間

        # === 無敵系統 ===
        self.is_invincible: bool = False            # 是否處於無敵狀態
        self.invincible_timer: float = 0.0          # 無敵剩餘時間

        # === 武器系統 ===
        self.weapons: list[Weapon] = [
            AssaultRifle(),    # 預設武器：突擊步槍
            PlasmaCannon(),    # 預設武器：電漿砲
        ]
        self.current_weapon_index: int = 0          # 當前武器索引

        # === 動畫系統 ===
        self.current_anim: str = "player_idle"      # 當前動畫名稱
        self.frame_index: int = 0                   # 當前動畫幀索引
        self.frame_timer: float = 0.0               # 幀計時器

        # === 計分 ===
        self.score: int = 0

        # === 輸入防彈跳（防止單次按鍵重複觸發）===
        self._prev_c_pressed: bool = False          # 上一幀 C 鍵狀態
        self._prev_x_pressed: bool = False          # 上一幀 X 鍵狀態

        # === 精靈圖像初始化 ===
        self.image: pygame.Surface = self._get_current_frame()
        self.rect: pygame.Rect = self.image.get_rect()
        self.rect.topleft = (int(self.pos.x), int(self.pos.y))

    # ------------------------------------------------------------------
    # 輸入處理
    # ------------------------------------------------------------------

    def handle_input(self, keys: pygame.key.ScancodeWrapper) -> None:
        """
        處理鍵盤輸入。

        參數:
            keys: pygame.key.get_pressed() 的回傳值
        """
        # --- 水平移動 ---
        if not self.is_dashing:
            # 衝刺期間不接受移動輸入
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.vel.x = -self.speed
                self.facing_right = False
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.vel.x = self.speed
                self.facing_right = True
            else:
                self.vel.x = 0.0

        # --- 跳躍（按住會重複觸發，但受跳躍次數限制）---
        if keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_SPACE]:
            if self.on_ground or self.jump_count < self.max_jumps:
                # 使用事件去彈跳更佳，但此處用簡易方式：
                # 只在速度 >= 0 時允許（防止連續快速跳）
                if self.vel.y >= PLAYER_JUMP_FORCE * 0.5:
                    self._jump()

        # --- 射擊（Z 鍵，持續按住連射）---
        if keys[pygame.K_z]:
            self.shoot()

        # --- 衝刺（X 鍵，單次觸發）---
        x_pressed: bool = keys[pygame.K_x]
        if x_pressed and not self._prev_x_pressed:
            self.dash()
        self._prev_x_pressed = x_pressed

        # --- 切換武器（C 鍵，單次觸發）---
        c_pressed: bool = keys[pygame.K_c]
        if c_pressed and not self._prev_c_pressed:
            self.switch_weapon()
        self._prev_c_pressed = c_pressed

    # ------------------------------------------------------------------
    # 每幀更新
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """
        更新玩家狀態（物理、計時器、動畫）。

        參數:
            dt: 幀間隔時間（秒）
        """
        # --- 衝刺邏輯 ---
        self._update_dash(dt)

        # --- 重力 ---
        if not self.is_dashing:
            self.vel.y += GRAVITY * dt
            # 限制最大下墜速度
            if self.vel.y > TERMINAL_VELOCITY:
                self.vel.y = TERMINAL_VELOCITY

        # --- 移動 ---
        self.pos += self.vel * dt

        # --- 地面碰撞 ---
        if self.pos.y + PLAYER_SIZE[1] >= GROUND_Y:
            self.pos.y = GROUND_Y - PLAYER_SIZE[1]
            self.vel.y = 0.0
            self.on_ground = True
            self.jump_count = 0
        else:
            self.on_ground = False

        # --- 螢幕邊界限制 ---
        # 允許玩家向右無限移動（橫向捲軸），但防止向左走出當前攝影機畫面
        camera_x = 0.0
        if hasattr(self, "game_ref") and hasattr(self.game_ref, "camera"):
            camera_x = self.game_ref.camera.offset_x
            
        if self.pos.x < camera_x:
            self.pos.x = camera_x

        # --- 無敵計時器 ---
        if self.is_invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.is_invincible = False
                self.invincible_timer = 0.0

        # --- 衝刺冷卻 ---
        if self.dash_cooldown_timer > 0:
            self.dash_cooldown_timer -= dt

        # --- 武器冷卻 ---
        for weapon in self.weapons:
            weapon.update(dt)

        # --- 動畫更新 ---
        self._update_animation(dt)

        # --- 同步碰撞箱 ---
        self.rect.topleft = (int(self.pos.x), int(self.pos.y))

    # ------------------------------------------------------------------
    # 繪製
    # ------------------------------------------------------------------

    def draw(self, surface: pygame.Surface, camera: Optional[object] = None) -> None:
        """
        繪製玩家角色。無敵時會閃爍。

        參數:
            surface: 目標繪製表面
            camera:  攝影機物件（可選）
        """
        # 無敵閃爍：根據計時器決定是否跳過繪製
        if self.is_invincible:
            # 用計時器的小數部分產生閃爍效果
            if int(self.invincible_timer / _FLICKER_INTERVAL) % 2 == 0:
                return  # 此幀不繪製（閃爍效果）

        # 取得當前動畫幀
        frame: pygame.Surface = self._get_current_frame()

        # 根據面朝方向翻轉圖像
        if not self.facing_right:
            frame = pygame.transform.flip(frame, True, False)

        # 計算繪製位置
        draw_x: int = int(self.pos.x)
        draw_y: int = int(self.pos.y)

        if camera is not None:
            try:
                if hasattr(camera, 'apply_rect'):
                    screen_rect = camera.apply_rect(self.rect)
                    draw_x = screen_rect.x
                    draw_y = screen_rect.y
                elif hasattr(camera, 'apply'):
                    offset = camera.apply(self.rect)
                    # 支援回傳 Rect 或 tuple
                    if isinstance(offset, tuple):
                        draw_x, draw_y = offset[0], offset[1]
                    else:
                        draw_x, draw_y = offset.x, offset.y
            except Exception:
                pass

        surface.blit(frame, (draw_x, draw_y))

    # ------------------------------------------------------------------
    # 戰鬥系統
    # ------------------------------------------------------------------

    def take_damage(self, amount: int) -> None:
        """
        玩家受傷。無敵狀態下不受傷害。

        參數:
            amount: 傷害值
        """
        if self.is_invincible:
            return  # 無敵中，忽略傷害

        self.hp -= amount
        if self.hp < 0:
            self.hp = 0

        # 受傷後啟動無敵時間
        self.is_invincible = True
        self.invincible_timer = PLAYER_INVINCIBLE_TIME

    def shoot(self) -> None:
        """
        使用當前武器射擊。射擊成功時產生槍口火焰特效。
        """
        weapon: Weapon = self.weapons[self.current_weapon_index]

        # 檢查武器是否可以射擊
        if not weapon.can_fire():
            return

        # 射擊方向
        direction: float = 1.0 if self.facing_right else -1.0

        # 計算槍口位置（玩家中心偏移）
        muzzle_offset_x: float = PLAYER_SIZE[0] if self.facing_right else 0.0
        muzzle_offset_y: float = PLAYER_SIZE[1] * 0.4  # 略高於中心
        muzzle_pos = Vector2(
            self.pos.x + muzzle_offset_x,
            self.pos.y + muzzle_offset_y,
        )

        # 發射武器
        exp_group = getattr(self, "game_ref", None).explosions if hasattr(getattr(self, "game_ref", None), "explosions") else None
        weapon.fire(
            pos=muzzle_pos,
            direction=direction,
            bullet_group=self.bullet_group,
            sprite_factory=self.sprite_factory,
            explosion_group=exp_group,
            parent_vel=self.vel
        )

        # 產生槍口火焰特效
        self._create_muzzle_flash(muzzle_pos)

    def dash(self) -> None:
        """
        執行衝刺。冷卻中則不動作。
        衝刺期間玩家無敵且水平速度固定。
        """
        # 檢查冷卻
        if self.dash_cooldown_timer > 0 or self.is_dashing:
            return

        # 啟動衝刺
        self.is_dashing = True
        self.dash_timer = PLAYER_DASH_DURATION

        # 衝刺方向
        dash_dir: float = 1.0 if self.facing_right else -1.0
        self.vel.x = PLAYER_DASH_SPEED * dash_dir
        self.vel.y = 0.0  # 衝刺時不受重力

        # 衝刺期間無敵
        self.is_invincible = True
        self.invincible_timer = PLAYER_DASH_DURATION

        # 產生衝刺殘影特效
        self._create_dash_ghost()

    def switch_weapon(self) -> None:
        """
        切換至下一把武器（循環切換）。
        """
        if len(self.weapons) <= 1:
            return  # 只有一把武器，無需切換

        self.current_weapon_index = (self.current_weapon_index + 1) % len(self.weapons)

    def get_weapon_name(self) -> str:
        """
        取得當前武器的顯示名稱。

        回傳:
            武器中文名稱字串
        """
        return self.weapons[self.current_weapon_index].name

    def is_alive(self) -> bool:
        """
        判斷玩家是否存活。

        回傳:
            True 表示 HP > 0
        """
        return self.hp > 0

    # ------------------------------------------------------------------
    # 私有：衝刺邏輯
    # ------------------------------------------------------------------

    def _update_dash(self, dt: float) -> None:
        """
        更新衝刺狀態計時器。

        參數:
            dt: 幀間隔時間（秒）
        """
        if not self.is_dashing:
            return

        self.dash_timer -= dt
        if self.dash_timer <= 0:
            # 衝刺結束
            self.is_dashing = False
            self.dash_timer = 0.0
            self.dash_cooldown_timer = self.dash_cooldown
            self.vel.x = 0.0  # 停止衝刺慣性

    # ------------------------------------------------------------------
    # 私有：跳躍
    # ------------------------------------------------------------------

    def _jump(self) -> None:
        """執行跳躍（含二段跳）。"""
        self.vel.y = PLAYER_JUMP_FORCE
        self.on_ground = False
        self.jump_count += 1

    # ------------------------------------------------------------------
    # 私有：動畫系統
    # ------------------------------------------------------------------

    def _update_animation(self, dt: float) -> None:
        """
        根據玩家狀態決定播放的動畫，並推進幀計時器。

        參數:
            dt: 幀間隔時間（秒）
        """
        # 決定應播放的動畫
        new_anim: str = self._determine_animation()

        # 若動畫切換，重設幀索引
        if new_anim != self.current_anim:
            self.current_anim = new_anim
            self.frame_index = 0
            self.frame_timer = 0.0

        # 決定動畫速度
        if self.current_anim == "player_run":
            anim_speed = _ANIM_SPEED_RUN
        else:
            anim_speed = _ANIM_SPEED_IDLE

        # 推進計時器
        self.frame_timer += dt
        if self.frame_timer >= anim_speed:
            self.frame_timer -= anim_speed
            # 取得此動畫的總幀數
            total_frames = self._get_frame_count(self.current_anim)
            self.frame_index = (self.frame_index + 1) % max(total_frames, 1)

        # 更新 image 用於碰撞等（rect 大小）
        self.image = self._get_current_frame()

    def _determine_animation(self) -> str:
        """
        根據玩家當前狀態決定動畫名稱。

        回傳:
            動畫名稱字串
        """
        if self.is_dashing:
            return "player_dash"
        if not self.on_ground:
            return "player_jump"
        if abs(self.vel.x) > 1.0:
            return "player_run"
        return "player_idle"

    def _get_current_frame(self) -> pygame.Surface:
        """
        從精靈工廠取得當前動畫幀。
        若精靈工廠尚未就緒，回傳純色佔位圖。

        回傳:
            pygame.Surface 動畫幀圖像
        """
        try:
            return self.sprite_factory.get(self.current_anim, self.frame_index)
        except (KeyError, IndexError, AttributeError):
            # 精靈工廠未準備好，使用佔位色塊
            placeholder = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
            placeholder.fill((0, 240, 255))  # 霓虹藍佔位色
            return placeholder

    def _get_frame_count(self, anim_name: str) -> int:
        """
        取得指定動畫的總幀數。

        參數:
            anim_name: 動畫名稱

        回傳:
            幀數（若查詢失敗回傳 1）
        """
        try:
            frames = self.sprite_factory.get_frames(anim_name)
            return len(frames)
        except (KeyError, AttributeError):
            # 依據已知設計文件提供的預設值
            defaults = {
                "player_idle": 2,
                "player_run": 4,
                "player_jump": 1,
                "player_dash": 1,
            }
            return defaults.get(anim_name, 1)

    # ------------------------------------------------------------------
    # 私有：特效產生
    # ------------------------------------------------------------------

    def _create_muzzle_flash(self, pos: Vector2) -> None:
        """
        在指定位置產生槍口火焰特效。

        參數:
            pos: 槍口世界座標
        """
        try:
            from src.graphics.effects import MuzzleFlash
            color = self.weapons[self.current_weapon_index].get_color()
            
            # 將雙向的偏移量傳給 MuzzleFlash，讓它在角色轉身時能正確定位
            offset_right = PLAYER_SIZE[0] + 4
            offset_left = -4
            offset_y = PLAYER_SIZE[1] * 0.4
            
            flash = MuzzleFlash(parent=self, offset_right=offset_right, offset_left=offset_left, offset_y=offset_y, color=color, facing_right=self.facing_right)
            self.effect_group.add(flash)
        except ImportError:
            # effects 模組尚未實作，靜默忽略
            pass

    def _create_dash_ghost(self) -> None:
        """
        在當前位置產生衝刺殘影特效。
        """
        try:
            from src.graphics.effects import DashGhost
            frame = self._get_current_frame()
            if not self.facing_right:
                frame = pygame.transform.flip(frame, True, False)
            ghost = DashGhost(
                image=frame,
                pos=Vector2(self.pos),
            )
            self.effect_group.add(ghost)
        except ImportError:
            # effects 模組尚未實作，靜默忽略
            pass
