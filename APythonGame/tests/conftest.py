import os
import pygame
import pytest

@pytest.fixture(scope="session", autouse=True)
def setup_pygame():
    """
    設定 Pygame 測試環境：
    1. 隱藏視窗 (SDL_VIDEODRIVER="dummy")
    2. 初始化 pygame 與 mixer
    3. 設定一個虛擬的顯示表面
    """
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    
    pygame.init()
    pygame.mixer.init()
    
    # 建立一個隱藏的 surface 用於測試
    pygame.display.set_mode((1, 1), pygame.HIDDEN)
    
    yield
    
    pygame.quit()

@pytest.fixture
def mock_sprite_factory():
    """
    提供一個 mock 掉的 SpriteFactory，避免在測試中載入真實圖片。
    需要安裝 pytest-mock (如果沒有，可用簡單的 mock 物件取代)。
    為了避免依賴外部套件，這裡實作一個簡單的 Mock Factory。
    """
    class MockSpriteFactory:
        def get(self, name, frame=0):
            return pygame.Surface((10, 10))
            
        def get_frames(self, name):
            return [pygame.Surface((10, 10))]
            
        def create_all(self):
            pass
            
    return MockSpriteFactory()
