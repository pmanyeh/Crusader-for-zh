# Phase 4 Report — Extraction/Compile Toolchain & Shared Authority Glossary

**日期：** 2026-12-01  
**狀態：** Toolchain PASS / `authority.tsv` 待使用者審核定案（Phase 4 Gate）

---

## 1. 建立之工具鏈（零第三方依賴，純 Python 3 標準庫）

| 工具 | 路徑 | 職責 |
|---|---|---|
| **抽取器** | [tools/extract/cru_extract.py](../../tools/extract/cru_extract.py) | 唯讀決定性抽取雙作全部 FMV 字幕（`.TXT` / `.IFF`）、Usecode 終端機／VMAIL／DataLink（CFG + 基本區塊符號求值重建全部 `{num}` / `{num1}`–`{num9}` 句型）、`remorseweapons.ini` / `regretweapons.ini` 與引擎／Phase 5 UI 文字 |
| **目錄管理工具** | [tools/catalog/cru_catalog.py](../../tools/catalog/cru_catalog.py) | `update`（無損合併既有譯文與註解、移除項轉 `#~` obsolete）、`check`（語法／context／重複／`{num*}`／`^` `*` 控制符／`authority.tsv` 術語一致／字幕長度建議）、`stats`（分檔進度） |
| **MO 編譯器** | [tools/catalog/po_compile.py](../../tools/catalog/po_compile.py) | 驗證並將各作 PO 目錄編譯為 ScummVM `TranslationCatalog` 讀取之 `remorse_zh_TW.mo` / `regret_zh_TW.mo` |
| **進度總覽** | [tools/catalog/progress.py](../../tools/catalog/progress.py) | 雙作與分類進度摘要表 |
| **字型覆蓋檢查** | [tools/validate/font_coverage.py](../../tools/validate/font_coverage.py) | 直接解析 TrueType/OpenType `cmap`（format 4 & 12）檢查所有譯文與權威檔字元是否 100% 存在於目標字型 |

---

## 2. 初始完整 PO 抽取統計

| 遊戲 | PO 檔數 | `movie` | `computer` | `datalink` | `weapon` | `ui` | **合計** | `{num*}` 句型數 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ***Crusader: No Remorse*** | 25 | 1,003 | 182 | 39 | 39 | 25 | **1,288** | 49（含 `VMAIL` 9 佔位符） |
| ***Crusader: No Regret*** | 19 | 669 | 279 | —（22 完整畫面併入 `computer`） | 51 | 15 | **1,014** | 44 |
| **雙作合計** | **44** | **1,672** | **461** | **39** | **90** | **40** | **2,302** | **93** |

### 重大技術發現（供 Phase 5 修補）
- **上游 ScummVM `MovieGump::loadIFFSubs` 偶數位元組對齊缺陷**：抽取 Regret `FLICS/*.IFF` 時發現標準 IFF 格式對奇數長度 chunk（如 `01B.IFF`、`01E.IFF`、`01G.IFF`、`01H.IFF`、`02A.IFF` 等的 `FREN` 區塊）會補 1 byte `\x00` 對齊；原版 ScummVM `movie_gump.cpp:385` 的 `rs->skip(lang_len)` 漏補 `lang_len & 1`，導致約 107 句 Regret 過場字幕在原引擎中無法載入 `ENGL` 區塊。`cru_extract.py` 已正確對齊取出全部 669 句，並將於 **Phase 5** 一併修正 `movie_gump.cpp`！
- **Regret `DATALINK` 結構確認**：Regret 的 `DATALINK` 共 22 個分支皆為靜態完整畫面（無 Remorse 的動態多項組合），全數以完整畫面收入 `regret/computer/DATALINK.po`（`msgctxt "computer"`），翻譯時可整段順暢語意重組且零拆段邊界問題。

---

## 3. 雙作共用權威術語檔（待使用者審核定案）

已建立 [localization/zh_TW/authority.tsv](../../localization/zh_TW/authority.tsv)（共 **152 條**專有名詞與系統術語，全部依實際遊戲腳本與官方武器設定考證）：
- 遊戲標題（2）、勢力與核心身分（12）、關鍵人物（35）、地點與設施（15）、敵軍與機甲類型（11）
- 全部 16 種槍械與能量武器（已逐一查證實機分類，例如 `BA-40`/`BA-41` 為手槍、`AR-7` 為火箭發射器、`BK-16`/`LNR-81`/`XP-5` 為 Regret 結晶／液化／微波武器）、7 種彈匣、28 種爆裂物／電池／護盾／道具
- 關鍵科幻系統名詞（18）與 Phase 5 圖片介面／難度名稱（18）

---

## 4. 自動化驗證結果

| 驗證項目 | 指令 | 結果 |
|---|---|---|
| 抽取決定性與冪等性 | 連跑兩次 `cru_catalog.py update both` | **PASS**（第 2 次 `created=0, updated=0, unchanged=44`） |
| 譯文與註解無損保留 | 寫入測試譯文與 `#` 註解後重跑 `update` | **PASS**（譯文與註解 100% 保留） |
| 結構與佔位符檢查 | `cru_catalog.py check both` + 錯誤佔位符單元測試 | **PASS**（0 error, 0 warning；錯誤佔位符可正確攔截、合法調換順序 `{num2} {num1}` 放行） |
| MO 編譯驗證 | `po_compile.py` 測試編譯雙作 | **PASS**（25 檔 + 19 檔皆 0 error） |
| 字型覆蓋率驗證 | `font_coverage.py jf-openhuninn-2.1.ttf localization/zh_TW` | **PASS**（11,988 glyphs；權威檔 343 不重複字元，**0 缺字**） |

---

## 5. Phase 4 Gate — 請使用者審核
請檢視 [localization/zh_TW/authority.tsv](../../localization/zh_TW/authority.tsv) 並確認核心譯名（或提出修改意見），定案後我們即可將核定項目改為 `approved`，並推進至 **Phase 5（圖片型介面覆蓋與 Regret IFF/QuitGump 修正）**。
