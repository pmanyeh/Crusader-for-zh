# Phase 7 Report — 跨語系回歸驗證、授權文件與三平台發布封裝

**階段狀態：** **PASS（Windows Release x64 封裝與全 13 項自動化回歸門檻通過；Linux / macOS 打包腳本與 GitHub Actions CI 工作流已就緒）**  
**日期：** 2026-12-06  
**引擎分支與提交：** `pmanyeh/scummvm` (`crusader-zh-tw-dev`) @ `c4f6609adb`（前版基準 `1737a40055` + v4.1 / v4.2 實機修正）  
**建置環境（本機 Windows）：** Visual Studio 18 Community (MSVC 19.51 / VC145 CRT)、vcpkg (`D:\git\vcpkg\installed_scummvm`，36 套件)、ScummVM `2026.3.1git` (SDL 2.32.10, FreeType2, FriBiDi, FluidSynth, OpenGL with shaders)

---

## 1. 自動化回歸驗證矩陣（`tools/validate/run_p7_matrix.ps1 -BuildType Release`）

全部 **13 / 13** 項門檻於 Release x64 建置上一次通過（0 失敗）：

| # | 驗證項目 | 結果 | 實測證據 |
|---|---|:-:|---|
| 1 | **PO 目錄檢查與完成度** | **PASS** | `cru_catalog.py check both` 0 錯誤；雙作合計 **2,302 / 2,302（100.0%）**（Remorse 1,288 / Regret 1,014） |
| 2 | **CJK 字型覆蓋率** | **PASS** | `jf-openhuninn-2.1.ttf`（11,988 glyphs）：雙作使用 1,795 種獨立字元，**0 缺字** |
| 3 | **存檔 0 CJK 不變量** | **PASS** | `save_text_check.py` 檢查 **48 筆實戰存檔**（Remorse 46 筆 + Regret 2 筆），所有引擎區段（`GAME`～`APP`）**0 筆 CJK 字串** |
| 4 | **偵測 *No Remorse*** | **PASS** | `--detect` 識別 `ultima:remorse`（`USECODE/EUSECODE.FLX` 556,613 B，前 5000B MD5 `0a0f64507adc4f280129c735ee9cad42`） |
| 5 | **偵測 *No Regret*** | **PASS** | `--detect` 識別 `ultima:regret`（`USECODE/EUSECODE.FLX` 481,652 B，前 5000B MD5 `1bb360156b7240a1f05eb9bda01c54db`） |
| 6 | **偵測 *Ultima VIII*** | **PASS** | `--detect` 識別 `ultima:ultima8`（*Ultima VIII: Pagan Gold Edition*） |
| 7 | **啟動 *No Remorse*（繁中模式）** | **PASS** | 載入 `remorse_zh_TW.mo`（`1288 entries loaded, 0 skipped`），HD 文字層與寬螢幕啟動成功 |
| 8 | **啟動 *No Remorse*（英文切換）** | **PASS** | `localization_zh_tw=false` 時不載入 `.mo`，完整走原版英文流程 |
| 9 | **Fail-Open：缺少 CJK 字型** | **PASS** | 記錄 `WARNING: Failed to open TTF: jf-openhuninn-2.1.ttf!`，安全退回英文、不當機 |
| 10 | **Fail-Open：損毀的 `.mo` 檔** | **PASS** | 記錄 `WARNING: [U8-L10N] translation catalog remorse_zh_TW.mo is invalid, showing English text!`，安全退回英文、不當機 |
| 11 | **ZH → EN 存檔互通載入** | **PASS** | 以 `skip_intro=true --save-slot=1` 在英文模式載入繁中實戰存檔 `remorse.001`（引擎二次 Reset `resets=2`，無載入錯誤） |
| 12 | **ZH → ZH 存檔載入** | **PASS** | 同槽位 `remorse.001` 於繁中模式載入成功（`resets=2`，`1288 entries loaded`） |
| 13 | ***Ultima VIII* 零回歸啟動** | **PASS** | `ultima8` 正常初始化至 `-- Game Initialized --`，未受 Crusader 改動影響 |

---

## 2. Windows Release x64 可攜發布包封裝與稽核

封裝腳本：`tools/package/make_package.ps1 -Version "v1.0.0" -SmokeTest`

- **產出檔案**：`dist/Crusader-ZH-TW-v1.0.0-Win64.zip`
- **檔案大小**：`93,246,603` bytes（**88.93 MB**）
- **SHA-256**：`FF103134BBAB7826B17763B54D1FF445649973A4093424F8B622FA8BFE068882`

### 發布包稽核清單（全數 PASS）
- **原版遊戲檔零收錄**：`games/remorse/` 與 `games/regret/` 僅含指引檔 `PUT_*_GAME_FILES_HERE.txt`，並隨附 `tools/prepare_gog_data.py` 供玩家唯讀解包 GOG `GAME.GOG`。
- **完整相依 DLL**：含全部第三方 DLL（SDL2、SDL2_net、FreeType、FriBiDi、FluidSynth、FLAC、Ogg/Vorbis、libpng、jpeg62、zlib、bzip2、brotli、libcurl）與 MSVC VC145 CRT 執行期 DLL（`vcruntime140*.dll`、`msvcp140*.dll`）。
- **中文資產與介面**：最新編譯之 `remorse_zh_TW.mo`（180,759 B）、`regret_zh_TW.mo`（141,355 B）、`jf-openhuninn-2.1.ttf`、`jf-openhuninn-OFL.txt`、`ultima8.dat` 與 ScummVM 繁中介面主題包（`themes/`）。
- **純 ASCII + CRLF 啟動檔**：`Launch-ScummVM.bat`、`Launch-NoRemorse.bat`、`Launch-NoRegret.bat` 經位元組檢查確認 `nonAscii = 0`、`bareLf = 0`。
- **乾淨設定檔**：`scummvm.ini` 採掌機安全預設（`fullscreen=false`、`window_maximized=true`、`vsync=true`、`gfx_mode=opengl`），煙霧測試改用系統暫存 scratch ini，確認 `dist/.../scummvm.ini` 零開發機解析度或絕對路徑汙染。
- **完整授權與文件**：含 `LICENSES.md`、`COPYING.txt`、`AUTHORS-ScummVM.txt`、`COPYRIGHT-ScummVM.txt`、`LICENSES/`（13 份第三方授權）、`CHANGELOG.md`、`TRANSLATION_CREDITS.md`、`README_安裝與使用說明.txt`。

---

## 3. Linux / macOS 跨平台建置與封裝基礎建設

| 平台 | 封裝腳本 / CI 工作流 | 產出格式 | 狀態 |
|---|---|---|---|
| **Windows x64** | `tools/package/make_package.ps1` | `Crusader-ZH-TW-<ver>-Win64.zip` | **本機已建置並煙霧實測 PASS** |
| **Linux x86_64** | `tools/package/make_linux_package.sh`<br>`.github/workflows/build-packages.yml` (`build-linux-x86_64`) | `Crusader-ZH-TW-<ver>-Linux-x86_64.tar.gz` | **腳本與 CI 工作流就緒**（本機 WSL2 Ubuntu 26.04 尚未安裝 `build-essential`/`libsdl2-dev` 等編譯套件，待推送觸發 GitHub Actions 或於 WSL2 安裝依賴後執行 `--build`） |
| **macOS (arm64 / x86_64)** | `tools/package/make_macos_bundle.sh`<br>`.github/workflows/build-packages.yml` (`build-macos`) | `Crusader-ZH-TW-<ver>-macOS-<arch>.zip`（內含 `Crusader-ZH-TW.app` + `dylibbundler` + ad-hoc codesign） | **腳本與 CI 工作流就緒**（推送至 GitHub 後可於 Actions 頁面手動觸發 `workflow_dispatch` 或推送 `v*` tag 自動產出雙架構 Artifact） |

> 註：依專案 Git 推送規則，本階段僅完成本地建置與腳本驗證，尚未自動 push 至個人遠端；待使用者確認並要求推送後，即可立即在 GitHub Actions 產出 Linux x86_64 與 macOS arm64 / x86_64 發布包。

---

## 4. 使用者實機最後確認項目（建議）
1. **《十字軍：絕不後悔》（No Regret）實機檢驗**：因上游標記 `ADGF_UNSTABLE` 啟動彈窗無法無人值守跳過，請執行 `private_test\launch-regret-dev.bat`（或直接測試 `dist\Crusader-ZH-TW-v1.0.0-Win64\Launch-NoRegret.bat`）確認高解析模式、冰凍槍碎裂機制、DataLink、過場字幕與存讀檔。
2. **觸發 Linux / macOS 雲端打包**：核可推送本專案 `main` 後，於 GitHub Actions 執行 **Build Portable Packages (Linux & macOS)** 工作流，即可下載 Linux `.tar.gz` 與 macOS Apple Silicon / Intel `.zip` 交付夥伴測試。
