# Neon Breaker - 實作細節日誌（Design Log）

> 記錄所有技術決策、實作細節、已知問題與開發進度。

---

## 開發環境

| 項目 | 規格 |
|------|------|
| Python | 3.12+ |
| Pygame | pygame-ce >= 2.4.0 |
| OS | Windows |
| IDE | VS Code |

---

## 2025-05-25 — 專案啟動

### 技術決策

#### 1. Pygame-CE vs 原版 Pygame
**決定：使用 pygame-ce**
- 社群積極維護，原版近乎停滯
- 支援 Python 3.12+
- 新功能：FRect（浮點矩形）、效能優化
- 100% 向下相容，import 名稱仍為 `pygame`

#### 2. 解析度策略
**決定：邏輯 320×180 → 顯示 1280×720（4x 縮放）**
- 所有遊戲邏輯在 320×180 座標系運算
- 使用 `pygame.transform.scale()` 放大到 1280×720
- 像素藝術風格天然適合低解析度 + 縮放
- 使用最近鄰插值（nearest neighbor）保持像素銳利

#### 3. 座標系統
**決定：使用浮點數座標**
- Pygame 的 `Rect` 只儲存整數，會導致移動抖動
- 所有實體使用 `self.x`, `self.y` 浮點數追蹤位置
- 僅在繪製時將 `rect.center` 設為整數座標
- 使用 `pygame.math.Vector2` 進行向量運算

#### 4. 遊戲架構
**決定：State Machine + Sprite Group + OOP**
- 狀態機管理遊戲狀態（選單、遊戲、暫停、升級、結束）
- `pygame.sprite.Group` 管理所有遊戲實體
- 敵人 AI 使用 FSM（有限狀態機）
- Boss 使用策略模式（Strategy Pattern）切換攻擊模式

#### 5. 圖形生成
**決定：100% 程式化生成（Procedural Art）**
- 無需外部圖片檔案
- 使用 `pygame.Surface` + `pygame.draw` 繪製
- 霓虹發光效果：多層繪製 + Alpha 混合
- 所有 Sprite 在初始化時預先生成並快取

#### 6. 操控方式
**決定：純鍵盤**
- 方向鍵移動、Z 射擊、X 閃避、C 切換武器
- 不支援手把（Gamepad）
- 使用 `pygame.key.get_pressed()` 取得按鍵狀態

#### 7. Roguelite 系統
**決定：輕量版**
- 每次死亡保留金幣
- 基地永久升級（HP、攻擊力、移速等基礎屬性）
- 不包含隨機地圖生成或多角色解鎖
- 波次間提供 3 選 1 隨機升級

---

## 架構概覽

### 模組依賴圖
```
main.py
 └── src/game.py (Game 主類別)
      ├── src/settings.py (全域常數)
      ├── src/camera.py (攝影機)
      ├── src/graphics/colors.py (調色盤)
      ├── src/graphics/sprite_factory.py (圖形工廠)
      ├── src/graphics/effects.py (視覺特效)
      ├── src/graphics/background.py (視差背景)
      │
      ├── src/states/ (狀態機)
      │    ├── base_state.py
      │    ├── menu_state.py
      │    ├── gameplay_state.py
      │    ├── pause_state.py
      │    ├── upgrade_state.py
      │    ├── boss_intro_state.py
      │    └── gameover_state.py
      │
      ├── src/entities/ (遊戲實體)
      │    ├── player.py
      │    ├── enemy.py → enemies/*.py
      │    └── boss.py → bosses/*.py
      │
      ├── src/weapons/ (武器系統)
      │    ├── weapon_base.py
      │    ├── assault_rifle.py / plasma_cannon.py / beam_rifle.py / missile_launcher.py
      │    └── projectile.py
      │
      ├── src/systems/ (遊戲系統)
      │    ├── particle_system.py
      │    ├── wave_manager.py
      │    ├── upgrade_system.py
      │    ├── collision.py
      │    └── spawner.py
      │
      └── src/ui/ (使用者介面)
           ├── hud.py
           ├── menu_ui.py
           ├── upgrade_ui.py
           └── dialogue.py
```

### 主要設計模式
| 模式 | 用途 |
|------|------|
| State Machine | 遊戲狀態管理 |
| Strategy Pattern | Boss 攻擊模式切換 |
| Factory Pattern | Sprite 生成 |
| Observer Pattern | 事件驅動升級效果 |
| Object Pool | 粒子系統效能優化 |
| FSM | 敵人 AI 行為管理 |

---

## 效能考量

### 目標
- 穩定 60 FPS
- 同時 50+ 子彈 + 20+ 敵人不掉幀

### 優化策略
1. **圖形預處理**：所有 `Surface` 在初始化時 `.convert_alpha()`
2. **粒子上限**：硬上限 200 個粒子，超過時不再生成
3. **離屏清除**：子彈/粒子離開畫面立即 `kill()`
4. **矩形碰撞優先**：先用 `Rect` 碰撞篩選，必要時再用 `Mask`
5. **Sprite Group**：使用 `Group.draw()` 批次繪製
6. **Delta Time**：所有移動/計時器使用 `dt`，不綁定 FPS

---

## 已知問題 / TODO

- [ ] 音效系統框架已預留，需加入 .wav/.ogg 檔案
- [ ] 音樂系統框架已預留，需加入 Synthwave .ogg 檔案
- [ ] 存檔系統尚未實作（可用 JSON 序列化）
- [ ] 全螢幕模式尚未實作
- [ ] 第三關、第四關尚未設計

---

## 檔案變更紀錄

| 日期 | 檔案 | 變更說明 |
|------|------|----------|
| 2025-05-25 | design.md | 建立遊戲設計文件 |
| 2025-05-25 | designlog.md | 建立實作細節日誌 |
| 2025-05-25 | 全部原始碼 | Phase 1-4 初始實作 |
