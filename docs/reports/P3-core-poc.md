# Phase 3 Report — Dual-Game Core Localization POC

**日期：** 2026-12-01  
**狀態：** PASS（使用者實機驗證通過，核心中文化架構完成實證）  
**引擎提交：** `scummvm-src` (`crusader-zh-tw-dev`) @ `c05b828274`

---

## 1. 實作項目

### 1.1 四大核心顯示掛點
1. **`MovieGump`**（[movie_gump.h](../../scummvm-src/engines/ultima/ultima8/gumps/movie_gump.h)、[movie_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/movie_gump.cpp)）：
   - 記錄實際解析後的正規化影片識別碼 `_movieId`（如 `01A`、`ANIM01`），於字幕 cue 觸發時以 `Localization::translateMovie(_movieId, frame, rawSub)` 查表。
   - 中文化啟用時移除原版點陣黑字專用的 `setBlendColour(0xFFFFFFFF)`，避免 `FadedBlit` 破壞抗鋸齒與邊框。
   - 修正字幕黑底框頂端座標（`y + textdims.top - 3`）並略過空白清除 cue 的黑框繪製。
2. **`ComputerGump`**（[computer_gump.h](../../scummvm-src/engines/ultima/ultima8/gumps/computer_gump.h)、[computer_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/computer_gump.cpp)）：
   - 於 `I_readComputer` 透過 `Localization::translateComputer` 查表（支援 `computer` 精準／`{num}` 句型與 `datalink` 分段查表）。
   - 加入 UTF-8 實際寬度斷行（關閉 `u8specials` 避免 `%`/`~` 誤判）、UTF-8 codepoint 逐字打字機推進、`<MORE>` UI 翻譯與 `PaintComposited` 高解析文字繪製。
   - 改於 `PaintThis` 直接繪製 CRT 上下底圖並宣告 `coversHighResText()`，解決原本子 Gump（`topGump`/`botGump`）在 `saveHDOcclusion` 之後繪製導致 HD 綠字被黑底覆蓋的問題。
   - 調整左邊距 `TEXT_XOFF = 44`、`COMPUTER_TEXT_WIDTH = 164` 以留出舒適內距。
3. **`CruPickupGump` / `CruPickupAreaGump`**（[cru_pickup_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/cru_pickup_gump.cpp)、[cru_pickup_area_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/cru_pickup_area_gump.cpp)）：
   - 透過 `Localization::translateWeapon(_itemName)` 翻譯武器與裝備名稱，保留原英文於 `_itemName` 並呼叫 `setSaveText(_itemName)` 確保存檔零污染。
   - 動態擴張半透明底板 tile 數量並放寬 `CruPickupAreaGump` 容器寬度至 `360`，修正 `textY = (bgframe->_height - gameH) / 2` 垂直置中。
4. **`WeaselGump`**（[weasel_gump.cpp](../../scummvm-src/engines/ultima/ultima8/gumps/weasel_gump.cpp)）：
   - 翻譯商店確認問句、`Credits:{num}` / `Cost:{num}` / `Purchased:{num}` / `Owned:{num}` 與武器品名，並依 UTF-8 字高調整列距。

### 1.2 實機驗證過程中發現與修復之問題
1. **片頭字幕描邊膨脹與 150% DPI 未觸發 HD 文字層**：
   - `GameData::setupCrusaderCJKOverrides` 將深底字型（Font 3、4、6、13）之 `border` 改為 `0`。
   - [ultima8.cpp](../../scummvm-src/engines/ultima/ultima8/ultima8.cpp) 放寬 Crusader 的 `getHDTextSize` 門檻為 `w <= width || h <= height`（U8 維持原 `width * 2` 零改動），確保 1280×960 @ 150% Windows DPI 正常啟用 HD 文字層。
2. **DataLink 分段無限迴圈**：
   - 修正 [localization.cpp](../../scummvm-src/engines/ultima/ultima8/misc/localization.cpp) 的 `translateComputer()` 分隔符推進邏輯（每次以 `strncmp` 檢查並推進 `dlen`），根除 `I → U` 當機。
3. **CRT 終端機文字被子 Gump 遮蔽**：
   - `ComputerGump` 改於 `PaintThis` 繪製 CRT 外框，使 `saveHDOcclusion` 於底圖繪製完成後擷取。
4. **拾取橫幅文字垂直偏低**：
   - `TextWidget` 已於 `_dims.top = -baseline` 與 `GumpToParent` 自動抵銷基準線偏移，移除 `CruPickupGump` 與 `WeaselGump` 多餘的 `+ baseline` 偏移後精準置中。

---

## 2. 驗證結果

| 項目 | 測試對象 | 結果 | 證據 |
|---|---|---|---|
| FMV 片頭字幕 | Remorse `01A` / Regret `ANIM01` | **PASS** | 使用者實機確認字跡清晰、居中、無模糊外框 |
| DataLink 任務清單 | Remorse / Regret（`I` → `U`） | **PASS** | 綠字清晰換行、無當機；log 確認 `datalink HIT` |
| 電腦終端機 | Remorse Mission 1 終端機 | **PASS** | 打字機逐字顯示正常 |
| 道具拾取橫幅 | Remorse / Regret（`G`） | **PASS** | log 確認 `weapon HIT`；修正置中後使用者確認 OK |
| 存檔零中文污染 | `remorse.000`、`regret.001`、`regret.002` | **PASS** | `tools/validate/save_text_check.py` 解析全部 11 個 `8UMV` 引擎區段，0 筆 CJK |

---

## 3. 新增驗證工具
- [tools/validate/save_text_check.py](../../tools/validate/save_text_check.py)：解壓並解析 ScummVM `8UMV` 全部 11 個引擎存檔區段，獨立分離結尾 `SVMCR` GUI 標籤中繼資料，驗證引擎狀態零 CJK 污染。

---

## 4. 下一步
進入 **Phase 4**：建立完整抽取／編譯／檢查工具鏈（`cru_extract.py`、`cru_catalog.py`、`po_compile.py`、`progress.py`、`font_coverage.py`），產出雙作初始 PO 檔與雙作共用權威術語檔 `localization/zh_TW/authority.tsv` 供使用者審核定案。
