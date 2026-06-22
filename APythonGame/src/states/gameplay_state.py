# -*- coding: utf-8 -*-
"""
Neon Breaker — 遊戲主狀態 (Gameplay State)
這是遊戲的核心迴圈，管理所有實體、碰撞、波次與渲染。
"""
import pygame
from src.states.base_state import BaseState
from src.settings import LOGICAL_WIDTH, LOGICAL_HEIGHT, GROUND_Y
from src.graphics.sprite_factory import SpriteFactory
from src.graphics.background import ParallaxBackground
from src.graphics.effects import draw_scanlines
from src.camera import Camera
from src.entities.player import Player
from src.systems.particle_system import ParticleEmitter
from src.systems.wave_manager import WaveManager
from src.systems.collision import CollisionManager
from src.systems.spawner import Spawner
from src.systems.upgrade_system import UpgradeSystem
from src.ui.hud import HUD
from src.entities.bosses.titan01 import Titan01

class GameplayState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        
    def enter(self):
        # 初始化圖形工廠
        self.sprite_factory = SpriteFactory()
        self.sprite_factory.create_all()
        
        # 建立群組
        self.all_sprites = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.boss_group = pygame.sprite.GroupSingle()
        self.particles = pygame.sprite.Group()
        self.effects = pygame.sprite.Group()
        self.pickups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        
        # 建立系統
        self.camera = Camera()
        self.bg = ParallaxBackground()
        self.particle_emitter = ParticleEmitter(self.particles)
        self.collision_mgr = CollisionManager(self.particle_emitter, self.camera)
        self.wave_mgr = WaveManager()
        self.upgrade_sys = UpgradeSystem()
        self.hud = HUD()
        
        # 建立玩家
        self.player = Player(40, GROUND_Y - 20, self.sprite_factory, self.player_bullets, self.effects)
        self.player.game_ref = self  # 讓玩家可以存取群組 (例如生成特效)
        self.all_sprites.add(self.player)
        
        # 共享資料設定
        self.game.shared_data['player'] = self.player
        self.game.shared_data['upgrade_system'] = self.upgrade_sys
        self.game.shared_data['boss_active'] = False
        
        self.boss_spawned = False
        self.combo_count = 0
        self.combo_timer = 0.0
        
        self.wave_transition_timer = 0.0
        self.boss_death_timer = 0.0
        self.is_wave_transitioning = False
        self.is_boss_dead = False
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # 載入 PauseState 以防還沒載入
                from src.states.pause_state import PauseState
                if 'pause' not in self.game._states:
                    self.game.register_state('pause', PauseState(self.game))
                self.game.push_state('pause')
                
    def update(self, dt):
        # 玩家輸入與更新
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        self.player.update(dt)
        
        # Combo 計時器
        if self.combo_count > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo_count = 0
        
        # 攝影機跟隨 (限定在一定範圍內)
        target_x = max(0, self.player.pos.x - LOGICAL_WIDTH / 3)
        self.camera.offset_x += (target_x - self.camera.offset_x) * 5 * dt
        self.camera.update(dt)
        
        # 背景捲動
        self.bg.update(dt, self.player.vel.x if self.player.vel.x > 0 else 0)
        
        # 更新群組
        self.player_bullets.update(dt)
        self.enemy_bullets.update(dt)
        for enemy in self.enemies:
            enemy.update(dt, self.player)
        for boss in self.boss_group:
            boss.update(dt, self.player)
        self.particles.update(dt)
        self.effects.update(dt)
        self.pickups.update(dt)
        self.explosions.update(dt)
        
        # 波次管理
        if not self.wave_mgr.is_boss_wave:
            self.wave_mgr.update(dt, self.enemies, self.player, self.sprite_factory, Spawner)
            
            # 檢查波次完成進入升級
            if self.wave_mgr.wave_complete:
                if not self.is_wave_transitioning:
                    self.is_wave_transitioning = True
                    self.wave_transition_timer = 1.5
                else:
                    self.wave_transition_timer -= dt
                    if self.wave_transition_timer <= 0:
                        self.wave_mgr.advance_wave()
                        self.is_wave_transitioning = False
                        from src.states.upgrade_state import UpgradeState
                        if 'upgrade' not in self.game._states:
                            self.game.register_state('upgrade', UpgradeState(self.game))
                        self.game.push_state('upgrade')
        else:
            # 觸發 Boss
            if not self.boss_spawned:
                self.boss_spawned = True
                boss_config = {"name": "Titan-01", "hp": 300, "size": (40, 36), "phases": [
                    {"name": "Phase 2", "threshold": 0.6},
                    {"name": "Phase 3", "threshold": 0.3}
                ]}
                spawn_x = self.player.pos.x + LOGICAL_WIDTH / 2 + 100
                self.boss = Titan01(spawn_x, 50, boss_config, self.sprite_factory, self.enemy_bullets, self.effects)
                self.boss_group.add(self.boss)
                self.game.shared_data['boss_name'] = self.boss.name
                
                from src.states.upgrade_state import BossIntroState
                if 'boss_intro' not in self.game._states:
                    self.game.register_state('boss_intro', BossIntroState(self.game))
                self.game.push_state('boss_intro')
                
        # 碰撞偵測
        events = self.collision_mgr.check_all(
            self.player, self.player_bullets, self.enemy_bullets,
            self.enemies, self.boss_group, self.pickups, self.explosions
        )
        
        # 處理碰撞事件
        if events['enemy_killed']:
            self.combo_count += len(events['enemy_killed'])
            self.combo_timer = 2.0
            
        self.player.score += events['score_gained']
        self.game.shared_data['score'] = self.player.score
        
        # 檢查玩家死亡
        if not self.player.is_alive():
            self.game.shared_data['victory'] = False
            # 延遲一點點再切換
            from src.states.pause_state import GameOverState
            if 'gameover' not in self.game._states:
                self.game.register_state('gameover', GameOverState(self.game))
            self.game.switch_state('gameover')
            
        # 檢查 Boss 死亡 (勝利)
        elif self.boss_spawned and len(self.boss_group) == 0:
            if not self.is_boss_dead:
                self.is_boss_dead = True
                self.boss_death_timer = 2.5
            else:
                self.boss_death_timer -= dt
                if self.boss_death_timer <= 0:
                    self.game.shared_data['victory'] = True
                    from src.states.pause_state import GameOverState
                    if 'gameover' not in self.game._states:
                        self.game.register_state('gameover', GameOverState(self.game))
                    self.game.switch_state('gameover')

    def draw(self, surface):
        self.bg.draw(surface)
        
        # 繪製實體
        for entity in self.pickups.sprites() + self.enemies.sprites() + self.boss_group.sprites() + [self.player]:
            if hasattr(entity, 'draw'):
                entity.draw(surface, self.camera)
            else:
                surface.blit(entity.image, self.camera.apply_rect(entity.rect).topleft)
                
        for bullet in self.player_bullets.sprites() + self.enemy_bullets.sprites():
            surface.blit(bullet.image, self.camera.apply_rect(bullet.rect).topleft)
            
        for effect in self.effects.sprites() + self.explosions.sprites():
            surface.blit(effect.image, self.camera.apply_rect(effect.rect).topleft)
            
        for p in self.particles:
            surface.blit(p.image, self.camera.apply_rect(p.rect).topleft)
            
        # 繪製 UI
        boss = self.boss if self.game.shared_data.get('boss_active') else None
        self.hud.draw(surface, self.player, self.wave_mgr, boss, self.combo_count)
        
        # 掃描線
        draw_scanlines(surface, 20)
        
        # 繪製魔王死亡漸黑遮罩
        if getattr(self, 'is_boss_dead', False):
            # 前 0.5 秒不變暗，後 2 秒逐漸變黑
            fade_progress = max(0.0, 2.5 - self.boss_death_timer - 0.5) / 2.0
            if fade_progress > 0:
                fade_progress = min(1.0, fade_progress)
                fade_surf = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT))
                fade_surf.fill((0, 0, 0))
                fade_surf.set_alpha(int(255 * fade_progress))
                surface.blit(fade_surf, (0, 0))
