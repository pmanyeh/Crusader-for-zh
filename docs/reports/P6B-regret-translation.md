# Phase 6B Report — *Crusader: No Regret* Full Traditional Chinese Localization

**日期：** 2026-12-02  
**狀態：** 翻譯與自動 QA 100% PASS（雙作合計 2,302 / 2,302 條 100% 完成 — Phase 6B Gate）

---

## 1. 翻譯完成度總覽

沿用同一份核定版 [authority.tsv](../../localization/zh_TW/authority.tsv)，已完成 ***Crusader: No Regret*（《鐵血十字軍：絕不後悔》）** 全部 **19 個 PO 檔、1,014 / 1,014 條（100.0%）** 正體中文翻譯；至此，Crusader 雙部曲合計 **44 個 PO 檔、2,302 / 2,302 條（100.0%）** 全數翻譯完畢！

| 分類 | 檔案數 | 條目數 | 完成率 | 涵蓋內容 |
|---|---:|---:|---:|---|
| **`flics/`（FMV 過場字幕）** | 11 | 669 | **100.0%** | 開場與結局動畫（`anim.po`，含 `ANIM01`、`ANIM13`）與 Mission 1–10 全部過場（`m01.po`–`m10.po`，含 Phase 5 修復 IFF 對齊後完整載入之 107 句字幕） |
| **`computer/`（終端機／DataLink／安全系統）** | 6 | 279 | **100.0%** | 全部 LMC 終端機信件、密碼與內部備忘錄（`TEXTFILE` / `TEXTFIL1` / `TEXTFIL2` / `TEXTFIL3`）、22 個完整 DataLink 任務畫面（`DATALINK.po`）、監視器／安全系統／作弊選單（`misc.po`） |
| **`ui/`（介面與武器裝備）** | 2 | 66 | **100.0%** | 全部 51 項武器／彈匣／裝備（`weapons.po`）、主選單／難度／離開確認／`<MORE>`（`ui.po`） |
| **Regret 合計** | **19** | **1,014** | **100.0%** | 含全部 **44 個** `{num}` 動態密碼／任務編號句型 |
| **雙作總計（Remorse + Regret）** | **44** | **2,302** | **100.0%** | **100.0% 完成**（Remorse 1,288 + Regret 1,014） |

---

## 2. 自動化 QA 與編譯驗證結果

| 檢查項目 | 指令／對象 | 結果 |
|---|---|---|
| **結構／語法／佔位符／控制符檢查** | `cru_catalog.py check regret` | **PASS**（1,014 translated, 0 untranslated, 0 fuzzy, **0 error**；18 筆術語提示經逐條複核皆為自然跨句語序、普通名詞或複合詞，屬正確譯文） |
| **雙作合併字型覆蓋率驗證** | `font_coverage.py jf-openhuninn-2.1.ttf localization/zh_TW` | **PASS**（雙作 + 權威檔共使用 1,796 個不重複字元，**0 缺字**） |
| **雙作決定性與冪等性驗證** | `cru_catalog.py update both` | **PASS**（Remorse `unchanged=25, preserved=1288`；Regret `unchanged=19, preserved=1014`） |
| **MO 編譯產出** | `po_compile.py zh_TW localization/zh_TW/regret -o private_test/extra/regret_zh_TW.mo` | **PASS**（1,014 條含 44 句型，141,355 bytes，0 筆略過） |

---

## 3. 翻譯品質與跨作一致性紀錄
- **終端機自然段落重排**：原版 Regret 終端機英文以 19 字元硬補空白換行；譯文已全數去除無意義尾端空白與斷句換行，由引擎高解析 `ComputerGump` 自動依寬度換行，僅於標題、分隔線、段落與署名處保留 `^`，大幅提升 CRT 閱讀舒適度。
- **跨作與未列術語統一**：`Denning` 統一譯為 `丹寧`、`Avatron` 為 `阿瓦特隆機甲`、`Cryotron` 為 `冷凍機甲`、`tram` 為 `軌道車`、`force field` 為 `防護力場`、`Di-Cor / Di-Correallium` 統一譯為 `迪科爾／迪科爾礦`（並同步修正 `authority.tsv` 備註欄說明）。
- **單行字幕精簡度**：全部 669 句 FMV 字幕均嚴格控制在 24 字以內，確保 580px / 16pt 單行清晰顯示；所有 `msgctxt`、`msgid`、`#.` 註解 0 改動。

---

## 4. 下一步（Phase 6B Gate）
完整版 `regret_zh_TW.mo`（1,014 條）已就緒於 `private_test/extra/regret_zh_TW.mo`，雙作完整中文版皆可透過 `private_test/launch-remorse-dev.bat` 與 `private_test/launch-regret-dev.bat` 實機試玩！

確認後，依使用者規劃接下來將進行：
1. **雙作統一「現代操控模式（Modern Controls）」引擎改良**（借鏡 `crusader-no-remorse-decomp` 理念：WASD 八方向移動、滑鼠準星 16 方向瞄準＋左鍵射擊、瞄準相對側移／翻滾、跟隨攝影機、單鍵互動與 DataLink，保留 1995 原版開關）。
2. **Phase 7（回歸驗證、存讀檔矩陣、玩家文件與 Windows/macOS 打包發布）**。
