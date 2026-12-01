# Phase 2 Report — Crusader Localization Support & CJK Font Foundation

**日期：** 2026-12-01  
**狀態：** **PASS**

---

## 1. 引擎修改內容（`scummvm-src` 分支 `crusader-zh-tw-dev`）

1. **合入上游修正**：cherry-pick `a60993f5ee`（`ULTIMA8: Remove collideMove when leaving fast area`，Fixes #16036）。
2. **開放 Crusader 本地化與 HD 文字層**（`ultima8.cpp`、`detection_tables.h`）：
   - `Ultima8Engine::applyGameSettings()` 開放英文版 `GAME_REMORSE` 與 `GAME_REGRET` 啟用 `Localization`。
   - `Ultima8Engine::getHDTextSize()` 開放 `GAME_IS_CRUSADER` 支援高解析文字層。
   - `GUI_OPTIONS_REMORSE` / `GUI_OPTIONS_REGRET` 新增 `GAMEOPTION_LOCALIZATION` 與 `GAMEOPTION_HD_TEXT` 勾選框。
3. **擴充 `TranslationCatalog` 與 `Localization`**（`translation_catalog.{h,cpp}`、`localization.{h,cpp}`）：
   - 支援 `movie <FLIC>:<FRAME>`、`computer`、`datalink`、`weapon` 等 Crusader context，以及 `{num1}`–`{num99}` 多數字佔位符（供 `VMAIL` 9 項擊殺數使用）；開放 `computer`、`datalink`、`ui` 進行句型比對。
   - 預設 `.mo` 檔名依遊戲自動選擇：`remorse_<lang>.mo`、`regret_<lang>.mo`、`u8_<lang>.mo`（與 U8 完全相容）。
   - 新增 `translateMovie()`（自動正規化尾端 `\r\n`）、`translateComputer()`（先查 `computer` 精準／句型，未命中再依 DataLink 標頭分段查 `datalink`）與 `translateWeapon()`。
4. **Crusader CJK 字型覆蓋**（`game_data.{h,cpp}`）：
   - 新增 `GameData::setupCrusaderCJKOverrides()`，依使用者指定預設採用 **`jf-openhuninn-2.1.ttf`**（預設開啟反鋸齒），覆蓋 Phase 1 確認的 4 個文字字型（並同步支援 HD 文字層）：
     - Font 3 / 4（FMV 字幕）：預設 `16px`（`font_cjk_subtitle_size`）、白字 `#FFFFFF`、黑邊 `1`
     - Font 6（終端機 / Weasel 商店）：預設 `11px`（`font_cjk_computer_size`）、終端機綠 `#20E030`、無邊框
     - Font 13（拾取物品橫幅）：預設 `12px`（`font_cjk_pickup_size`）、亮紅 `#FF3030`、黑邊 `1`
   - 任一字型載入失敗立即回滾並回傳 `false`，自動停用中文化退回英文。
   - U8 的 `setupCJKOverrides()` 路徑維持 100% 不變。
5. **測試環境與繁體中文 ScummVM GUI**：
   - `private_test\extra\` 放入 `D:\git\Fonts\jf-openhuninn-2.1.ttf`、`ultima8.dat` 與最小驗證用 `remorse_zh_TW.mo` / `regret_zh_TW.mo`（各 5 條測試鍵）。
   - 建立 `private_test\scummvm-dev.ini`、`launch-remorse-dev.bat`、`launch-regret-dev.bat`，加上 `--themepath=scummvm-src\gui\themes` 與 `gui_language=zh_Hant`，徹底解決 P0 看到的 `OK`/`Cancel` 空白按鈕問題。

---

## 2. Phase 2 Gate 自動化驗證結果（`tools/automation/startup_check.ps1`）

| # | 測試情境 | 關鍵 Log 證據 | 結果 |
|---|---|---|---|
| 1 | Remorse `zh_TW` 啟用 + `jf-openhuninn-2.1.ttf` | `[U8-L10N] remorse_zh_TW.mo: 5 entries loaded, 0 skipped, language "zh_TW"`；`localization zh_TW active, 5 entries from remorse_zh_TW.mo` | **PASS** |
| 2 | Remorse 關閉中文化（`localization_zh_tw=false`） | 無 `[U8-L10N]` 載入與字型覆蓋，純英文啟動 | **PASS** |
| 3 | Remorse 缺字型（`NO_SUCH_FONT.ttf`） | `failed to setup Crusader CJK font NO_SUCH_FONT.ttf for font 3` → `CJK font could not be loaded, localization disabled` | **PASS** |
| 4 | Remorse 缺翻譯檔（`NO_SUCH.mo`） | `translation catalog NO_SUCH.mo not found, showing English text` | **PASS** |
| 5 | **Ultima VIII 回歸驗證** | `[U8-L10N] u8_zh_TW.mo: 6986 entries loaded, 0 skipped`；`localization zh_TW active` | **PASS** |

---

## 3. 可選使用者確認

若您想先看 ScummVM 繁體中文介面與新增的遊戲選項勾選框，可執行 `private_test\launch-remorse-dev.bat launcher`（點選 Crusader → 編輯遊戲 → 遊戲分頁即可看到「繁體中文」與「高解析中文字」勾選框，且對話框按鈕已恢復正常正體中文）。  
*（註：遊戲內實際文字掛點將於 Phase 3 接上，目前畫面仍顯示英文原文。）*

**結論：Phase 2 PASS，進入 STOP Gate，待使用者指示「開始 Phase 3」。**
