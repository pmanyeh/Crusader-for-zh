# Phase 1 Report — Complete Text Surface Audit & Architecture Decisions

**日期：** 2026-12-01  
**狀態：** **PASS**

---

## 1. 本階段產出

| 檔案 | 說明 |
|---|---|
| `tools/diagnostics/cru_dis.py` | 雙作 CFG Usecode 反組譯與稽核工具（Remorse 402 classes / Regret 479 classes，皆 **`bad_ops = 0`**） |
| `tools/diagnostics/flic_inspect.py` | 雙作 FMV 字幕（`.TXT` / `.IFF`）、無字幕 AVI 音軌與 `FONTS.FLX` 盤點工具 |
| `docs/research/crusader-text-surface-inventory.md` | 完整文字路徑、動態字串、FMV 音軌、字型色碼／尺寸與 Bitmap UI 尺寸座標實測報告 |
| `docs/architecture/ADR-001-translation-identity.md` | 翻譯 ID（`movie` / `computer` / `datalink` / `weapon` / `ui`）、動態 `{num}` 與 DataLink 分段查表定案 |
| `docs/architecture/ADR-002-translation-catalog-format.md` | 雙作 PO 分檔結構、共用 `authority.tsv` 與雙 `.mo`（`remorse_zh_TW.mo` / `regret_zh_TW.mo`）定案 |

---

## 2. 關鍵實證發現（影響後續設計）

1. **終端機採集中式包裝函式 + 大量動態隨機密碼**：
   - Remorse 與 Regret 的 300–400 則終端機訊息幾乎全部經由單一包裝函式（`TEXTFILE::ev 0x20` → `I_readComputer`）輸出，因此 `computer` context 不必依呼叫點細分，直接以全文 + `{num}` 句型即可唯一辨識。
   - 兩作大量終端機訊息以 `I_numToStr` + `str_concat` 動態插入隨機鍵盤密碼（另 Remorse `VMAIL` 插入 9 個擊殺數）。既有 `TranslationCatalog` 的 `{num}` 句型機制可直接無縫支援，保證譯文中的密碼與鍵盤實際密碼 100% 同步。
2. **DataLink 採進度旗標動態組合條列**：
   - `DATALINK` 依玩家當前任務進度動態拼接「標頭 + 未完成目標條目」。改採 `datalink` 分段查表（ADR-001 D3），譯者每條任務目標只需翻譯一次，所有進度組合自動生效。
3. **100% 含語音過場影片皆已有原版字幕檔**：
   - 經清查所有無字幕 AVI（Remorse 27 支、Regret 26 支）：Remorse 有 21 支靜音 MVA + 6 支無台詞音效／標誌動畫；Regret 皆為 Logo、MVA 科技音效或無對白過場（有對白的 `ANIM01`、`ANIM13` 原版皆已附 `.IFF`）。**不需額外補製外掛時間軸字幕。**
   - 發現 Regret 1 筆字幕（`01I:488`）結尾帶 `\r\n`，引擎與抽取工具比對前統一正規化去除尾端換行即可。
4. **字型規格與調色盤色碼完全確認（雙作一致）**：
   - 只需覆蓋 4 個文字字型：**Font 3/4**（FMV 字幕，白字 `#FFFFFF`）、**Font 6**（終端機與 Weasel，綠字 `#00B60C`）、**Font 13**（拾取品名，紅字 `#E70808`）。
   - Font 12（純數字）與 Font 16/17（Credits 維持英文）保留原版點陣字型即可。

---

## 3. Phase 1 Gate 驗收表

| 驗收條件 | 結果 | 證據 |
|---|---|---|
| 雙作 Usecode 全類別反組譯 `bad_ops = 0` | **PASS** | Remorse 402 classes / Regret 479 classes，`cru_dis.py audit` 皆 0 錯誤 |
| 所有文字顯示路徑 100% 盤點完畢 | **PASS** | 見 `docs/research/crusader-text-surface-inventory.md` §1–§5 |
| 無字幕 AVI 音軌清查完成 | **PASS** | `flic_inspect.py` 實測完成，無需外掛字幕 |
| `ADR-001` 與 `ADR-002` 定案 | **PASS** | 已寫入 `docs/architecture/` |

**結論：Phase 1 PASS，進入 STOP Gate，待使用者指示「開始 Phase 2」。**
