# Phase 5 Report — Bitmap UI Chinese Overlays & Regret Engine Fixes

**日期：** 2026-12-01  
**狀態：** PASS（使用者雙作實機驗證通過）  
**引擎提交：** `scummvm-src` (`crusader-zh-tw-dev`) @ `8316cc8808`

---

## 1. 實作項目（不修改任何 `GUMPS.FLX` 原始檔）

### 1.1 專屬高解析 UI 字型槽
- [font_manager.h](../../scummvm-src/engines/ultima/ultima8/gfx/fonts/font_manager.h) / [game_data.cpp](../../scummvm-src/engines/ultima/ultima8/games/game_data.cpp)：於 `setupCrusaderCJKOverrides()` 新增 4 個介面字型槽（皆採用 `jf-openhuninn-2.1.ttf` 並支援 HD 文字層）：
  - `CRU_MENU_FONT` (73)：`18pt` 霓虹綠 `#30F040`（`CruMenuGump`、`DifficultyGump`）
  - `CRU_UI_GREEN_FONT` (74)：`14pt` 霓虹綠 `#30F040`（Remorse `QuitGump`）
  - `CRU_UI_WHITE_FONT` (75)：`13pt` 純白 `#FFFFFF`（Regret `QuitGump` 紅底螢幕）
  - `CRU_WEASEL_BTN_FONT` (76)：`15pt` 深炭黑 `#141414`（Weasel 淺金屬按鈕）

### 1.2 四大圖片型介面中文覆蓋
1. **主選單 `CruMenuGump`**（[cru_menu_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/cru_menu_gump.cpp)）：
   - 保留原版十字軍／月球背景美術；中文化啟用時以 `CruMenuPlateButton`（暗黑科幻底板 + 綠框懸停高亮，呼叫 `assignObjId()` 確保滑鼠追蹤正常）顯示 `開始新遊戲`／`讀取進度`／`儲存進度`／`系統設定`／`製作人員`／`離開遊戲`，並對底部邊界留邊。
2. **難度選單 `DifficultyGump`**（[difficulty_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/difficulty_gump.cpp)）：
   - 依實測 `GUMPS.FLX` shape 73–77 確認原文為 `DIFFICULTY LEVEL` 與 `MAMA'S BOY` / `WEEKEND WARRIOR` / `LOOSE CANNON` / `NO REMORSE`（`NO REGRET`）。
   - 標題改為居中 `選擇難度`；4 條難度橫幅保留原版十字軍徽章美術與選取外框，中央以暗色條覆蓋英文並顯示繁中難度名稱；於 `InitGump` 結尾補上 `setRelativePosition(CENTER)`，徹底修正 ScummVM 開啟高解析模式（如 `1024×768`）時難度選單偏左上角的問題。
3. **離開確認視窗 `QuitGump`**（[quit_gump.h](../../scummvm-src/engines/ultima/ultima8/gumps/quit_gump.h)、[quit_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/quit_gump.cpp)）：
   - 保留原版外框（Remorse 紅邊黑底、Regret 金屬螢幕框與右側紅燈），覆蓋內文為 `確定要離開遊戲嗎？` 與 `是`／`否` 按鈕；一併修正上游 ScummVM 中 Regret 原版英文 `YES`/`NO` 按鈕座標偏移 TODO。U8 路徑維持零改動。
4. **Weasel 軍火商按鈕 `WeaselGump`**（[weasel_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/weasel_gump.cpp)）：
   - 以 `CruWeaselLabelButton` 保留原版 3D 金屬膠囊按鈕與按下動畫，僅覆蓋中央英文字顯示 `購買`／`彈藥`／`武器`／`離開`／`是`／`否`（左右箭頭維持原圖）。

### 1.3 上游引擎缺陷修復
- **`MovieGump::loadIFFSubs` 2-byte 對齊修復**（[movie_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/movie_gump.cpp#L368-L393)）：對奇數長度 IFF chunk 補齊 1 byte 偶數對齊，修復《絕不後悔》107 句過場字幕原版漏載問題。

---

## 2. 驗證與 PO 同步結果
- [authority.tsv](../../localization/zh_TW/authority.tsv)：全部 165 條術語由使用者核定為 `approved`（另 2 條 `WEC`/`LMC` 為 `keep`）。
- 雙作 `ui/ui.po` 與 `ui/weapons.po` 全數依核定權威檔填入（Remorse 64 條、Regret 66 條）。
- `cru_catalog.py check both --strict-terms`：**0 error / 0 warning**（同步強化最長詞優先與 UI/道具上下文隔離，成功攔截並修正 `CREDITS` 歧義）。
- `font_coverage.py jf-openhuninn-2.1.ttf localization/zh_TW`：364 不重複字元，**0 缺字**。
- 使用者實機確認雙作主選單、難度選單（含高解析置中）、離開確認與點擊／懸停高亮全部 PASS。

---

## 3. 下一步
進入 **Phase 6A**：依核定版 `authority.tsv` 完成 ***Crusader: No Remorse*（《鐵血十字軍：無怨無悔》）** 全部 1,224 條剩餘劇本翻譯（終端機／DataLink／VMAIL 221 條 + FMV 字幕 1,003 條）、自動 QA 與字型覆蓋檢查，編譯完整 `remorse_zh_TW.mo` 供使用者實機試玩驗收。
