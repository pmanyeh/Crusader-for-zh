# Phase 6A Report — *Crusader: No Remorse* Full Traditional Chinese Localization

**日期：** 2026-12-01  
**狀態：** 翻譯與自動 QA 100% PASS（待使用者實機試玩驗收 — Phase 6A Gate）

---

## 1. 翻譯完成度總覽

依據核定版 [authority.tsv](../../localization/zh_TW/authority.tsv)，已完成 ***Crusader: No Remorse*（《鐵血十字軍：無怨無悔》）** 全部 **25 個 PO 檔、1,288 / 1,288 條（100.0%）** 正體中文翻譯：

| 分類 | 檔案數 | 條目數 | 完成率 | 涵蓋內容 |
|---|---:|---:|---:|---|
| **`flics/`（FMV 過場字幕）** | 17 | 1,003 | **100.0%** | Mission 1–15 全過場劇情（`m01.po`–`m15.po`）、Weasel 軍火商對白（`weasel.po`）、片頭／新聞／結局動畫（`misc.po`） |
| **`computer/`（終端機／DataLink／VMAIL）** | 6 | 221 | **100.0%** | 全部 WEC 終端機信件與密碼通知（`TEXTFILE` / `TEXTFIL1` / `TEXTFIL2`）、全部 39 條 DataLink 任務目標（`DATALINK.po`，統一採 `• ` 項目符號）、9 佔位符擊殺榜（`VMAIL.po`）、監視器訊息（`misc.po`） |
| **`ui/`（介面與武器裝備）** | 2 | 64 | **100.0%** | 全部 39 項武器／彈匣／爆裂物／裝備（`weapons.po`）、主選單／難度／離開確認／Weasel 商店 UI（`ui.po`） |
| **合計** | **25** | **1,288** | **100.0%** | 含全部 **49 個** `{num}` / `{num1}`–`{num9}` 動態數字句型 |

---

## 2. 自動化 QA 與編譯驗證結果

| 檢查項目 | 指令／對象 | 結果 |
|---|---|---|
| **結構／語法／佔位符／控制符檢查** | `cru_catalog.py check remorse` | **PASS**（1,288 translated, 0 untranslated, 0 fuzzy, **0 error**；7 筆術語提示均經逐條人工複核確認為普通形容詞／跨句語序調整，屬正常譯文） |
| **字型覆蓋率驗證** | `font_coverage.py jf-openhuninn-2.1.ttf localization/zh_TW/remorse` | **PASS**（使用 1,595 個不重複字元，**0 缺字**） |
| **決定性與冪等性驗證** | `cru_catalog.py update remorse` | **PASS**（`created=0, updated=0, unchanged=25, preserved_translations=1288`） |
| **MO 編譯產出** | `po_compile.py zh_TW localization/zh_TW/remorse -o private_test/extra/remorse_zh_TW.mo` | **PASS**（1,288 條含 49 句型，180,759 bytes，0 筆略過） |
| **實機啟動載入檢查** | `startup_check.ps1 -Target remorse` | **PASS**（`[U8-L10N] remorse_zh_TW.mo: 1288 entries loaded, 0 skipped, language "zh_TW"`） |

---

## 3. 翻譯風格與一致性紀錄
- **語氣分層**：WEC 內部信件與公告採官僚壓迫與黑色幽默語氣；反抗軍簡報與 DataLink 採緊湊軍令風格；Weasel 軍火商（`weasel.po`）採機靈、帶點痞氣的黑市軍火販口吻；彩蛋郵件（如 `Dr. Soose`、`The Tale of Rancid`、`The Asylum BBS` ASCII 藝術）完整保留原味與韻腳。
- **跨幕連貫性**：所有 FMV 字幕均跨影格整段順句後再分句，單行字數嚴格控制在 30 字以內，確保 580px / 16pt 單行清晰顯示不換行擠壓。
- **無損來源保證**：`git diff` 確認全 25 檔僅修改 `msgstr`，所有 `msgctxt`、`msgid`、`#.` 註解與標頭 100% 保持原貌。

---

## 4. Phase 6A Gate — 請使用者實機試玩驗收
完整版 `remorse_zh_TW.mo`（1,288 條）已就緒於 `private_test/extra/remorse_zh_TW.mo`，請透過 `private_test/launch-remorse-dev.bat` 實際體驗開場動畫字幕、DataLink、任務終端機、武器拾取、選單與 Weasel 商店；確認滿意或提出任何潤飾意見後，我們即可進入 **Phase 6B（《鐵血十字軍：絕不後悔》全劇本翻譯）**。
