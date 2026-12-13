# Crusader 雙作正體中文化 & 現代操控改良 — Session Handoff

**更新日期：** 2026-12-13  
**專案目標：** 於 ScummVM `ultima8` 引擎上完成 *Crusader: No Remorse*（《十字軍：義無反顧》）與 *Crusader: No Regret*（《十字軍：絕不後悔》）雙作完整正體中文化（Presentation-Time Localization，零修改原始遊戲檔案與存檔格式），並提供可開關的現代操控模式（`modern_controls`）、戰術地圖與 16:9 / 16:10 寬螢幕支援，最終封裝 Windows / Linux / macOS 可攜版發布包。

---

## 1. 目前雙 Repo 與本機開發環境狀態

| 項目 | 路徑 | 分支 | 最新 Commit | 備註 |
|---|---|---|---|---|
| 主專案 Repo | `D:\git\Crusader-for-zh` | `main` | *(已同步推送至 `origin/main`)* | 遠端：`https://github.com/pmanyeh/Crusader-for-zh` |
| ScummVM 引擎目錄 | `D:\git\Crusader for zh\scummvm-src` | `crusader-zh-tw-dev` | `e361b00e4e` | 遠端：`pmanyeh/scummvm`（已推送）；含雙作全破驗證、8 項上游遊戲引擎修復與 `engine.cpp` 無 TTS 平台警告對話框語系初始化修正 |
| 本地測試資料（不入版控） | `D:\git\Crusader for zh\private_test\` | — | — | 內含雙作解包遊戲（MD5 驗證 PASS）、134 筆實戰存檔（0 CJK）、`extra/*.mo`、`jf-openhuninn-2.1.ttf`、`ultima8.dat`、`scummvm-dev.ini`、開發版啟動 `.bat` |
| Windows Release 可攜發布包（不入版控） | `D:\git\Crusader for zh\dist\Crusader-ZH-TW-v1.0.0-Win64.zip` | — | 131.58 MB | Release x64（對應 `e361b00e4e`）+ 全部 DLL（含 VC145 CRT）+ 全語系 `fonts.dat`/`fonts-cjk.dat` + 中文資產／介面 + 純 ASCII CRLF 啟動檔 + 完整授權與 `prepare_gog_data.py`（13/13 矩陣 & SmokeTest PASS） |
| Linux Release 可攜發布包（不入版控） | `D:\git\Crusader for zh\dist\Crusader-ZH-TW-v1.0.0-Linux-x86_64.tar.gz` | — | 57 MB | WSL2 Ubuntu 26.04 GCC 15 編譯（對應 `e361b00e4e`）+ 全語系 `fonts.dat`/`fonts-cjk.dat` + WSLg 自動 Wayland 啟動腳本；已於 WSL2 實機驗證繁中主題、游標隱藏與 Windows 存檔互通 |
| Ultima VIII 回歸參考來源（只讀） | `G:\GOG Galaxy\Games\Ultima 8\ENGLISH` | — | — | 用於 `--detect` 與啟動零回歸驗證 |

> **Git 推送規則：** 嚴禁推送到官方 `upstream`（`scummvm/scummvm`），也不要未經要求推送到個人 `origin`；僅在使用者明確要求時推送個人遠端。

---

## 2. 已完成里程碑一覽（Phase 0 ～ Phase 7 全數完成）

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
| **Phase 6C** | **PASS (v4)** | 現代操控模式、雙搖桿＋防飄移死區、L3 跑步鎖定、搖桿自動隱藏游標、可跨過敵方屍體、Hor+ 16:9/16:10 寬螢幕、視窗縮放動態重建 HD 中文字、45° 科幻戰術藍圖地圖（360 射線 DDA 迷霧＋外部 sidecar＋雷達＋完整大圖）、影片字幕黑底修正、按鍵對應繁體中文修正與四項密技開關 | [P6C-modern-controls.md](reports/P6C-modern-controls.md) |
| **Phase 7** | **PASS** | 13/13 自動化回歸矩陣通過（雙作 + U8 偵測、48 筆存檔 0 CJK、ZH→EN 存檔互通載入、Fail-Open、U8 零回歸）；Windows Release x64 發布包（`dist/Crusader-ZH-TW-v1.0.0-Win64.zip`）封裝與煙霧驗證 PASS；Linux / macOS 打包腳本與 GitHub Actions 工作流就緒 | [P7-release-packaging.md](reports/P7-release-packaging.md) |

---

## 3. 近期實戰通關修復與 Phase 7 項目

- **雙作實機完整通關驗證（2026-12-10 ～ 2026-12-11）**：
  - *Crusader: No Remorse*（《十字軍：義無反顧》）：使用者實機完整打通。
  - *Crusader: No Regret*（《十字軍：絕不後悔》）：使用者實機完整打通，並於通關測試期間修復 6 項 ScummVM 上游引擎／編解碼器 Bug（`scummvm-src` @ `d413a22fa7`、`30fe4e43fc`，共 11 檔，已推送至 `pmanyeh/scummvm`）：
    1. **`Xxan` 過場影片色彩異常**（`image/codecs/xan.{h,cpp}`）：改為自動偵測 WC4 16-bit 壓縮色度表與 8-bit `(U,V)` 色度表（取代原本寫死 `_wc4Mode = false`），將 `_ubuf`/`_vbuf` 初始化為中性灰 `0x80`，並將 5-bit 擴展限定於 WC4 分支且收緊邊界檢查（全 97 支 AVI / 43,052 幀驗證 0 誤判）。
    2. **蜘蛛地雷無限掉落／存檔閃退／放置後不動**（`item.cpp`、`actor_anim_process.{h,cpp}`、`regret_intrinsics.h`、`actor.cpp`、`cru_avatar_mover_process.cpp`）：在 `I_legalMoveToPoint` 加入 `uint8` Z 軸下溢保護（`start.z < 16 && z >= 248`）；修復 `ActorAnimProcess::_tracker` 釋放後未歸零導致存檔／銷毀 UAF 閃退；補接 `regret` intrinsic `0x61`（Demo `0x66`）至 `Actor::I_isKneeling`；在 `Actor::doAnim` 解析 `crusaderAbsoluteAnimFlag` 讓蹲姿旗標正確設定，並於 `CruAvatarMoverProcess` 待機時保留蹲姿。
    3. **開啟無敵跳入無底洞（`PIT`）卡死凍結**（`actor.cpp`）：在 `Actor::receiveHitCru` 放行 `No Regret` 的 `PIT` 致命陷阱（`other == 0 && damage_type == 8`），避免 `PIT` 同步 `while (!actor->isDead())` 迴圈在 `cheat_invincible` 下無窮鎖死。
    4. **電梯關門播放前作殘留慘叫聲**（`sound_flex.cpp`）：改從 20-byte `ASFX` 檔頭 offset `+4` 讀取正確 `sampleLen`（原 ScummVM 忽略檔頭長度並直接讀整個 Flex 條目），修復《絕不後悔》原地覆寫前作 `SOUND.FLX` 槽位造成的 53 個殘留尾音（含電梯 `ELEVDCLM`/`ELEVDCLS` 尾端殘留前作 `FEMBURN5`/`FEMBURN3` 尖叫）。
    5. **連續過場動畫重疊與電腦終端提前繼續**（`movie_gump.cpp`、`computer_gump.cpp`）：在 `MovieGump::I_playMovieCutsceneRegret` 與 `ComputerGump::I_readComputer` 建立 `GumpNotifyProcess` 並讓呼叫中 `Process` 呼叫 `waitFor()`，解決第 5 關結尾 `05E` → `05F` 等連續影片疊播雙聲道與 `ComputerGump` → `KeypadGump` 重疊問題。
    6. **關卡中使用 DataLink 後下方 HUD 消失**（`regret_intrinsics.h`）：將 `0x00B6`（Demo `0x0073`、德文 `0x00B6`）由空實作 `UCMachine::I_true` 改接為 `CruStatusGump::I_showStatusGump`，讓 DataLink 退出時正常恢復底部狀態欄。
    7. **《絕不後悔》聖誕節音樂彩蛋改為預設關閉且可即時切換**（`scummvm-src` @ `8d74dff7c3`：`metaengine.cpp`、`cru_music_process.{h,cpp}`、`ultima8.cpp`、`package/scummvm.ini.template`）：修正上游 `always_christmas` 預設誤為 `true` 導致全年播放聖誕鈴聲的問題，改為預設 `false` 並完全由引擎選項控制，支援遊戲中即時切換且載入舊存檔自動恢復原關卡配樂。
    8. **雙作通關人員清單後主選單防 `ESC` 卡黑畫面**（`scummvm-src` @ `8d74dff7c3`：`menu_gump.{h,cpp}`、`main_menu_process.cpp`、`cru_menu_gump.{h,cpp}`、`ultima8.cpp`、`cru_tactical_map_gump.cpp`）：`MainMenuProcess` 開啟的主選單（通關結局／陣亡／Demo 結束）設為 `allowClose = false`，禁止以 `ESC`／`ACTION_MENU` 關閉並於 `cruStasis` 隱藏小地圖，同時修復 `cru_menu_gump.h` 與 `weasel_gump.h` 重複 header guard。
    9. **WSL2 Linux 實測與三平台打包補強**（`scummvm-src` @ `e361b00e4e` + 主專案打包腳本）：修復 `engines/engine.cpp` 在無 TTS 平台直接啟動時警告視窗未先初始化 `g_gui` 語系的問題；三平台打包皆補入完整 `fonts.dat` + `fonts-cjk.dat` 讓 `scummremastered` 繁中主題穩定載入；`scummvm.ini.template` 為 `[regret]` 設 `enable_unsupported_game_warning=false`；Linux 啟動腳本於 WSLg 自動啟用 `SDL_VIDEODRIVER=wayland` 解決雙游標問題。
- **Phase 6C v4.2 密碼鎖原生搖桿與高亮（`scummvm-src` @ `c4f6609adb`，3 檔，已推送至 `pmanyeh/scummvm`）**：
  - `keypad_gump.{h,cpp}`、`ultima8.cpp`：開啟密碼鎖時（`ui_dpad_nav=true`）停用 `VirtualMouse` 攔截並隱藏游標，自動高亮數字 `1` 並繪製金黃色雙層外框與按壓亮綠閃爍；支援左搖桿（含防漂移遲滯死區與長按連發）／十字鍵 3×4 格狀移動、`A` 輸入、`X` 退格、`B` 退格／關閉、`Start` 直接送出、`Y`/`Back` 立即取消，鍵鼠仍可完全共存。
- **Phase 6C v4.1 實機修正（`scummvm-src` @ `6602a59c85`，13 檔，已推送至 `pmanyeh/scummvm`）**：
  - **抗漂移搖桿游標隱藏＋`VirtualMouse` 歸零**（`virtual-mouse.{h,cpp}`、`keymapper.{h,cpp}`、`default-events.{h,cpp}`、`common/events.h`、`ultima8.{h,cpp}`）：切換 Keymap／選單／暫停時歸零 `VirtualMouse` 殘留速度，偵測到搖桿即自動隱藏游標，實體滑鼠位移 `≥ 4` 遊戲像素或點擊才顯示，並採各軸基準點免疫搖桿原地漂移搶回游標。
  - **搖桿優先拾取散落物**（`item_selection_process.cpp`）：游標隱藏期間忽略隱形游標座標，且無可見游標指定目標時優先拾取門禁卡／道具／彈藥／武器（解決桌上門禁卡被旁邊終端機遮蔽無法以搖桿 `A` 撿起的問題；若已滿／重複自動略過轉而互動終端機）。
  - **放置炸彈／醫療站鏡頭穩定與小地圖不閃爍**（`snap_process.cpp`、`cru_tactical_map_gump.cpp`）：`camera_on_player` 開啟時進入 `in_stasis` 維持當前鏡頭不跳去 SnapEgg，且右上角小地圖改同步原生 `CruStatusGump` 顯示狀態。
  - **修復原版 1995 *No Remorse* 反抗軍基地 `DATALINK` 隱藏 HUD Bug**（`main_actor.cpp`、`ultima8.cpp`）：在反抗軍基地（`map > 30`）略過呼叫原版漏掉 `I_showStatusGump()` 的 `DATALINK` 腳本，並於讀檔時自動復原已受影響的既有存檔。
- **建置與工具腳本去硬編碼**：
  - `tools/build/build_dev.bat`、`tools/build/build_release.bat`：自動透過 `vswhere` 偵測 Visual Studio、自動尋訪含 `x64-windows` 的 `vcpkg` 目錄、自動以 CMake 建置 `create_project.exe`，不再綁死舊路徑 `D:\git\Crusader for zh`。
  - `tools/setup/prepare_gog_data.py`、`tools/diagnostics/cru_dis.py`、`tools/diagnostics/flic_inspect.py`：改以相對 `REPO_ROOT` 解析測試目錄。
- **自動化回歸驗證**：
  - `tools/validate/run_p7_matrix.ps1`：單一指令執行全 13 項 Phase 7 門檻（PO 檢查、字型覆蓋、48 筆存檔 0 CJK、三作偵測、繁中／英文切換、Fail-Open 缺字型與損毀 `.mo`、ZH 存檔在 EN／ZH 模式載入驗證、Ultima VIII 零回歸）。
- **發布包模板與授權文件（`package/`）**：
  - `package/LICENSES.md`、`package/extra/jf-openhuninn-OFL.txt`、`package/CHANGELOG.md`、`package/TRANSLATION_CREDITS.md`、`package/scummvm.ini.template`。
- **三平台封裝與 CI**：
  - Windows：`tools/package/make_package.ps1`（自動編譯 `.mo`、收集 DLL 與 VC145 CRT、驗證純 ASCII CRLF `.bat`、於暫存 scratch ini 執行煙霧測試、封裝 ZIP）。
  - Linux：`tools/package/make_linux_package.sh`（支援 `--build` 原生編譯與 `.tar.gz` 打包）。
  - macOS：`tools/package/make_macos_bundle.sh`（支援 `--build`、`dylibbundler` 打包相依函式庫、`Crusader-ZH-TW.app` 組裝、ad-hoc `codesign` 與 `.zip` 打包）。
  - GitHub Actions：`.github/workflows/build-packages.yml`（可手動 `workflow_dispatch` 或推送 `v*` tag 自動產出 Linux x86_64 與 macOS arm64 / x86_64 Artifact）。

---

## 4. 下一步建議

1. **觸發 GitHub Actions 產出 macOS（Apple Silicon `arm64` + Intel `x86_64`）與 Ubuntu 24.04 Linux 包**：至 GitHub Actions 手動執行 `Build Portable Packages (Linux & macOS)`（或推送 `v1.0.0` tag 自動觸發），下載 macOS ZIP 交由夥伴實測。
2. **正式 GitHub Release `v1.0.0`**：彙整 Windows (`Crusader-ZH-TW-v1.0.0-Win64.zip`)、Linux (`Crusader-ZH-TW-v1.0.0-Linux-x86_64.tar.gz`)、macOS (`arm64` & `x86_64`) 三平台可攜包與 SHA-256 校驗碼發布。

---

## 5. 常用開發與驗證指令速查

```powershell
# 1. 編譯 Debug 開發版 / Release 正式版（連結前先確認無執行中的 scummvm.exe）
cmd /c "tools\build\build_dev.bat"
cmd /c "tools\build\build_release.bat"

# 2. 執行 Phase 7 全套 13 項自動化回歸矩陣
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\validate\run_p7_matrix.ps1" -BuildType Release

# 3. 封裝並煙霧測試 Windows Release x64 可攜發布包
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\package\make_package.ps1" -Version "v1.0.0" -SmokeTest

# 4. 翻譯檢查、進度、缺字檢查與重新編譯雙作 MO
python tools\catalog\cru_catalog.py check both
python tools\catalog\progress.py
python tools\validate\font_coverage.py private_test\extra\jf-openhuninn-2.1.ttf localization\zh_TW
python tools\catalog\po_compile.py -o private_test\extra\remorse_zh_TW.mo zh_TW localization\zh_TW\remorse
python tools\catalog\po_compile.py -o private_test\extra\regret_zh_TW.mo zh_TW localization\zh_TW\regret

# 5. 存檔 0 CJK 檢查
python tools\validate\save_text_check.py private_test\saves\remorse private_test\saves\regret
```

### 開發版實機啟動器（請使用者自行操作）
- 《十字軍：義無反顧》：`private_test\launch-remorse-dev.bat`
- 《十字軍：絕不後悔》：`private_test\launch-regret-dev.bat`
- 設定檔：`private_test\scummvm-dev.ini`（含 `remorse`、`regret`、`ultima8`）

---

## 6. 重要注意事項（踩坑備忘）
1. **切勿直接終止使用者開啟的遊戲視窗**：若編譯遇 `LNK1168`，請提醒使用者先關閉 ScummVM 視窗再連結；編譯前先用 `Get-Process scummvm` 確認。
2. **`No Regret` 的 `ADGF_UNSTABLE` 彈窗**：上游 ScummVM 對 `regret` 標有測試中警告彈窗，因此無人值守腳本僅自動化測試 `remorse` 與 `ultima8`，`regret` 需由使用者點選繼續進入。
3. **嚴禁對 Crusader 主角套用位置補間**：平滑鏡頭必須採 30Hz 同頻更新 + 等角 `(u = x - y, v = x + y, z)` 4/8 對齊。
4. **Windows 打包 `.bat` 必須是純 ASCII + CRLF（`\r\n`）**，且煙霧測試**切勿直接把 `scummvm.exe` 指向 `dist\...\scummvm.ini`**（應使用暫存 scratch ini）。
5. **所有額外加入的功能都必須可在 ScummVM「遊戲選項 → 引擎」自由開關**，且**嚴禁修改原始遊戲資料與存檔二進位格式**（Ultima VIII 100% 不受影響）。
6. **`VsDevCmd.bat` 會覆寫 `VCPKG_ROOT`**：VS 18 內建空的 `VC\vcpkg`，`build_{dev,release}.bat` 已改為實際檢查 `installed_scummvm\x64-windows` 再鎖定 `VCPKG_ROOT`。
