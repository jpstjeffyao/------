# -*- coding: utf-8 -*-
"""
Neon Breaker — 敵人基礎類別
所有一般敵人（非 Boss）都繼承自此類別。
實作基於有限狀態機 (FSM) 的 AI 邏輯。
"""

import pygame
from enum import Enum, auto
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT, GRAVITY, GROUND_Y
from src.weapons.projectile import Projectile

class EnemyState(Enum):
    PATROL = auto()
    CHASE = auto()
    ATTACK = auto()
    RETREAT = auto()

class Enemy(pygame.sprite.Sprite):
    """敵人基礎類別"""
    def __init__(self, x: float, y: float, config: dict, sprite_factory, sprite_name: str, bullet_group, pickup_group):
        super().__init__()
        self.sprite_factory = sprite_factory
        self.sprite_name = sprite_name
        self.bullet_group = bullet_group
        self.pickup_group = pickup_group

        # 屬性設定
        self.hp = config.get("hp", 10)
        self.max_hp = self.hp
        self.speed = config.get("speed", 50)
        self.damage = config.get("damage", 5)
        self.score = config.get("score", 100)
        self.fire_rate = config.get("fire_rate", 1.0)
        self.vision_range = config.get("vision_range", 150)
        self.shoot_range = config.get("shoot_range", 100)
        self.size = config.get("size", (10, 10))

        # 物理狀態
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        self.facing_right = False
        
        # 動畫狀態
        self.frames = self.sprite_factory.get_frames(self.sprite_name)
        if not self.frames:
            # 防呆預設方塊
            surf = pygame.Surface(self.size)
            surf.fill((255, 0, 0))
            self.frames = [surf]
        self.frame_index = 0
        self.frame_timer = 0.0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=self.pos)

        # AI 狀態機
        self.state = EnemyState.PATROL
        self.patrol_direction = -1 if x > LOGICAL_WIDTH / 2 else 1
        self.patrol_range = 100.0
        self.patrol_start_x = x
        self.shoot_timer = 0.0

        # 受擊閃爍
        self.hit_flash_timer = 0.0
        
    def update(self, dt: float, player: pygame.sprite.Sprite):
        """更新 AI 邏輯與物理"""
        self.shoot_timer -= dt
        self.hit_flash_timer -= dt

        # 動畫更新
        self.frame_timer += dt
        if self.frame_timer > 0.2:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self._update_image()

        if not player.is_alive():
            self.state = EnemyState.PATROL
        else:
            # 狀態轉換邏輯
            dist_to_player = self.pos.distance_to(player.pos)
            
            if self.state == EnemyState.PATROL:
                if dist_to_player < self.vision_range:
                    self.state = EnemyState.CHASE
            
            elif self.state == EnemyState.CHASE:
                if dist_to_player < self.shoot_range:
                    self.state = EnemyState.ATTACK
                # 遲滯效應 (Hysteresis): 脫離距離大於視野距離
                elif dist_to_player > self.vision_range * 1.3:
                    self.state = EnemyState.PATROL
                    self.patrol_start_x = self.pos.x
            
            elif self.state == EnemyState.ATTACK:
                if dist_to_player > self.shoot_range * 1.2:
                    self.state = EnemyState.CHASE

        # 執行狀態行為
        if self.state == EnemyState.PATROL:
            self._patrol(dt)
        elif self.state == EnemyState.CHASE:
            self._chase(dt, player)
        elif self.state == EnemyState.ATTACK:
            self._attack(dt, player)

        # 邊界與落地 (由子類別決定是否套用重力)
        self._apply_physics(dt)

        self.rect.center = self.pos
        
    def _apply_physics(self, dt: float):
        """基礎物理，子類可覆寫 (例如飛行單位不需重力)"""
        self.vel.y += GRAVITY * dt
        self.pos += self.vel * dt
        
        # 簡單的地面碰撞
        if self.pos.y + self.size[1]/2 > GROUND_Y:
            self.pos.y = GROUND_Y - self.size[1]/2
            self.vel.y = 0

    def _patrol(self, dt: float):
        """巡邏行為"""
        self.vel.x = self.speed * 0.5 * self.patrol_direction
        self.facing_right = self.vel.x > 0
        
        # 超出範圍折返
        if abs(self.pos.x - self.patrol_start_x) > self.patrol_range:
            self.patrol_direction *= -1

    def _chase(self, dt: float, player: pygame.sprite.Sprite):
        """追擊行為"""
        direction = 1 if player.pos.x > self.pos.x else -1
        self.vel.x = self.speed * direction
        self.facing_right = self.vel.x > 0

    def _attack(self, dt: float, player: pygame.sprite.Sprite):
        """攻擊行為 (預設停止移動並射擊)"""
        self.vel.x = 0
        self.facing_right = player.pos.x > self.pos.x
        
        if self.shoot_timer <= 0:
            self.shoot_timer = 1.0 / self.fire_rate
            self._fire_at(player)

    def _fire_at(self, player: pygame.sprite.Sprite):
        """朝目標射擊"""
        direction = (player.pos - self.pos)
        if direction.length() > 0:
            direction = direction.normalize()
            
        vel = direction * 250 # 敵人子彈速度 (提升至 250)
        bullet_image = self.sprite_factory.get("bullet_neon_pink")
        
        bullet = Projectile(self.pos, vel, self.damage, 3.0, 0, bullet_image, owner='enemy')
        self.bullet_group.add(bullet)

    def take_damage(self, amount: int):
        """受到傷害"""
        self.hp -= amount
        self.hit_flash_timer = 0.1
        if self.hp <= 0:
            self.drop_loot()
            self.kill()

    def drop_loot(self):
        """掉落物品"""
        import random
        # 10% 掉落血包, 20% 掉落能量/金幣
        roll = random.random()
        pickup_type = None
        if roll < 0.1:
            pickup_type = "hp"
        elif roll < 0.3:
            pickup_type = "energy"
            
        if pickup_type:
            # 延遲引入 Spawner 避免循環依賴
            from src.systems.spawner import Spawner
            Spawner.spawn_pickup(self.pos.x, self.pos.y, pickup_type, self.sprite_factory, self.pickup_group)

    def _update_image(self):
        img = self.frames[self.frame_index]
        if not self.facing_right:
            img = pygame.transform.flip(img, True, False)
        self.image = img

    def draw(self, surface: pygame.Surface, camera=None):
        """繪製敵人，處理受擊閃爍"""
        draw_pos = self.rect.topleft
        if camera:
            draw_pos = camera.apply_rect(self.rect).topleft

        if self.hit_flash_timer > 0:
            # 受擊閃白
            flash = self.image.copy()
            flash.fill((255, 255, 255, 255), special_flags=pygame.BLEND_RGBA_MAX)
            surface.blit(flash, draw_pos)
        else:
            surface.blit(self.image, draw_pos)
