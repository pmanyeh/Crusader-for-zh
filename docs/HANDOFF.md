# Crusader 雙作正體中文化 & 現代操控改良 — Session Handoff

**更新日期：** 2026-12-05  
**專案目標：** 於 ScummVM `ultima8` 引擎上完成 *Crusader: No Remorse*（《十字軍：義無反顧》）與 *Crusader: No Regret*（《十字軍：絕不後悔》）雙作完整正體中文化（Presentation-Time Localization，零修改原始遊戲檔案與存檔格式），並提供可開關的現代操控模式（`modern_controls`）、戰術地圖與 16:9 / 16:10 寬螢幕支援，最終封裝 Windows / Linux / macOS 可攜版發布包。

---

## 1. 目前雙 Repo 狀態（皆為乾淨 Checkpoint）

| 項目 | 路徑 | 分支 | 最新 Commit | 備註 |
|---|---|---|---|---|
| 主專案 Repo | `D:\git\Crusader for zh` | `main` | *(見本次提交)* | 已推送至 `https://github.com/pmanyeh/Crusader-for-zh`（含 `README.md`、`docs/TESTER_GUIDE_ZH.md`、工具鏈、雙作 100% PO、權威術語檔與報告） |
| ScummVM 引擎 Worktree | `D:\git\Crusader for zh\scummvm-src` | `crusader-zh-tw-dev` | `1737a40055` | 已推送至個人 `origin`（`pmanyeh/scummvm`）；維持 100% Ultima VIII 相容 |
| GOG 原始資料（**嚴禁修改**） | `D:\MyGames\Gog Galaxy\games\Crusader No Remorse`<br>`D:\MyGames\Gog Galaxy\games\Crusader No Regret` | — | — | 只讀來源（Remorse V1.21 / Regret V1.06） |
| 本地測試資料（不入版控） | `D:\git\Crusader for zh\private_test\` | — | — | 內含解包遊戲、`extra/*.mo`、`jf-openhuninn-2.1.ttf`、`scummvm-dev.ini`、開發版啟動 bat |
| 掌機／夥伴可攜 Beta 測試包（不入版控） | `D:\git\Crusader for zh\dist\Crusader-ZH-TW-Beta-Win64.zip` | — | 88.76 MB | Release x64（對應 `1737a40055`）+ 全部 DLL（含 VC145 CRT）+ 中文資產／介面 + 純 ASCII CRLF 啟動檔 + `README_安裝與使用說明.txt` |

> **Git 推送規則：** 嚴禁推送到官方 `upstream`（`scummvm/scummvm`），也不要未經要求推送到個人 `origin`；僅在使用者明確要求時推送個人遠端。

---

## 2. 已完成里程碑一覽

| 階段 | 狀態 | 摘要 | 報告 |
|---|---|---|---|
| **Phase 0** | PASS | Repo / worktree、GOG 解包工具、`build_{dev,release}.bat`、雙作 + U8 偵測與存檔基準 | [P0-baseline.md](reports/P0-baseline.md) |
| **Phase 1** | PASS | Usecode / FLICS / 字型全面清查、ADR-001 / ADR-002 | [P1-text-surface-audit.md](reports/P1-text-surface-audit.md) |
| **Phase 2** | PASS | 合入上游 `a60993f5ee`、啟用 Crusader 本地化與 HD 文字層、4 字型覆蓋（`jf-openhuninn-2.1.ttf`）、U8 零回歸 | [P2-localization-cjk-foundation.md](reports/P2-localization-cjk-foundation.md) |
| **Phase 3** | PASS | 四大核心顯示掛點（`MovieGump`、`ComputerGump`、`CruPickupGump`、`WeaselGump`）與存檔 0 CJK 驗證 | [P3-core-poc.md](reports/P3-core-poc.md) |
| **Phase 4** | PASS | 純 Python 抽取／編譯／檢查／進度／字型覆蓋工具鏈；165 條共用權威術語檔 `authority.tsv` 核定 | [P4-toolchain-and-authority.md](reports/P4-toolchain-and-authority.md) |
| **Phase 5** | PASS | 主選單、難度選單（含高解析置中）、離開確認、Weasel 按鈕程式中文覆蓋；修復上游 IFF 2-byte 對齊 Bug（找回 Regret 107 句字幕） | [P5-bitmap-ui.md](reports/P5-bitmap-ui.md) |
| **Phase 6A** | PASS (100%) | *No Remorse* 全部 25 檔 **1,288 / 1,288（100%）** 翻譯完成，0 錯 0 缺字，已編譯 `remorse_zh_TW.mo` | [P6A-remorse-translation.md](reports/P6A-remorse-translation.md) |
| **Phase 6B** | PASS (100%) | *No Regret* 全部 19 檔 **1,014 / 1,014（100%）** 翻譯完成（雙作合計 **2,302 / 2,302 = 100%**），0 錯 0 缺字，已編譯 `regret_zh_TW.mo` | [P6B-regret-translation.md](reports/P6B-regret-translation.md) |
| **Phase 6C** | **Checkpoint v4 (Windows Beta 實測通過)** | 現代操控模式、雙搖桿＋防飄移死區、L3 切換跑步鎖定、搖桿自動隱藏游標、可跨過敵方屍體、Hor+ 16:9/16:10 寬螢幕、視窗縮放動態重建 HD 中文字、45° 科幻戰術藍圖地圖（360 射線 DDA 迷霧＋外部 sidecar＋雷達＋完整大圖）、影片字幕黑底修正、按鍵對應繁體中文修正與四項密技開關 | [P6C-modern-controls.md](reports/P6C-modern-controls.md) |
| **Phase 7** | **Next** | 跨平台建置（Linux WSL2 Ubuntu ＋ macOS GitHub Actions）、完整回歸矩陣（雙作 ZH↔EN 存檔互通、U8 零回歸、Fail-Open）與三平台正式發布封裝 | — |

---

## 3. 本次 Phase 6C 已完成引擎改動（`scummvm-src` @ `c615b0e586`）

### 改動檔案清單（17 檔）
- **選項與按鍵表：**
  - `engines/ultima/detection.h`（`GAMEOPTION_MODERN_CONTROLS = GUIO_GAMEOPTIONS18`）
  - `engines/ultima/detection_tables.h`（僅加入 `GUI_OPTIONS_REMORSE` / `GUI_OPTIONS_REGRET`）
  - `engines/ultima/metaengine.cpp`（註冊 `modern_controls`，預設 `true`）
  - `engines/ultima/ultima8/metaengine.{h,cpp}`（新增 `ACTION_SMART_USE`、`ACTION_USE_DATALINK`、`ACTION_MODERN_DODGE` 與 `crusader_modern` 按鍵表）
- **核心引擎與操控邏輯：**
  - `engines/ultima/ultima8/ultima8.{h,cpp}`（`isModernControls()`、`applyGameSettings()` 即時切換按鍵表、滾輪換槍、`ACTION_SMART_USE`、`ACTION_USE_DATALINK`、解除暫停時重設 IME）
  - `engines/ultima/ultima8/kernel/mouse.cpp`（`MOUSE_NORMAL` 顯示 frame 34 準星游標；現代模式停用左鍵拖曳避免 `Kernel::pause()` 中斷掃射）
  - `engines/ultima/ultima8/gumps/game_map_gump.cpp`（現代模式停用左鍵 look/drag；反抗軍基地 map 40 保留雙擊對話）
  - `engines/ultima/ultima8/world/actors/avatar_mover_process.{h,cpp}`（`onMouseDown/Up` 改 `virtual`，新增 `MOVE_MODERN_AIM`、`MOVE_MODERN_DODGE`）
  - `engines/ultima/ultima8/world/actors/cru_avatar_mover_process.{h,cpp}`（純唯讀等角反推 16 向滑鼠瞄準、0ms 動畫打斷與點擊緩衝 `_pendingFire`、`setToStartOfAnim()` 消除第一槍／連發卡頓、平滑 45° 沿牆滑走取代 160 單位側向瞬移、`_lastDesiredMoveDir` 追蹤玩家實際換向）
- **鏡頭與輸入法修復：**
  - `engines/ultima/ultima8/world/snap_process.cpp`（修復 `camera_on_player` 誤用 `new CameraProcess(pt)` 每秒重建 30 次鏡頭的 Bug，改為 `new CameraProcess(controlled->getObjId())`）
  - `engines/ultima/ultima8/world/camera_process.cpp`（修復 `CameraProcess::itemMoved()` 上游 `abs(_e.x - pt.z)` → `abs(_e.x - pt.x)` 筆誤）
  - `backends/events/sdl/sdl-events.h` & `backends/platform/sdl/sdl.cpp`（SDL2 遊戲執行期間 `SDL_StopTextInput()` 防止中文輸入法吃鍵，文字框聚焦 `kFeatureVirtualKeyboard` 時自動恢復 `SDL_StartTextInput()`）

### Phase 6C Checkpoint v2 新增引擎改動（`scummvm-src` @ `be00ccf1ec`，27 檔）
- **互動與瞄準修正：**
  - `world/item.cpp`：修復上游 `Item::getCentre()` 筆誤（`pt.y += shapeinfo->_z * 4` → `pt.z += shapeinfo->_z * 4`），解決互動點位移。
  - `world/item_selection_process.{h,cpp}`：新增游標優先 `smartUseItem()`（含反抗軍基地 NPC 互動）並修復 `avatarMoved()` Z 軸與 3+ 物品輪巡 Bug。
  - `world/actors/cru_avatar_mover_process.{h,cpp}`：修正 `computeMouseAim()` 槍口高度支點與準心 `0x4CC` 視覺中心對齊。
- **30Hz 等角平滑鏡頭（`smooth_camera`，預設開啟，可即時開關）：**
  - `world/snap_process.cpp`：修復 `camera->getItemNum()` 遮蔽成 0 的 Bug，改為 `camera->getTrackedItem()`。
  - `world/camera_process.{h,cpp}`：改採 30Hz 邏輯幀同步的等角 `(u = x - y, v = x + y, z)` 阻尼平滑與 4/8 倍數對齊，消除水平移動上下抖動與 120Hz 掌機重影；絕不覆蓋主角位置補間以保留原版貼圖 `_xoff` 步距鎖定。
- **完整雙搖桿與介面導航（`ui_dpad_nav`，預設開啟，可即時開關）：**
  - `ultima8/metaengine.{h,cpp}`、`ultima8.{h,cpp}`、`cru_avatar_mover_process.{h,cpp}`、`main_actor.{h,cpp}`：以 `EVENT_JOYAXIS_MOTION` + 圓形死區（≥25%）取代 Keymapper 半軸綁定，支援左搖桿移動、右搖桿 16 向瞄準、十字鍵上下換武器／左右換物件、`X` 使用物件、`A` 互動與介面點擊、`B`/`RB` 翻滾、`Y` 引爆炸彈、`RT` 開火、`LT` 瞄準橫移。
  - `gumps/keypad_gump.{h,cpp}`、`gumps/weasel_gump.{h,cpp}`：新增密碼鎖與軍火商方向鍵／十字鍵焦點導航與直啟 CLI 的 GUI Keymap 同步。
- **狀態列名稱顯示與四項執行期密技開關（皆可於 ScummVM 引擎選項即時開關，零存檔汙染）：**
  - `gumps/cru_status_gump.cpp`：新增帶快取的 `CruHudNameBadge` 顯示武器與物件名稱（`hud_item_name`，預設開啟）。
  - `world/actors/{actor,main_actor,cru_avatar_mover_process,auto_firer_process}.cpp`、`gumps/weasel_gump.cpp`：新增四項預設關閉的純執行期密技：`cheat_invincible`（無敵）、`cheat_infinite_ammo`（無限彈藥與能量）、`cheat_free_shop`（軍火商免費購物，僅 Remorse）、`cheat_infinite_items`（道具無限使用）。
  - `world/item_sorter.cpp`：多筆異常貼圖警告去重，避免 Console 刷屏。
- **Windows 掌機 Release x64 測試經驗備忘：**
  - `dist/Crusader-ZH-TW-Test-Win64/` 已驗證可攜打包（附 VC145 CRT DLL、純 ASCII+CRLF `.bat`、`--no-console` + 失敗自動停住印 `last-run.log`）。
  - Windows 11 掌機上 `fullscreen=false` + `window_maximized=true` + `vsync=true` + `gfx_mode=opengl` 可保留高解析中文字且不觸發 OpenGL 全螢幕閃屏；未簽章自編 exe 若遇系統 Device Guard 封鎖，為 Windows 11 智慧應用程式控制（Smart App Control）所致。

### Phase 6C Checkpoint v3 新增引擎改動（`scummvm-src` @ `9fa4be7d7d`，14 檔，已推送至 `pmanyeh/scummvm`）
- **45° 等角科幻戰術地圖與雷達小地圖（`world/cru_tactical_map.{h,cpp}`、`gumps/cru_tactical_map_gump.{h,cpp}`）：**
  - **右上角半透明雷達 HUD（`CruTacticalMapHudGump`）**：純執行期（`FLAG_DONT_SAVE`）、絕不攔截滑鼠點擊、選單／過場自動隱藏；即使手動隱藏 HUD 仍持續記錄探索迷霧。
  - **獨立完整戰術大地圖（`CruTacticalMapGump`）**：非透明 Overlay，開啟時暫停遊戲，支援滑鼠拖曳／滾輪、鍵盤 `WASD`/方向鍵/`+`/`-`/`C`/`F`/`H`/`R` 與搖桿左搖桿/十字鍵/`LB`·`RB`/`L3`/`Y`/`X`/`B`/`Back`，內含雙語垂直置中圖例與即時切換按鈕。
  - **真視線遮擋探索迷霧（LOS Fog-of-War）＋ 外部 Sidecar**：`1024×1024`（64 世界單位／格）迷霧網格搭配 32 單位局部牆壁／關門遮蔽格與 360° 180 道射線追蹤，牆後與未開門後的房間／敵人不會被透視，開門後 0.25s 內自動揭露新視野；黃點排除 `SF_CONTAINER`／`SF_MONSTEREGG`／`SI_CRU_NPC`／`FLG_BROKEN`（不標記陣亡屍體）；存讀檔同步寫入外部 `<target>_fow.<slot>.bin` sidecar（v2 裁切壓縮），零遊戲存檔汙染且完全 Fail-Open。
  - **全可自訂按鍵與搖桿短按／長按複合鍵**：`crusader_modern` 註冊 `ACTION_TACTICAL_MAP`（預設 `Tab`）、`ACTION_USE_DATALINK`（預設 `K`）、`ACTION_TOGGLE_MINIMAP`（預設 `N`）與 `ACTION_MAP_OR_DATALINK`（預設搖桿 `JOY_BACK`：短按 `< 350ms` 開戰術地圖、長按 `≥ 350ms` 開 DataLink），皆可於 ScummVM Keymapper 自由重綁。
- **遊戲內設定／音訊即時生效修復（`gumps/cru_menu_gump.cpp`）：**
  - 修復上游 Crusader `Esc → 系統設定` 直接呼叫 `GUI::ConfigDialog::runModal()` 漏同步的 Bug，改為呼叫 `Ultima8Engine::openConfigDialog()`，讓音樂／音效／語音音量、靜音與所有引擎選項按下「確定」後立即生效不需重啟。
- **軍火商（Weasel）中文按鈕按下貼合修復（`gumps/weasel_gump.cpp`）：**
  - `CruWeaselLabelButton` 改為掃描未按下（frame 0）與按下（frame 1）兩幀的 2D 四連通最大亮面區域（隔離金屬外框反光亮點）與真實底色，逐列貼合圓角／斜角外型，並在按下時同步移動中文文字至按下幀重心，消除外框破綻與色差。

### Phase 6C Checkpoint v4 新增引擎改動（`scummvm-src` @ `1737a40055`，33 檔，已推送至 `pmanyeh/scummvm`）
- **Hor+ 寬螢幕支援（`widescreen`，`GUIO_GAMEOPTIONS29` / `gameOptionT`，預設 `true`）：**
  - `engines/ultima/{detection.h,detection_tables.h,metaengine.cpp}`、`ultima8.{h,cpp}`、`gumps/{cru_status_gump,desktop_gump,movie_gump,weasel_gump,cru_credits_gump,cru_demo_gump,cru_menu_gump}.cpp`：自動依螢幕比例左右擴展真寬螢幕視野（1:1 正方形像素零變形；16:9 為 `854×480`／`1280×720`、16:10 為 `768×480`／`1152×720`），支援遊戲中即時切換，狀態列／過場影片／選單／製作人員名單皆自動置中並補黑邊。
- **動態重建高解析中文字（視窗縮放／最大化／全螢幕零模糊）：**
  - `ultima8.{h,cpp}`、`gumps/widgets/text_widget.{h,cpp}`、`gumps/{computer_gump,cru_status_gump,cru_tactical_map_gump}.{h,cpp}`、`kernel/mouse.h`：監聽 `Common::EVENT_SCREEN_CHANGED` 並追蹤 `_lastOverlayW/_lastOverlayH`（150ms 防抖），視窗放大或全螢幕時自動依新解析度重建 `_hdScreen` 與 HD CJK 字型並通知各文字 Gump 重排。
- **ScummVM 按鍵對應介面繁體中文修復：**
  - `ultima8/metaengine.cpp`、`backends/keymapper/hardware-input.cpp`：將「十字軍（現代操控）」置頂、補齊所有按鍵動作繁體中文說明，並修正上游將 `KEYCODE_HOME` 誤譯為「老闆鍵」的問題改顯示 `"Home"`。
- **戰術地圖實測問題全面修復（`world/cru_tactical_map.{h,cpp}`、`gumps/cru_tactical_map_gump.{h,cpp}`、`world/map_glob.h`）：**
  - 以安全邊界裁切 `fillClippedRect()` 修正傳送點／敵人到達小地圖邊緣觸發 `common/rect.h:201`（`isValidRect()`）崩潰。
  - 新增 `isHostileCrusaderActor()` 取代 U8 專用 `Actor::_alignment`（Crusader 永遠為 0），正確以紅點標示活體敵人／砲塔、綠點標示友方人員。
  - 開啟戰術大地圖時暫時停用 `Keymapper`（關閉／解構／暫停保證恢復）並補上 `onJoyButtonUp()`，解決搖桿操作被 GUI Keymap / `VirtualMouse` 攔截的問題；按鈕改標 `[R/R3]`、`[C/L3]`。
  - 修正主角方向箭頭 45° 偏差，改用與 `worldToScreen()` 一致的 2:1 等角向量投影 `(wdx - wdy, (wdx + wdy) * 0.5f)`。
  - 迷霧視線追蹤升級為 360 射線精確 2D DDA（含對角夾縫阻擋）、將 `512×512` 大地板塊依探索格裁切、排除非 `SI_LAND` 虛空蓋板（`shape 15` / `538`）、支援零厚度與 `sz==1` 剖面南／東牆及遠處 `GlobEgg` 唯讀展開；並修正 Crusader 牆壁 `-2` 世界座標偏移導致的 `stampBlocker` 溢出與雙側垂直探針 `isWallExplored()`，使四面牆壁在迷霧下完全對稱繪製。
- **掌機與操作 QoL 強化：**
  - **搖桿操作自動隱藏滑鼠游標**（`kernel/mouse.{h,cpp}`、`ultima8.cpp`）：Crusader 遊玩與戰術地圖中偵測到搖桿按鍵或軸位移超過死區即自動隱藏游標，移動／點擊滑鼠、開啟非地圖選單或暫停時立即恢復（Ultima VIII 零影響）。
  - **影片字幕黑底精準對齊**（`gumps/movie_gump.{h,cpp}`）：移除 `PaintThis` 對 `textdims.top`（`-baseline`）的重複扣除，改為貼合實際字幕寬高與內距繪製黑底，並補上 `RenderSurfaceChanged()` 視窗縮放重排。
  - **切換跑步鎖定（`ACTION_TOGGLE_RUN`，預設 `L3`）＋ HUD 徽章**（`metaengine.{h,cpp}`、`avatar_mover_process.h`、`cru_avatar_mover_process.{h,cpp}`、`cru_status_gump.cpp`）：按一下 `L3` 鎖定跑步模式（開啟地圖／終端機不重置，移動中即時切換跑走），再按一次解除；鎖定期間於底部能量條上方顯示精巧「跑步鎖定」徽章；原 `Shift` / `LB` 按住衝刺維持保留。
  - **可跨過敵方屍體（`passable_corpses`，預設 `true`）**（`ultima8.{h,cpp}`、`world/current_map.cpp`）：於 `getPositionInfo` / `scanForValidPosition` / `sweepTest` 排除已倒地的 Crusader NPC 屍體碰撞，不再於窄走廊／門口卡路或擋子彈，同時完整保留搜屍撿物（`areaSearch` / 點擊）、《絕不後悔》冰凍雕像（`0x5d6`）補槍擊碎與著火奔跑敵人（`0x576`）。

### 目前所有新增 ScummVM 引擎選項（僅 Crusader，皆可於 `Ctrl+F5 → 選項 → 引擎` 或 `Esc → 系統設定` 即時開關）
- `GUIO_GAMEOPTIONS18` (`gameOptionI` / `modern_controls`，預設 `true`)：現代操控模式
- `GUIO_GAMEOPTIONS19` (`gameOptionJ` / `smooth_camera`，預設 `true`)：平滑鏡頭跟隨
- `GUIO_GAMEOPTIONS20` (`gameOptionK` / `ui_dpad_nav`，預設 `true`)：介面方向鍵導航（密碼鎖／軍火商）
- `GUIO_GAMEOPTIONS21` (`gameOptionL` / `hud_item_name`，預設 `true`)：狀態列顯示武器與物件名稱
- `GUIO_GAMEOPTIONS22` (`gameOptionM` / `cheat_invincible`，預設 `false`)：密技：無敵模式
- `GUIO_GAMEOPTIONS23` (`gameOptionN` / `cheat_infinite_ammo`，預設 `false`)：密技：無限彈藥與能量
- `GUIO_GAMEOPTIONS24` (`gameOptionO` / `cheat_free_shop`，預設 `false`，僅 `remorse`)：密技：軍火商免費購物
- `GUIO_GAMEOPTIONS25` (`gameOptionP` / `cheat_infinite_items`，預設 `false`)：密技：道具無限使用
- `GUIO_GAMEOPTIONS26` (`gameOptionQ` / `tactical_map`，預設 `true`)：戰術地圖與小地圖雷達
- `GUIO_GAMEOPTIONS27` (`gameOptionR` / `tactical_map_radar`，預設 `true`)：地圖雷達顯示敵我訊號
- `GUIO_GAMEOPTIONS28` (`gameOptionS` / `tactical_map_reveal`，預設 `false`)：地圖全圖顯示／關閉迷霧
- `GUIO_GAMEOPTIONS29` (`gameOptionT` / `widescreen`，預設 `true`)：寬螢幕模式（16:9 / 16:10 Hor+）
- *(ini 設定)* `passable_corpses`（預設 `true`）：可跨過已倒地的敵方屍體（若欲還原原版實體碰撞可設為 `false`）

### 目前現代操控按鍵配置（`crusader_modern`，皆可於 Keymapper 自訂）
- **鍵鼠**：`WASD` / 方向鍵（8 向移動）｜`Shift`（按住衝刺）｜`Space`（翻滾／短跳）｜`C` / `Ctrl`（蹲下）｜滑鼠（16 向瞄準）｜左鍵（開火）｜右鍵按住（舉槍瞄準＋橫移）｜滾輪 / `Q`（換槍）｜`E` / `Enter`（游標優先互動／拾取／NPC 對話）｜`G`（掃地撿物）｜`R`（切換目標）｜`Tab`（完整戰術地圖）｜`N`（開關右上角小地圖）｜`K`（DataLink）｜`1`/`M`（醫療包）｜`2`（能量方塊）｜`3`/`I`（切物件）｜`4`/`U`（用物件）｜`B`（引爆炸彈）｜`F1`/`F5`/`F7`（快存／存／讀）｜`Esc`（選單／解除機甲）
- **搖桿**：左搖桿（8 向移動＋≥25% 圓形死區）｜右搖桿（16 向瞄準）｜`RT`（開火）｜`LT`（瞄準橫移）｜`LB`（按住衝刺）｜`L3`（切換跑步鎖定）｜`B`/`RB`（翻滾）｜`R3`（蹲下）｜`A`（互動／拾取／對話／介面點擊）｜十字鍵 上下（上／下一把武器）｜十字鍵 左右（上／下一個物件）｜`X`（使用物件）｜`Y`（引爆炸彈）｜`Back`（短按：完整戰術地圖；長按：DataLink）｜`Start`（選單／解除機甲）

---

## 4. 下個 Session 優先處理方向

Windows 掌機與桌機 Beta 測試已全數通過，雙 Repo（主專案 `main` 與引擎 `crusader-zh-tw-dev` @ `1737a40055`）皆已同步推送至個人 GitHub 遠端。新 Session 優先方向：
1. **跨平台建置與驗證（Linux ＋ macOS）**：
   - **Linux（x86_64）**：利用本機已安裝好的 **WSL2 Ubuntu** 環境拉取 `crusader-zh-tw-dev`、安裝建置依賴並編譯原生 Linux `scummvm`（支援中文資產、寬螢幕與現代操控），產出可攜打包與啟動腳本並實測。
   - **macOS（Apple Silicon / Intel）**：透過 GitHub Actions macOS runner 編譯 `.app` Bundle（含字型與 `.mo`），交付夥伴實機測試。
2. **兩代完整實測（特別是 *No Regret*）**：
   - 實測 *No Regret* 高解析模式、特有武器（含冰凍槍碎裂機制）、機關、DataLink、過場字幕與搖桿操作。
3. **Phase 7 收尾與三平台正式發布封裝**：
   - 雙作 ZH ↔ EN 存檔互通矩陣 + `save_text_check.py` 0 CJK 驗證 + U8 零回歸驗證 + Fail-Open（英文模式／缺字型）驗證。
   - 建立自動化封裝腳本 `tools/package/make_package.ps1`（納入 VC145 CRT、純 ASCII CRLF `.bat`、掌機安全預設 `scummvm.ini` 與 `LICENSES.md`）與 Linux / macOS 封裝流程。
   - 撰寫 `docs/reports/P7-release-packaging.md` 並更新 `docs/reports/P6C-modern-controls.md`。

---

## 5. 常用開發與驗證指令速查

```powershell
# 1. 編譯 Debug 開發版（注意：連結前需先請使用者關閉開啟中的 scummvm.exe 視窗）
cmd /c "tools\build\build_dev.bat"

# 2. 編譯 Release 正式版
cmd /c "tools\build\build_release.bat"

# 3. 執行自動化啟動檢查（不互動、自動關閉）
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\automation\startup_check.ps1" -Config "private_test\scummvm-dev.ini" -Target remorse -Seconds 15

# 4. 翻譯檢查、進度、缺字檢查與重新編譯雙作 MO
python tools\catalog\cru_catalog.py check both
python tools\catalog\progress.py
python tools\validate\font_coverage.py --font "private_test\extra\jf-openhuninn-2.1.ttf"
python tools\catalog\po_compile.py --po-dir localization\zh_TW\remorse --out private_test\extra\remorse_zh_TW.mo
python tools\catalog\po_compile.py --po-dir localization\zh_TW\regret --out private_test\extra\regret_zh_TW.mo

# 5. 存檔 0 CJK 檢查
python tools\validate\save_text_check.py private_test\saves\remorse\*.00* private_test\saves\regret\*.00*
```

### 開發版實機啟動器（請使用者自行操作）
- 《十字軍：義無反顧》：`private_test\launch-remorse-dev.bat`
- 《十字軍：絕不後悔》：`private_test\launch-regret-dev.bat`
- 設定檔：`private_test\scummvm-dev.ini`（已含 `gameOptionI`～`T` 全部新選項）

---

## 6. 重要注意事項（踩坑備忘）
1. **切勿直接終止使用者開啟的遊戲視窗**：若編譯遇 `LNK1168`，請提醒使用者先關閉 ScummVM 視窗再連結；編譯前先用 `Get-Process scummvm` 確認。
2. **暫存錄影檔**：根目錄下的 `錄製內容 *.mp4` 已由 `.gitignore` 的 `*.mp4` 規則忽略，不會進入版控；可依需要自行刪除。
3. **`No Regret` 的 `ADGF_UNSTABLE` 彈窗**：上游 ScummVM 對 `regret` 標有測試中警告彈窗，因此 `startup_check.ps1` 僅能無人值守測試 `remorse`，`regret` 需由使用者點選繼續進入。
4. **不可在 `CruAvatarMoverProcess::run()` 內呼叫 `GameMapGump::GetLocationOfItem()`**：該函式會提前呼叫 `Item::setupLerp(frameNum)` 造成角色與鏡頭補間錯亂。
5. **嚴禁對 Crusader 主角套用位置補間（`Item::doLerp` 或週期覆蓋）**：原版美工把 `-f._deltaDir` 直接烤進每張跨步貼圖的 `_xoff` 裡，只會在 `lerp_factor = 256` 時與位移抵銷；若對主角做子幀位置補間，每踏一步就會來回彈跳 ±24px。平滑鏡頭必須採 **30Hz 同頻更新** + **等角 `(u = x - y, v = x + y, z)` 4/8 對齊**（避免水平移動上下抖動與 120Hz 掌機重影）。
6. **Windows 打包 `.bat` 必須是純 ASCII + CRLF（`\r\n`）**：含 UTF-8 中文且用 LF 換行的 `.bat` 會導致 `cmd.exe` 解析位元組位移錯亂；另外做煙霧測試時**切勿直接把 `scummvm.exe` 指向 `dist\...\scummvm.ini`**，否則 ScummVM 會把開發機的 `last_fullscreen_mode_width/height` 寫進發布設定檔（應改用 scratch 暫存 ini）。
7. **所有額外加入的功能都必須可在 ScummVM「遊戲選項 → 引擎」自由開關**，且**嚴禁修改原始遊戲資料與存檔二進位格式**（所有新欄位皆為非序列化執行期狀態，Ultima VIII 100% 不受影響）。
8. **引擎實作踩坑備忘（v4 新增）**：
   - `Common::Rect32(l, t, r, b)` 即使在 Release 版仍會對 `l <= r && t <= b` 執行 `assert(isValidRect())`，繪製任何裁切矩形前必須先檢查 `l >= r || t >= b`。
   - Crusader 牆壁座標對齊 `[32*k - 2 .. 32*(k+1) - 2]`，格化至 32 單位遮蔽格時須內縮 4 單位（`(x0 + 4)/32 .. (x1 - 5)/32`），否則東南側牆壁會往房內溢出 30 單位造成迷霧遮蔽錯誤。
   - `TextWidget` 的 `_dims.top` 為 `-baseline`，在 `Gump::GumpToParent()` 繪製時已被抵銷，外層背景框不可再重複加上 `textdims.top`。
   - ScummVM 的 `GUI` keymap 與 `VirtualMouse` 會在 `ModalGump` 期間攔截 `JOY_LEFT_STICK`／`JOY_Y` 等搖桿鍵，需要原始搖桿輸入的 Modal 介面（如 `CruTacticalMapGump`）須在啟用期間暫停 `Keymapper` 並於關閉／暫停時恢復。
   - Crusader 不使用 U8 的 `Actor::_alignment`（恆為 0），判斷敵我須以 `ACT_SURRENDERED`、`isInCombat()`、武器／砲塔貼圖與戰鬥活動號為準。
