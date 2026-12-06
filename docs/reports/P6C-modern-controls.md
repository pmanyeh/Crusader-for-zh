# Phase 6C Report — Crusader 現代操控、寬螢幕與戰術地圖（v1 ～ v4 完整總結）

**階段狀態：** **PASS（v4 Windows 桌機與掌機實測通過）**  
**日期：** 2026-12-03 ～ 2026-12-05  
**引擎分支與提交演進（`pmanyeh/scummvm` 分支 `crusader-zh-tw-dev`）：**
- Checkpoint v1：`c615b0e586`（17 檔）— 現代操控核心、滑鼠 16 向瞄準、IME 防攔截、鏡頭 Bug 修復
- Checkpoint v2：`be00ccf1ec`（27 檔）— 完整雙搖桿、30Hz 等角平滑鏡頭、介面方向鍵導航、HUD 名稱、四項密技開關
- Checkpoint v3：`9fa4be7d7d`（14 檔）— 45° 科幻戰術藍圖地圖、真視線迷霧與外部 sidecar、系統設定即時生效、Weasel 按鈕修復
- Checkpoint v4：`1737a40055`（33 檔）— Hor+ 16:9/16:10 寬螢幕、視窗縮放動態重建 HD 中文字、戰術地圖 360 射線 DDA 精準迷霧與崩潰修復、L3 跑步鎖定、搖桿自動隱藏游標、可跨過敵方屍體、影片字幕黑底對齊、按鍵對應繁體中文修復
- Checkpoint v4.1：`6602a59c85`（13 檔）— 抗漂移搖桿游標隱藏與 `VirtualMouse` 切換歸零、`smartUseItem()` 忽略隱形游標並優先拾取桌上門禁卡／道具、放置遙控炸彈／蜘蛛炸彈鏡頭穩定不跳 SnapEgg 且小地圖同步 `CruStatusGump` 不閃爍、修復原版 1995 *No Remorse* 反抗軍基地 `DATALINK` 銷毀底部 HUD Bug 並於讀檔自動復原
- Checkpoint v4.2：`c4f6609adb`（3 檔）— 密碼鎖介面（`KeypadGump`）原生搖桿導航（停用 `VirtualMouse` 攔截、防漂移左搖桿連發＋十字鍵 3×4 移動）與金黃色雙層高亮框／按壓亮綠回饋

**測試目標：** *Crusader: No Remorse*（GOG V1.21）＆ *Crusader: No Regret*（GOG V1.06），維持 **Ultima VIII: Pagan 100% 零回歸** 與 **0 存檔格式改動**。

---

## 1. 實作項目總覽

### 1.1 現代鍵鼠與雙搖桿操控（`modern_controls`，`GUIO_GAMEOPTIONS18`）
- **獨立按鍵表 `crusader_modern`**：僅掛載於 `remorse` 與 `regret`，支援遊戲中於 `Ctrl+F5 → 選項 → 引擎` 或 `Esc → 系統設定` 即時切換回 1995 原版操作。
- **滑鼠 16 向瞄準與準星游標**：以 `MOUSE.SHP` frame 34 作為準星游標，採用純唯讀等角反推座標（不呼叫 `GetLocationOfItem()` 以避免破壞 `setupLerp()`），修正槍口高度支點與雷射準星 `0x4CC` 視覺對齊；停用現代模式下左鍵拖曳觸發 `Kernel::pause()` 的 U8 殘留行為。
- **0ms 動畫打斷與沿牆滑走**：移除第一槍／連發 `waitFor()` 鎖死，改用 `Actor::setToStartOfAnim()` 與 300ms `_pendingFire` 點擊緩衝；以平滑 45° 沿牆滑走取代 1995 原版 160 單位側向瞬移。
- **游標優先智慧互動（`ACTION_SMART_USE`）**：修復上游 `Item::getCentre()`（`pt.y` → `pt.z` 筆誤）與 `ItemSelectionProcess::avatarMoved()` Z 軸／輪巡 Bug，支援反抗軍基地 NPC 一鍵互動對話。
- **雙搖桿與掌機 QoL**：
  - `EVENT_JOYAXIS_MOTION` + ≥25% 圓形防飄移死區，完整支援左搖桿移動、右搖桿 16 向瞄準、`RT` 開火、`LT` 舉槍橫移、`B`/`RB` 翻滾、十字鍵換槍／換物件、`Back` 短按戰術地圖／長按 DataLink。
  - **切換跑步鎖定（`ACTION_TOGGLE_RUN`，預設 `L3`）**：按一下鎖定跑步、再按解除（開啟地圖／終端機不重置），並於 HUD 底部能量條上方顯示精巧「跑步鎖定」徽章。
  - **搖桿自動隱藏滑鼠游標**：偵測到搖桿按鍵或軸位移超過死區即自動隱藏游標，移動／點擊滑鼠或進入非地圖選單立即恢復。
  - **可跨過敵方屍體（`passable_corpses`，預設 `true`）**：於 `CurrentMap` 碰撞查詢排除已倒地的 Crusader NPC 屍體，解決窄走廊與門口卡路／擋彈問題，同時保留搜屍撿物、《絕不後悔》冰凍雕像（`0x5d6`）擊碎與著火奔跑敵人（`0x576`）。
- **SDL2 中文輸入法（IME）防攔截**：進入引擎自動 `SDL_StopTextInput()`，回到 Launcher 或文字框取得焦點（`kFeatureVirtualKeyboard`）時自動恢復 `SDL_StartTextInput()`。

### 1.2 30Hz 等角平滑鏡頭（`smooth_camera`，`GUIO_GAMEOPTIONS19`）
- 修復 `SnapProcess` 誤用定點建構子每秒重建 30 次鏡頭與 `getItemNum()` 遮蔽 Bug，以及 `CameraProcess::itemMoved()` 上游 `abs(_e.x - pt.z)` 筆誤。
- 採用與遊戲 30Hz 邏輯幀同頻的等角 `(u = x - y, v = x + y, z)` 阻尼平滑與 4/8 像素對齊，消除水平移動上下抖動與 120Hz 掌機重影；絕不覆蓋主角位置補間，完整保留原版貼圖 `_xoff` 步距鎖定。

### 1.3 Hor+ 16:9 / 16:10 寬螢幕與動態 HD 中文字（`widescreen`，`GUIO_GAMEOPTIONS29`）
- 依螢幕長寬比自動向左右擴展真寬螢幕視野（1:1 正方形像素零變形；16:9 為 `854×480`／`1280×720`、16:10 為 `768×480`／`1152×720`），支援遊戲中即時切換，狀態列／過場影片／選單／製作人員名單皆自動置中並補黑邊。
- 監聽 `Common::EVENT_SCREEN_CHANGED` 並以 150ms 防抖追蹤 `_lastOverlayW/_lastOverlayH`，視窗縮放、最大化或全螢幕切換時動態重建 `_hdScreen` 與高解析中文字型，並通知各文字 Gump（含 `MovieGump`、`ComputerGump`、`CruStatusGump`、`CruTacticalMapGump`）重排。
- 修正 `MovieGump` 字幕黑底重複扣除 `textdims.top`（`-baseline`）導致的位置偏移。

### 1.4 45° 科幻戰術藍圖地圖與真視線迷霧（`tactical_map*`，`GUIO_GAMEOPTIONS26`～`28`）
- **右上角半透明雷達 HUD（`CruTacticalMapHudGump`）**：純執行期（`FLAG_DONT_SAVE`）、絕不攔截滑鼠點擊、選單／過場自動隱藏；隱藏狀態下仍背景記錄探索迷霧。
- **獨立完整戰術大地圖（`CruTacticalMapGump`）**：開啟時暫停遊戲與 `Keymapper`（避免 `GUI` keymap / `VirtualMouse` 攔截搖桿輸入），支援鍵鼠／搖桿平移縮放、置中主角、即時切換迷霧／全圖、開關雷達與小地圖。
- **360 射線 2D DDA 真視線迷霧＋外部 Sidecar**：
  - `1024×1024` 迷霧格搭配 32 單位牆壁／關門遮蔽格（修正 Crusader 牆壁 `-2` 世界座標偏移與四面牆壁對稱探針），開門後 0.25s 內即時揭露新房間。
  - `fillClippedRect()` 防護修正邊緣 `Rect32::isValidRect()` 崩潰；`isHostileCrusaderActor()` 取代 U8 專用 `Actor::_alignment`，正確區分活體敵人／砲塔（紅點）與友方人員（綠點）；方向箭頭改用 2:1 等角投影對齊。
  - 迷霧進度隨存讀檔同步寫入外部 `<target>_fow.<slot>.bin` sidecar，**完全不改動原版 8UMV 存檔格式**且具備 Fail-Open 容錯。

### 1.5 介面體驗改良與純執行期密技開關
- **介面導航（`ui_dpad_nav`，`GUIO_GAMEOPTIONS20`）**：密碼鎖與軍火商（Weasel）支援方向鍵／十字鍵焦點跳轉；同步修復 `CruWeaselLabelButton` 2D 連通亮面貼合與按下幀文字位移。
- **狀態列品名（`hud_item_name`，`GUIO_GAMEOPTIONS21`）**：於底部狀態列武器／道具上方顯示繁體中文名稱。
- **遊戲內設定即時生效**：`CruMenuGump`「系統設定」改呼叫 `Ultima8Engine::openConfigDialog()`，讓音訊與引擎選項按下確定立即生效。
- **ScummVM Keymapper 繁體中文**：將「十字軍（現代操控）」置頂、補齊所有動作繁體中文，並修正上游將 `KEYCODE_HOME` 誤譯為「老闆鍵」的問題。
- **四項純執行期密技開關（`GUIO_GAMEOPTIONS22`～`25`，預設全關閉）**：`cheat_invincible`、`cheat_infinite_ammo`、`cheat_free_shop`（僅 Remorse）、`cheat_infinite_items`。

---

## 2. 驗證結果（v1 ～ v4）
- **Windows Debug / Release x64 編譯**：0 錯誤。
- **Windows 桌機與 Windows 11 掌機實機 Beta 驗收**：*No Remorse* 實戰推進 46 個存檔槽（`remorse.000`～`remorse.045`），雙搖桿、L3 跑步鎖定、搖桿自動隱藏游標、跨屍體、16:9 寬螢幕、戰術地圖迷霧與 sidecar 讀存、影片字幕與 Weasel 商店全數通過。
- **存檔零汙染**：全數 46 筆實戰存檔經 `save_text_check.py` 檢查確認 **0 筆 CJK 字串寫入引擎存檔狀態**。
