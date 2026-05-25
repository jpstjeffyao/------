import pytest
import pygame
from pygame.math import Vector2
from src.entities.player import Player
from src.settings import PLAYER_MAX_HP

def test_player_initialization(mock_sprite_factory):
    """測試玩家初始化設定"""
    bullets = pygame.sprite.Group()
    effects = pygame.sprite.Group()
    
    player = Player(100, 100, mock_sprite_factory, bullets, effects)
    
    assert player.hp == PLAYER_MAX_HP
    assert player.is_alive() is True
    assert player.is_dashing is False
    assert len(player.weapons) >= 2
    assert player.pos.x == 100

def test_player_take_damage(mock_sprite_factory):
    """測試玩家受傷與無敵時間"""
    player = Player(0, 0, mock_sprite_factory, pygame.sprite.Group(), pygame.sprite.Group())
    
    initial_hp = player.hp
    
    # 第一次受傷
    player.take_damage(10)
    assert player.hp == initial_hp - 10
    assert player.is_invincible is True
    
    # 無敵狀態下受傷應無效
    player.take_damage(10)
    assert player.hp == initial_hp - 10

def test_player_dash(mock_sprite_factory):
    """測試衝刺邏輯"""
    player = Player(0, 0, mock_sprite_factory, pygame.sprite.Group(), pygame.sprite.Group())
    
    # 觸發衝刺
    player.dash()
    assert player.is_dashing is True
    assert player.is_invincible is True
    
    # 更新一段時間，確保衝刺會結束
    player.update(2.0) # 經過足夠長的時間
    assert player.is_dashing is False
