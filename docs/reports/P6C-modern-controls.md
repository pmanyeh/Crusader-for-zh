# Phase 6C Report — Crusader 現代操控模式（Checkpoint v1）

**階段狀態：** Checkpoint v1 已提交（功能已可遊玩，後續依使用者實玩回饋持續微調）  
**日期：** 2026-12-03  
**引擎分支與提交：** `scummvm-src` (`crusader-zh-tw-dev`) @ `c615b0e586`（17 檔、+729 / -87 行）  
**測試目標：** *Crusader: No Remorse* (GOG V1.21) & *Crusader: No Regret* (GOG V1.06)（*Ultima VIII* 零回歸）

---

## 1. 實作項目總覽

### 1.1 獨立遊戲選項與雙按鍵表（零影響原版與 Ultima VIII）
- 新增 `GAMEOPTION_MODERN_CONTROLS`（`GUIO_GAMEOPTIONS18` / `gameOptionI`，設定鍵 `modern_controls`，預設 `true`），僅掛載於 `GUI_OPTIONS_REMORSE` 與 `GUI_OPTIONS_REGRET`，不影響 `GUI_OPTIONS_ULTIMA8`。
- `engines/ultima/ultima8/metaengine.{h,cpp}` 新增 `ACTION_SMART_USE`、`ACTION_USE_DATALINK`、`ACTION_MODERN_DODGE` 與獨立按鍵表 `crusader_modern`（不與 Debug 鍵 `f` 衝突）。
- `Ultima8Engine::applyGameSettings()` 依 `modern_controls` 即時切換 `remorse`/`regret` 經典按鍵表與 `crusader_modern` 現代按鍵表，在選項介面關閉即立即無損恢復 1995 原版操控。

### 1.2 滑鼠 16 向精準瞄準、準星游標與雙搖桿射擊邏輯
- **內建準星游標**（`kernel/mouse.cpp`）：現代模式下 `MOUSE_NORMAL` 顯示 `MOUSE.SHP` frame 34（`19×21` 置中準星），彈出選單仍維持 frame 36 紅色箭頭；HD 文字層縮放沿用既有邏輯。
- **純唯讀等角投影反推瞄準**（`world/actors/cru_avatar_mover_process.cpp`）：
  - 直接讀取 `avatar->getLocation()` 與 `CameraProcess::GetCameraLocation()`，反推世界座標 `(dwx, dwy)` 與精確 `centidegrees`，同步 `CrosshairProcess` 雷射準星與角色 16 方向朝向，不呼叫 `GetLocationOfItem()`（避免污染 `setupLerp()`）。
- **左鍵射擊 / 右鍵舉槍橫移 / 空白鍵翻滾短跳 / 滾輪換槍 / 快捷鍵**：
  - 左鍵：即時中斷可中斷走路動畫並朝滑鼠方向開火，附 `_pendingFire` 300ms 點擊緩衝防吃鍵。
  - 右鍵按住：舉槍鎖定瞄準方向，`WASD` 依準星相對角度執行前進／後退／左右側步（自動保護無側步動畫之遙控機甲）。
  - 空白鍵：戰鬥中依移動相對於準星左右方向執行左右戰鬥翻滾（含蹲姿版本）；非戰鬥或正前／正後執行短跳。
  - `E`（`ACTION_SMART_USE`）一鍵選取並互動／拾取、`G` 掃地撿物、`R` 切換附近目標、`C`/`Ctrl` 蹲下、`Tab`（`ACTION_USE_DATALINK`）直接呼叫 DataLink（`0x4d4`）、滾輪／`Q` 切換武器、`1`/`2`/`3`/`4`/`B` 常用道具。
  - 存檔格式完全未改動（所有現代操控緩衝狀態皆為執行期暫態欄位，不寫入存檔）。

### 1.3 SDL2 Windows/macOS 中文輸入法（IME）防攔截保護
- `backends/events/sdl/sdl-events.h` & `backends/platform/sdl/sdl.cpp`：
  - 進入遊戲引擎（`OSystem_SDL::engineInit()`）時呼叫 `SDL_StopTextInput()`，防止 Windows 注音／倉頡等 IME 攔截 `WASD` / `Space` / `Enter` 等遊戲按鍵。
  - 回到 Launcher（`engineDone()`）或 ScummVM GUI 文字輸入框取得焦點（`kFeatureVirtualKeyboard = true`，包含 `EditTextWidget` / `ListWidget` / `Debugger`）時自動恢復 `SDL_StartTextInput()`；關閉對話框或遊戲解除暫停（`pauseEngineIntern(false)`）時再次停用。

### 1.4 實機錄影除錯與上游鏡頭 Bug 修正（4 輪實測迭代）
1. **第一槍停頓修復**：移除現代模式下 `readyWeapon` / `combatStand` / `stopRunningAndDrawSmallWeapon` 的 `waitFor()` 掛起鎖死，改以 `Actor::setToStartOfAnim()` 即時切換姿勢，並允許開火／翻滾／換向／急停即時打斷可中斷移動動畫，略過現代模式 `checkTurn()` 轉身延遲。
2. **畫面閃動／補間不同步修復**：將 `computeMouseAim()` 由 `GameMapGump::GetLocationOfItem()`（會在 `ActorAnimProcess` 執行前提前鎖死 `Item::setupLerp()`）改為純唯讀世界座標投影。
3. **上游 ScummVM 鏡頭追蹤雙 Bug 修復**：
   - `world/snap_process.cpp`：修正 `camera_on_player` 誤用定點建構子 `new CameraProcess(pt)` 導致每秒摧毀重建 30 次鏡頭的問題，改為鎖定角色物件 `new CameraProcess(controlled->getObjId())`。
   - `world/camera_process.cpp`：修正 `CameraProcess::itemMoved()` 中 `abs(_e.x - pt.z)` 座標筆誤為 `abs(_e.x - pt.x)`。
4. **撞牆側向瞬移與拖曳暫停修復**：
   - `CruAvatarMoverProcess::step()`：現代模式下停用 1995 原版最高 `0xA0`（160 世界單位）側向瞬移微調，改為單側暢通時平滑沿牆 45° 行走，正面阻擋則平順停止；搭配 `_lastDesiredMoveDir` 避免沿牆滑走被誤判為玩家換向而重複打斷。
   - `kernel/mouse.cpp`：現代模式下停用 `Mouse::setMouseCoords()` 超過 2 像素即觸發 `startDragging()` 並呼叫 `Kernel::pause()` 的《創世紀 VIII》物品拖曳機制，解決按住左鍵掃射時游標變紅叉並暫停遊戲的問題。

---

## 2. 驗證結果
- `tools/build/build_dev.bat`（Debug x64）：編譯連結 PASS（0 錯誤、0 警告）。
- `tools/automation/startup_check.ps1 -Config private_test\scummvm-dev.ini -Target remorse`：PASS（`remorse_zh_TW.mo: 1288 entries loaded, 0 skipped`）。
- 實機錄影驗證（*No Remorse* 3 段實測影片）：
  - 走路／貼牆／繞障鏡頭平滑無跳動。
  - 按住左鍵移動滑鼠掃射不再被紅叉拖曳暫停中斷。
  - 中文終端機、密碼鎖、門禁卡拾取提示、主選單、存檔命名輸入框與離開確認對話框皆運作正常。

---

## 3. 後續待持續調校方向（交接至下一輪）
使用者回饋目前版本為良好階段點，但「還有很多東西要改」，後續可針對以下面向逐項收集清單與調校：
- **操控手感細調**：例如邊走邊射節奏、右鍵舉槍鬆開後收槍時機、翻滾方向與冷卻感、蹲姿移動、武器切換／換彈回饋、門框微調輔助（若極窄門框需要無感微幅引導）。
- **滑鼠與介面互動**：CRT 電腦終端機／密碼鎖／選單開啟時的游標形狀切換、點擊遠處物件互動或開門體驗。
- **《絕不後悔》（No Regret）實戰深測**：高解析度（1024×768）與標準解析度下完整實戰檢驗、特殊武器與機甲操控測試。
- **翻譯潤飾與排版細節**：實玩過程中若發現任何斷行、術語微調或對話語氣可再優化處。
