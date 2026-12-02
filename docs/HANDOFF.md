# Crusader 雙作正體中文化 & 現代操控改良 — Session Handoff

**更新日期：** 2026-12-03  
**專案目標：** 於 ScummVM `ultima8` 引擎上完成 *Crusader: No Remorse*（《鐵血十字軍：無怨無悔》）與 *Crusader: No Regret*（《鐵血十字軍：絕不後悔》）雙作完整正體中文化（Presentation-Time Localization，零修改原始遊戲檔案與存檔格式），並提供可開關的現代操控模式（`modern_controls`），最終封裝 Windows / macOS 可攜版發布包。

---

## 1. 目前雙 Repo 狀態（皆為乾淨 Checkpoint）

| 項目 | 路徑 | 分支 | 最新 Commit | 備註 |
|---|---|---|---|---|
| 主專案 Repo | `D:\git\Crusader for zh` | `main` | *(見本次提交)* | 含計畫書、工具鏈、雙作 100% PO、權威術語檔、報告與本 Handoff |
| ScummVM 引擎 Worktree | `D:\git\Crusader for zh\scummvm-src` | `crusader-zh-tw-dev` | `c615b0e586` | 源自 `pmanyeh/scummvm` (`ultima8-zh-tw-dev`)，維持 100% Ultima VIII 相容 |
| GOG 原始資料（**嚴禁修改**） | `D:\MyGames\Gog Galaxy\games\Crusader No Remorse`<br>`D:\MyGames\Gog Galaxy\games\Crusader No Regret` | — | — | 只讀來源（Remorse V1.21 / Regret V1.06） |
| 本地測試資料（不入版控） | `D:\git\Crusader for zh\private_test\` | — | — | 內含解包遊戲、`extra/*.mo`、`jf-openhuninn-2.1.ttf`、`scummvm-dev.ini`、啟動 bat |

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
| **Phase 6C** | **Checkpoint v1** | 現代操控模式（`modern_controls`）、SDL2 IME 防攔截、上游鏡頭追蹤雙 Bug 修復、現代沿牆滑走與防左鍵拖曳暫停（詳見下方待續項目） | [P6C-modern-controls.md](reports/P6C-modern-controls.md) |
| **Phase 7** | **Pending** | 完整回歸矩陣（雙作 ZH↔EN 存檔互通、U8 零回歸、Fail-Open）、Release x64 編譯、玩家文件與 Windows/macOS 打包 | — |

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

### 目前現代操控按鍵配置（`crusader_modern`）
- `WASD` / 方向鍵：8 方向自由移動｜`Shift`：衝刺｜`Space`：戰鬥翻滾／短跳｜`C` / `Ctrl`：蹲下
- 滑鼠移動：16 向瞄準｜左鍵：開火（按住連發）｜右鍵按住：舉槍瞄準＋相對方向橫移｜滾輪 / `Q`：換槍
- `E` / `Enter`：一鍵互動／拾取｜`G`：掃地撿物｜`R`：切換目標｜`Tab`：DataLink
- `1` / `m`：醫療包｜`2`：能量方塊｜`3` / `i`：切換道具｜`4` / `u`：使用道具｜`B`：引爆炸彈｜`X`：手動拔收槍｜`Z`：鏡頭置中｜`H`：高亮物品｜`F1`/`F5`/`F7`：快存／存／讀｜`Esc`：選單／解除機甲控制

---

## 4. 下個 Session 優先處理方向（使用者預告「還有很多東西要改」）

使用者確認先以目前狀態建立 Handoff 與 Commit，下一輪會繼續提出要調整的清單。建議開工時直接先聽取使用者條列的調整需求，可能涉及的方向包括：
1. **現代操控手感與細節打磨（Phase 6C v2+）**：
   - 走跑與射擊銜接、邊走邊射（strafe-shoot）或自動切換舉槍／收槍策略
   - 狹窄門框／斜角通過性、障礙物碰撞體驗
   - 武器切換、裝彈、蹲姿、翻滾、投擲／炸彈、機甲遙控等動作手感
   - 滑鼠游標在不同介面（CRT 終端機、密碼鎖、選單）與世界互動（點擊物件／門／屍體）的行為
   - 兩代差異實測（尤其 *No Regret* 高解析模式、特有武器與關卡機關）
2. **中文化介面與譯文實玩微調**：
   - 實玩中若發現任何文字溢出、換行不順、UI 位置或譯名可優化處，直接改 `localization/zh_TW/{remorse,regret}/**/*.po` 後重跑 `po_compile.py` 與 `cru_catalog.py check both` 即可生效。
3. **Phase 7 收尾與正式發布封裝**（待所有調整皆獲使用者確認滿意後執行）：
   - 雙作 ZH ↔ EN 存檔互通矩陣 + `save_text_check.py` 0 CJK 驗證 + U8 零回歸驗證 + Fail-Open（英文模式／缺字型）驗證
   - `tools\build\build_release.bat` 編譯 Release x64 執行檔
   - 撰寫玩家文件（`package/README_ZH.md`、`package/CONTROLS_ZH.md`、`package/LICENSES.md`、GOG `GAME.GOG` 解包指南與腳本）
   - 建立 `tools/package/make_package.ps1` 與 macOS 腳本範本，產出 `dist/` 可攜包並撰寫 `docs/reports/P7-release-packaging.md`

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
- 《絕不寬恕》：`private_test\launch-remorse-dev.bat`
- 《絕不後悔》：`private_test\launch-regret-dev.bat`
- 設定檔：`private_test\scummvm-dev.ini`（已含 `modern_controls=true` 與 `gameOptionI`）

---

## 6. 重要注意事項（踩坑備忘）
1. **切勿直接終止使用者開啟的遊戲視窗**：若編譯遇 `LNK1168`，請提醒使用者先關閉 ScummVM 視窗再連結。
2. **暫存錄影檔**：根目錄下的 `錄製內容 2026-12-02 *.mp4` 已由 `.gitignore` 的 `*.mp4` 規則忽略，不會進入版控；可依需要自行刪除。
3. **`No Regret` 的 `ADGF_UNSTABLE` 彈窗**：上游 ScummVM 對 `regret` 標有測試中警告彈窗，因此 `startup_check.ps1` 僅能無人值守測試 `remorse`，`regret` 需由使用者點選繼續進入。
4. **不可在 `CruAvatarMoverProcess::run()` 內呼叫 `GameMapGump::GetLocationOfItem()`**：該函式會提前呼叫 `Item::setupLerp(frameNum)` 造成角色與鏡頭補間錯亂。
5. **嚴禁修改原始遊戲資料與存檔二進位格式**：所有翻譯皆為 Presentation-Time，所有現代操控新增成員欄位均為非序列化執行期狀態。
