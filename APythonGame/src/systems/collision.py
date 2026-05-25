# -*- coding: utf-8 -*-
"""
Neon Breaker — 碰撞管理系統
集中處理所有實體之間的碰撞偵測。
"""
import pygame
from src.graphics.colors import WARNING_ORANGE, NEON_PINK, NEON_BLUE

class CollisionManager:
    def __init__(self, particle_emitter, camera=None):
        self.emitter = particle_emitter
        self.camera = camera

    def check_all(self, player, player_bullets, enemy_bullets, enemies, boss_group, pickup_group, explosions):
        events = {
            'enemy_killed': [],
            'score_gained': 0,
            'boss_damaged': False,
            'player_hit': False
        }

        if not player.is_alive():
            return events

        # 玩家子彈 vs 敵人
        hits = pygame.sprite.groupcollide(player_bullets, enemies, False, False)
        for bullet, hit_enemies in hits.items():
            for enemy in hit_enemies:
                if enemy.hp > 0:
                    enemy.take_damage(bullet.damage)
                    self.emitter.hit_particles(bullet.pos, NEON_BLUE)
                    bullet.on_hit() # 扣減穿透次數
                    if enemy.hp <= 0:
                        events['enemy_killed'].append(enemy)
                        events['score_gained'] += enemy.score
                        self.emitter.enemy_death(enemy)
            if bullet.piercing < 0:
                bullet.kill()

        # 玩家子彈 vs Boss
        hits = pygame.sprite.groupcollide(player_bullets, boss_group, False, False)
        for bullet, bosses in hits.items():
            for boss in bosses:
                if not boss.is_invincible:
                    boss.take_damage(bullet.damage)
                    self.emitter.hit_particles(bullet.pos, WARNING_ORANGE)
                    events['boss_damaged'] = True
                    bullet.on_hit()
            if bullet.piercing < 0:
                bullet.kill()

        # 爆炸 vs 敵人/Boss
        for exp in explosions:
            if not exp.has_damaged:
                # vs enemies
                for enemy in enemies:
                    if exp.pos.distance_to(enemy.pos) <= exp.max_radius:
                        enemy.take_damage(exp.damage)
                        if enemy.hp <= 0:
                            events['enemy_killed'].append(enemy)
                            events['score_gained'] += enemy.score
                            self.emitter.enemy_death(enemy)
                # vs boss
                for boss in boss_group:
                    if not boss.is_invincible and exp.pos.distance_to(boss.pos) <= exp.max_radius:
                        boss.take_damage(exp.damage)
                        events['boss_damaged'] = True
                exp.has_damaged = True

        # 敵人子彈 vs 玩家
        if not player.is_invincible:
            hits = pygame.sprite.spritecollide(player, enemy_bullets, True)
            if hits:
                for hit in hits:
                    player.take_damage(hit.damage)
                    events['player_hit'] = True
                    self.emitter.hit_particles(hit.pos, NEON_PINK)
                    # 畫面震動
                    if self.camera:
                        self.camera.screen_shake(5, 0.2)
                        
            # 敵人本體 vs 玩家碰撞傷害
            hits = pygame.sprite.spritecollide(player, enemies, False)
            if hits:
                player.take_damage(10)
                events['player_hit'] = True
                if self.camera:
                    self.camera.screen_shake(8, 0.2)

        # 玩家 vs 掉落物
        hits = pygame.sprite.spritecollide(player, pickup_group, True)
        for pickup in hits:
            if pickup.pickup_type == 'hp':
                player.hp = min(player.max_hp, player.hp + pickup.value)
                self.emitter.hit_particles(pickup.pos, (57, 255, 20)) # 綠色
            elif pickup.pickup_type == 'energy':
                events['score_gained'] += pickup.value
                self.emitter.hit_particles(pickup.pos, NEON_BLUE)

        return events
