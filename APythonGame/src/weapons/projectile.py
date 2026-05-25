# -*- coding: utf-8 -*-
"""
Neon Breaker — 投射物系統
包含基礎子彈 (Projectile)、追蹤飛彈 (HomingProjectile)、爆炸 (Explosion)。
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Optional

import pygame
from pygame.math import Vector2

from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT
from src.graphics.colors import COLOR_MAP, glow_color, dim_color

if TYPE_CHECKING:
    from src.graphics.sprite_factory import SpriteFactory


class Projectile(pygame.sprite.Sprite):
    """
    基礎投射物（子彈）。

    使用浮點座標移動，僅在繪製時轉換為整數。
    支援穿透、存活時間、螢幕邊界判定。
    """

    def __init__(
        self,
        pos: Vector2,
        vel: Vector2,
        damage: int,
        lifetime: float,
        size: tuple[int, int],
        color: tuple[int, int, int],
        piercing: int = 0,
        owner: str = "player",
        sprite_factory: Optional[SpriteFactory] = None,
        sprite_name: Optional[str] = None,
        explosion_radius: int = 0,
        explosion_group: Optional[pygame.sprite.Group] = None,
    ) -> None:
        """
        初始化投射物。

        參數:
            pos:              起始位置（浮點 Vector2）
            vel:              速度向量（像素/秒）
            damage:           傷害值
            lifetime:         存活時間（秒）
            size:             碰撞箱尺寸 (寬, 高)
            color:            子彈顏色 RGB
            piercing:         可穿透敵人次數（0=不穿透）
            owner:            擁有者標籤 ('player' 或 'enemy')
            sprite_factory:   精靈工廠（可選，用於取得子彈貼圖）
            sprite_name:      子彈精靈名稱（可選）
            explosion_radius: 爆炸半徑（0=無爆炸）
            explosion_group:  爆炸特效專用群組
        """
        super().__init__()

        # === 物理屬性 ===
        self.pos: Vector2 = Vector2(pos)           # 浮點座標
        self.vel: Vector2 = Vector2(vel)           # 速度向量
        self.damage: int = damage                  # 傷害
        self.lifetime: float = lifetime            # 最大存活時間
        self.age: float = 0.0                      # 已存活時間
        self.piercing: int = piercing              # 剩餘穿透次數
        self.owner: str = owner                    # 擁有者
        self.color: tuple[int, int, int] = color   # 顏色
        self.explosion_radius: int = explosion_radius  # 爆炸半徑
        self.explosion_group = explosion_group     # 爆炸群組

        # === 圖像設定 ===
        self.sprite_image: Optional[pygame.Surface] = None
        if isinstance(color, pygame.Surface):
            self.sprite_image = color
            self.color = (255, 255, 255) # Dummy color
        elif sprite_factory and sprite_name:
            # 嘗試從精靈工廠取得子彈貼圖
            try:
                self.sprite_image = sprite_factory.get(sprite_name, 0)
            except (KeyError, IndexError):
                self.sprite_image = None

        # 若無精靈貼圖，建立純色矩形作為替代
        if self.sprite_image is not None:
            self.image: pygame.Surface = self.sprite_image.copy()
        else:
            actual_size = size if isinstance(size, tuple) else (max(1, size), max(1, size))
            self.image = pygame.Surface(actual_size, pygame.SRCALPHA)
            self.image.fill(self.color)

        self.rect: pygame.Rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))

    # ------------------------------------------------------------------
    # 更新邏輯
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """
        每幀更新子彈狀態。

        參數:
            dt: 幀間隔時間（秒）
        """
        # 移動
        self.pos += self.vel * dt

        # 累計存活時間
        self.age += dt

        # 同步碰撞箱位置
        self.rect.center = (int(self.pos.x), int(self.pos.y))

        # 檢查是否應銷毀
        if self._should_kill():
            self._on_death()
            self.kill()

    def _should_kill(self) -> bool:
        """
        判斷子彈是否應被銷毀。

        回傳:
            True 表示應銷毀
        """
        # 超過存活時間
        if self.age >= self.lifetime:
            return True
        return False

    def _on_death(self) -> None:
        """
        子彈銷毀時的回呼（子類別可覆寫）。
        若設定了爆炸半徑，會產生爆炸效果。
        """
        if self.explosion_radius > 0:
            explosion = Explosion(
                pos=Vector2(self.pos),
                radius=self.explosion_radius,
                damage=self.damage,
                color=self.color,
                owner=self.owner,
            )
            if hasattr(self, 'explosion_group') and self.explosion_group is not None:
                self.explosion_group.add(explosion)
            else:
                # 備用方案：加入子彈所在群組
                for group in self.groups():
                    group.add(explosion)
                    break  # 只加入一個群組

    def on_hit(self) -> None:
        """
        命中敵人時呼叫。遞減穿透計數，若耗盡則銷毀。
        """
        if self.piercing > 0:
            # 仍可穿透，遞減計數
            self.piercing -= 1
        else:
            # 穿透耗盡，銷毀子彈
            self._on_death()
            self.kill()

    # ------------------------------------------------------------------
    # 繪製
    # ------------------------------------------------------------------

    def draw(self, surface: pygame.Surface, camera: Optional[object] = None) -> None:
        """
        繪製子彈，帶有發光效果。

        參數:
            surface: 目標繪製表面
            camera:  攝影機物件（可選，用於座標偏移）
        """
        # 計算繪製位置
        draw_x: int = int(self.pos.x)
        draw_y: int = int(self.pos.y)

        if camera is not None:
            # 預留攝影機偏移介面（假設 camera 有 apply 方法）
            try:
                offset = camera.apply(self.rect)  # type: ignore[attr-defined]
                draw_x = offset.centerx
                draw_y = offset.centery
            except AttributeError:
                pass

        # 繪製發光層（半透明擴大圈）
        glow_radius: int = max(self.rect.width, self.rect.height) + 4
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        glow_col = glow_color(self.color, 0.4)
        pygame.draw.circle(glow_surf, glow_col, (glow_radius, glow_radius), glow_radius)
        surface.blit(
            glow_surf,
            (draw_x - glow_radius, draw_y - glow_radius),
            special_flags=pygame.BLEND_RGBA_ADD,
        )

        # 繪製子彈本體
        surface.blit(self.image, (draw_x - self.rect.width // 2, draw_y - self.rect.height // 2))


class HomingProjectile(Projectile):
    """
    追蹤型投射物（飛彈）。

    會逐漸轉向最近的目標，追蹤強度由 homing_strength 控制。
    """

    def __init__(
        self,
        pos: Vector2,
        vel: Vector2,
        damage: int,
        lifetime: float,
        size: tuple[int, int],
        color: tuple[int, int, int],
        homing_strength: float = 3.0,
        target: Optional[pygame.sprite.Sprite] = None,
        piercing: int = 0,
        owner: str = "player",
        sprite_factory: Optional[SpriteFactory] = None,
        sprite_name: Optional[str] = None,
        explosion_radius: int = 0,
    ) -> None:
        """
        初始化追蹤投射物。

        參數:
            homing_strength: 追蹤轉向強度（越大轉彎越快）
            target:          追蹤目標精靈（可為 None）
            其餘參數同 Projectile
        """
        super().__init__(
            pos=pos, vel=vel, damage=damage, lifetime=lifetime,
            size=size, color=color, piercing=piercing, owner=owner,
            sprite_factory=sprite_factory, sprite_name=sprite_name,
            explosion_radius=explosion_radius,
        )
        self.homing_strength: float = homing_strength  # 追蹤轉向強度
        self.target: Optional[pygame.sprite.Sprite] = target  # 目標參考

    def update(self, dt: float) -> None:
        """
        每幀更新：先調整速度方向朝向目標，再執行基礎移動。

        參數:
            dt: 幀間隔時間（秒）
        """
        # 追蹤邏輯：若目標存在且仍存活
        if self.target is not None and self.target.alive():
            # 計算朝向目標的方向向量
            target_pos = Vector2(self.target.rect.centerx, self.target.rect.centery)
            to_target: Vector2 = target_pos - self.pos

            if to_target.length_squared() > 0:
                # 計算期望方向
                desired: Vector2 = to_target.normalize() * self.vel.length()
                # 平滑轉向：當前速度漸進趨近期望方向
                steering: Vector2 = (desired - self.vel) * self.homing_strength * dt
                self.vel += steering

                # 保持原始速度大小（不加速也不減速）
                speed = self.vel.length()
                if speed > 0:
                    original_speed = Vector2(self.config_speed, 0).length() if hasattr(self, "config_speed") else speed
                    self.vel = self.vel.normalize() * min(speed, original_speed + 50)

        # 呼叫基底更新（移動、邊界檢查）
        super().update(dt)


class Explosion(pygame.sprite.Sprite):
    """
    爆炸效果。

    從半徑 0 擴張至最大半徑，對範圍內敵人造成一次傷害。
    帶有霓虹發光視覺效果。
    """

    def __init__(
        self,
        pos: Vector2,
        radius: int,
        damage: int,
        color: tuple[int, int, int],
        owner: str = "player",
        duration: float = 0.3,
    ) -> None:
        """
        初始化爆炸。

        參數:
            pos:      爆炸中心位置
            radius:   最大爆炸半徑
            damage:   爆炸傷害
            color:    爆炸顏色
            owner:    擁有者標籤
            duration: 爆炸持續時間（秒）
        """
        super().__init__()

        self.pos: Vector2 = Vector2(pos)           # 爆炸中心
        self.max_radius: int = radius              # 最大半徑
        self.damage: int = damage                  # 傷害值
        self.color: tuple[int, int, int] = color   # 顏色
        self.owner: str = owner                    # 擁有者
        self.duration: float = duration            # 持續時間
        self.age: float = 0.0                      # 已存在時間
        self.current_radius: float = 0.0           # 當前半徑
        self.has_damaged: bool = False              # 是否已造成傷害（僅一次）

        # 建立初始圖像（會在每幀重繪）
        diameter: int = radius * 2 + 4
        self.image: pygame.Surface = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        self.rect: pygame.Rect = self.image.get_rect(center=(int(pos.x), int(pos.y)))

    def update(self, dt: float) -> None:
        """
        每幀更新爆炸效果。

        參數:
            dt: 幀間隔時間（秒）
        """
        self.age += dt

        # 計算當前半徑（線性擴張）
        progress: float = min(self.age / self.duration, 1.0)
        self.current_radius = self.max_radius * progress

        # 超過持續時間則銷毀
        if self.age >= self.duration:
            self.kill()
            return

        # 重繪爆炸圖像
        self._redraw(progress)

    def _redraw(self, progress: float) -> None:
        """
        重新繪製爆炸圖像。

        參數:
            progress: 動畫進度（0.0~1.0）
        """
        self.image.fill((0, 0, 0, 0))  # 清空
        center: tuple[int, int] = (self.image.get_width() // 2, self.image.get_height() // 2)
        radius_int: int = max(1, int(self.current_radius))

        # 外層發光（較大、半透明）
        alpha_outer: int = int(120 * (1.0 - progress))
        glow_col = (*self.color[:3], alpha_outer)
        pygame.draw.circle(self.image, glow_col, center, radius_int + 2)

        # 內層核心（較亮）
        alpha_inner: int = int(200 * (1.0 - progress))
        bright = glow_color(self.color, 0.8)
        core_col = (bright[0], bright[1], bright[2], alpha_inner)
        core_radius: int = max(1, int(radius_int * 0.6))
        pygame.draw.circle(self.image, core_col, center, core_radius)

    def draw(self, surface: pygame.Surface, camera: Optional[object] = None) -> None:
        """
        繪製爆炸效果到目標表面。

        參數:
            surface: 目標繪製表面
            camera:  攝影機物件（可選）
        """
        draw_x: int = int(self.pos.x) - self.image.get_width() // 2
        draw_y: int = int(self.pos.y) - self.image.get_height() // 2

        if camera is not None:
            try:
                offset = camera.apply(self.rect)  # type: ignore[attr-defined]
                draw_x = offset.x
                draw_y = offset.y
            except AttributeError:
                pass

        surface.blit(self.image, (draw_x, draw_y), special_flags=pygame.BLEND_RGBA_ADD)

    def get_hit_rect(self) -> pygame.Rect:
        """
        取得爆炸的傷害判定範圍矩形。

        回傳:
            以爆炸中心為中心、當前半徑為半寬的矩形
        """
        r: int = int(self.current_radius)
        return pygame.Rect(int(self.pos.x) - r, int(self.pos.y) - r, r * 2, r * 2)
