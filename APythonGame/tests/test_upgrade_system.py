import pytest
import pygame
from src.systems.upgrade_system import UpgradeSystem
from src.entities.player import Player

def test_upgrade_system_init():
    """測試升級系統初始化"""
    sys = UpgradeSystem()
    assert len(sys.pool) > 0

def test_apply_max_jumps(mock_sprite_factory):
    """測試重力靴升級（增加跳躍次數）"""
    sys = UpgradeSystem()
    player = Player(0, 0, mock_sprite_factory, pygame.sprite.Group(), pygame.sprite.Group())
    
    initial_jumps = player.max_jumps
    # apply 重力靴 ('extra_jump')
    sys.apply_upgrade('extra_jump', player)
    
    assert player.max_jumps == initial_jumps + 1

def test_apply_dash_cd(mock_sprite_factory):
    """測試衝刺冷卻升級"""
    sys = UpgradeSystem()
    player = Player(0, 0, mock_sprite_factory, pygame.sprite.Group(), pygame.sprite.Group())
    
    initial_cd = player.dash_cooldown
    # apply 推進器 ('dash_cd')
    sys.apply_upgrade('dash_cd', player)
    
    assert player.dash_cooldown < initial_cd

def test_apply_fire_rate(mock_sprite_factory):
    """測試射速升級"""
    sys = UpgradeSystem()
    player = Player(0, 0, mock_sprite_factory, pygame.sprite.Group(), pygame.sprite.Group())
    
    rifle = player.weapons[0]
    initial_rate = rifle.fire_rate
    initial_cooldown = rifle.cooldown
    
    # apply 連發組件 ('fire_rate')
    sys.apply_upgrade('fire_rate', player)
    
    assert rifle.fire_rate > initial_rate
    assert rifle.cooldown < initial_cooldown
