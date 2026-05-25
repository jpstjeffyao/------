import pytest
import pygame
from pygame.math import Vector2
from src.weapons.assault_rifle import AssaultRifle
from src.weapons.plasma_cannon import PlasmaCannon
from src.weapons.projectile import Projectile, Explosion

def test_assault_rifle_fire():
    """測試步槍射擊邏輯"""
    rifle = AssaultRifle()
    bullet_group = pygame.sprite.Group()
    
    # 首次射擊應該成功
    assert rifle.can_fire() is True
    rifle.fire(Vector2(0, 0), 1.0, bullet_group, None)
    
    assert len(bullet_group) == 1
    bullet = bullet_group.sprites()[0]
    assert isinstance(bullet, Projectile)
    assert bullet.vel.x > 0
    
    # 冷卻中應該無法射擊
    assert rifle.can_fire() is False
    
    # 經過冷卻時間後應該可再次射擊
    rifle.update(rifle.cooldown + 0.1)
    assert rifle.can_fire() is True

def test_plasma_cannon_explosion():
    """測試電漿砲爆炸設定"""
    cannon = PlasmaCannon()
    bullet_group = pygame.sprite.Group()
    explosion_group = pygame.sprite.Group()
    
    cannon.fire(Vector2(0, 0), 1.0, bullet_group, None, explosion_group=explosion_group)
    bullet = bullet_group.sprites()[0]
    
    assert bullet.explosion_radius == cannon.explosion_radius
    assert bullet.explosion_group == explosion_group
    
    # 強制銷毀子彈，檢查是否有爆炸產生
    bullet._on_death()
    assert len(explosion_group) == 1
    explosion = explosion_group.sprites()[0]
    assert isinstance(explosion, Explosion)
    assert explosion.max_radius == cannon.explosion_radius
