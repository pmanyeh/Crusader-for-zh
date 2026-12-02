# Crusader Series Traditional Chinese Localization — Master Plan

## ScummVM Ultima8 Engine / Traditional Chinese Localization

**文件狀態：** Master Plan v1.0（2026-12-01；規劃階段，依本地實測數據與 U8 既有架構擬定）  
**目標遊戲：**
- *Crusader: No Remorse*（暫定譯名：《鐵血十字軍：無怨無悔》；官方譯名：《十字軍：義無反顧》）
- *Crusader: No Regret*（暫定譯名：《鐵血十字軍：絕不後悔》；官方譯名：《十字軍：絕不後悔》）  
**主要 Runtime：** ScummVM — Ultima8 Engine（延續 `pmanyeh/scummvm`，分支 `crusader-zh-tw-dev`，設計上相容 Ultima VIII 以便未來合併回共用引擎）  
**目標語言：** Traditional Chinese (`zh_TW`)  
**基礎遊戲資料：**
- GOG *Crusader: No Remorse* V1.21（`D:\MyGames\Gog Galaxy\games\Crusader No Remorse`）
- GOG *Crusader: No Regret* V1.06（`D:\MyGames\Gog Galaxy\games\Crusader No Regret`）  
**工作環境：** Windows 11 / Visual Studio 2026 (`VS18`) / vcpkg (`D:\vcpkg\installed_scummvm\`) / Python 3  
**參考前作：** `D:\git\Ultima 8 for ZH`（已達 v1.0.3、Phase 0–20 PASS）  
**開發原則：** Evidence-First / Minimal Patch / Phase Gate / STOP after each Phase

---

# Revision Log

## v1.0 — 2026-12-01（初版規劃）

- 完成本地 GOG 雙作資產與 `GAME.GOG` ISO 實測掃描、CFG Usecode 反組譯（`bad_ops = 0`）、ScummVM `ultima8` 原始碼盤點與外部參考專案調查。
- 確認 4 項核心決策（使用者拍板）：
  1. **引擎分支策略**：從 `pmanyeh/scummvm`（`ultima8-zh-tw-dev`）開新分支 `crusader-zh-tw-dev`，設計上完全相容 Ultima VIII，完成後可合併回共用引擎。
  2. **雙作推進節奏**：引擎架構、翻譯 ID、工具鏈與術語權威檔一次支援兩作；實機驗證與正式大量翻譯先完成 **No Remorse**，再接續完成 **No Regret**。
  3. **圖片型介面與 Credits 範圍**：主選單、難度選單、離開確認、Weasel 軍火商按鈕以程式覆蓋中文（同 U8 風格）；底部 HUD 框標題（`WEAPON` / `AMMO` / `INVENTORY` / `HEALTH` / `ENERGY`）與製作人員名單（Credits）維持英文。
  4. **譯名風格**：以台灣老玩家慣用譯名為主，細部於 Phase 4 權威檔 `authority.tsv` 逐條審核定案。

## v1.1 — 2026-12-01（Phase 0 PASS）

- 依據：[docs/reports/P0-baseline.md](docs/reports/P0-baseline.md)
- 建立 `scummvm-src` worktree（`crusader-zh-tw-dev` @ `e3556dfa57`），確認 `upstream/master` 無新增 No Regret 提交，僅 1 筆通用 `ultima8` 修正 `a60993f5ee` 待 P2 評估合入。
- `tools/setup/prepare_gog_data.py` 驗證 Remorse V1.21 與 Regret V1.06 雙作解包與 5000B MD5 皆 PASS；`build_dev.bat` 編譯成功且三作（Remorse / Regret / U8）`--detect` 與雙作實機啟動、存檔皆 PASS。

## v1.2 — 2026-12-01（Phase 1 PASS）

- 依據：[docs/reports/P1-text-surface-audit.md](docs/reports/P1-text-surface-audit.md)、[crusader-text-surface-inventory.md](docs/research/crusader-text-surface-inventory.md)、[ADR-001](docs/architecture/ADR-001-translation-identity.md)、[ADR-002](docs/architecture/ADR-002-translation-catalog-format.md)
- **§4 修訂**：實證雙作終端機幾乎全經由 `TEXTFILE::ev 0x20` 單一呼叫點輸出且含隨機密碼 `{num}` 動態串接，故 `computer` 改採共用 context + 全文／`{num}` 句型匹配；`DATALINK` 改採 `datalink` 分段查表。
- 清查所有無字幕 AVI（Remorse 27 支、Regret 26 支）確認皆無英語對白，不需補製外掛字幕。
- 確認 Crusader 僅需覆蓋 Font 3、4、6、13 四個字型（Font 12 與 16/17 維持原版）。

## v1.3 — 2026-12-01（Phase 2 PASS）

- 依據：[docs/reports/P2-localization-cjk-foundation.md](docs/reports/P2-localization-cjk-foundation.md)
- 合入上游 `a60993f5ee`；於 `crusader-zh-tw-dev` 開放 Remorse / Regret 本地化與 HD 文字層，擴充 `TranslationCatalog`（`movie`、`computer`、`datalink`、`weapon`、`{num1}`–`{num99}`），並實作預設採用 `jf-openhuninn-2.1.ttf` 的 Crusader 四字型覆蓋。
- 5 項自動化驗證（啟用、關閉、缺字型、缺 MO、Ultima VIII 零回歸）全數 PASS。

## v1.4 — 2026-12-01（Phase 3 PASS）

- 依據：[docs/reports/P3-core-poc.md](docs/reports/P3-core-poc.md)
- 引擎分支 `crusader-zh-tw-dev` @ `c05b828274` 完成四大核心顯示掛點（`MovieGump`、`ComputerGump`、`CruPickupGump`、`WeaselGump`）與實機缺陷修復（無框字型渲染、150% DPI HD 文字層、DataLink 分段迴圈、CRT HD 遮蔽順序、拾取橫幅垂直置中）。
- `tools/validate/save_text_check.py` 驗證 `remorse.000`、`regret.001`、`regret.002` 全部 11 個 `8UMV` 引擎存檔區段均為 0 CJK；雙作實機 POC 獲使用者驗收通過。

## v1.5 — 2026-12-01（Phase 4 Toolchain PASS — `authority.tsv` 已核定）

- 依據：[docs/reports/P4-toolchain-and-authority.md](docs/reports/P4-toolchain-and-authority.md)
- 完成純 Python 抽取／編譯／檢查／進度／字型覆蓋工具鏈，決定性產出雙作初始 PO（Remorse 1,288 條 / 25 檔；Regret 1,014 條 / 19 檔；合計 2,302 條）與共用權威術語檔 `localization/zh_TW/authority.tsv`（165 條 `approved` + 2 條 `keep`，經使用者審核定案且 0 缺字）。
- 發現上游 ScummVM `MovieGump::loadIFFSubs` 漏掉 IFF 奇數長度 chunk 2-byte 對齊（影響 Regret 107 句字幕），於 Phase 5 一併修正。

## v1.6 — 2026-12-01（Phase 5 PASS）

- 依據：[docs/reports/P5-bitmap-ui.md](docs/reports/P5-bitmap-ui.md)
- 引擎分支 `crusader-zh-tw-dev` @ `8316cc8808` 完成 `CruMenuGump`、`DifficultyGump`（含高解析置中修正）、`QuitGump`（含 Regret 按鈕座標修正）、`WeaselGump` 按鈕之程式中文覆蓋與 `MovieGump::loadIFFSubs` IFF 2-byte 對齊修復（零修改 `GUMPS.FLX`）。
- 雙作 `ui/ui.po` 與 `ui/weapons.po` 100% 填入並通過 `cru_catalog.py check both --strict-terms`（0 error / 0 warning）與使用者雙作實機驗收。

## v1.7 — 2026-12-01（Phase 6A 完成 — 待實機試玩驗收）

- 依據：[docs/reports/P6A-remorse-translation.md](docs/reports/P6A-remorse-translation.md)
- 完成 *Crusader: No Remorse* 全部 25 檔、**1,288 / 1,288 條（100.0%）** 正體中文翻譯（FMV 字幕 1,003 + 終端機／DataLink／VMAIL 221 + UI／武器 64）。
- 通過 `cru_catalog.py check remorse`（0 error）、`font_coverage.py`（1,595 字元、0 缺字）、`po_compile.py`（`remorse_zh_TW.mo` 180,759 B）與 ScummVM 實機載入（1,288 entries loaded, 0 skipped）。

## v1.8 — 2026-12-02（Phase 6B 完成 — 雙作 2,302 / 2,302 條 100% 完成）

- 依據：[docs/reports/P6B-regret-translation.md](docs/reports/P6B-regret-translation.md)
- 完成 *Crusader: No Regret* 全部 19 檔、**1,014 / 1,014 條（100.0%）** 正體中文翻譯（FMV 字幕 669 + 終端機／DataLink 279 + UI／武器 66）；雙作合計 **2,302 / 2,302（100.0%）** 全部完成。
- 通過 `cru_catalog.py check regret`（0 error）、雙作合併 `font_coverage.py`（1,796 不重複字元、0 缺字）、`cru_catalog.py update both`（44 檔全數冪等保留）與 `po_compile.py`（`regret_zh_TW.mo` 141,355 B）。

## v1.9 — 2026-12-03（Phase 6C Checkpoint v1 — 現代操控模式、IME 保護與鏡頭修復）

- 依據：[docs/reports/P6C-modern-controls.md](docs/reports/P6C-modern-controls.md)、[docs/HANDOFF.md](docs/HANDOFF.md)
- 引擎分支 `crusader-zh-tw-dev` @ `c615b0e586` 新增可開關之 `modern_controls`（`GUIO_GAMEOPTIONS18`）與 `crusader_modern` 按鍵表：WASD 8 向移動、純唯讀等角反推 16 向滑鼠瞄準與準星游標、左鍵即時／緩衝射擊、右鍵舉槍與相對橫移、空白鍵翻滾／短跳、`E` 一鍵互動、`Tab` 呼叫 DataLink、滾輪換槍、45° 沿牆滑走，並停用現代模式下的左鍵拖曳核心暫停。
- 修正 SDL2 中文輸入法（IME）吃鍵問題（引擎啟動停用 `SDL_StopTextInput`，文字框聚焦時自動恢復），並修復上游 `SnapProcess` 每 tick 重建鏡頭與 `CameraProcess::itemMoved` 之 `pt.z` 筆誤。
- 本階段建立 Checkpoint v1 與交接文件，後續依使用者進一步實玩回饋持續調整後再進入 Phase 7 封裝發布。

---

# 0. Project Mission

本專案不修改原版 DOS 執行檔（`CRUSADER.EXE` / `REGRET.EXE`）、不修改原始遊戲資料（`EUSECODE.FLX` / `FONTS.FLX` / `GUMPS.FLX` / `GAME.GOG`），也不另建新引擎。

本專案目標是：

> **以 `pmanyeh/scummvm` 現有 Ultima8 引擎中文化架構為基礎，在不修改原始 Crusader 遊戲資料與 Usecode 的前提下，為《Crusader: No Remorse》與《Crusader: No Regret》加入完整的正體中文顯示與翻譯層。**

最終玩家只需自備正版英文版遊戲資料（GOG / Steam / 原版光碟）+ 本專案發布之 ScummVM 與翻譯／字型包，即可獲得完整正體中文遊玩體驗，並保留：

- 原始遊戲邏輯與 Usecode 執行語意
- 原始英文語音與 FMV 畫面（配正體中文字幕）
- 原始存檔相容性（存檔僅存英文，隨時可切回原版英文模式）
- 關閉中文化選項後立即無損恢復原版英文

---

# 1. Core Architectural Principle（沿用 U8 並擴充至 Crusader）

本專案嚴格遵守 **Presentation-Time Localization**：

```text
Original Usecode / FLICS (*.TXT, *.IFF) / weapons.ini / Engine UI
        │
        ▼ （遊戲邏輯、Usecode 字串、存檔永遠維持英文原文）
  Display Gump 建立顯示文字時
  (MovieGump / ComputerGump / CruPickupGump / WeaselGump / Menu / Quit / Difficulty)
        │
        ▼
  Localization::translate* (gettext MO 查表：context + '\x04' + 英文原文)
        │
        ▼ （找不到 / 原文不符 / 缺字型 → 安全退回顯示英文）
  Traditional Chinese (UTF-8) → CJK 禁則換行 → TTF / HD 文字層繪製
```

### 與 Ultima VIII 的架構相容性要求（硬規範）

1. **不得破壞 Ultima VIII 既有行為**：所有 `GAME_IS_U8` 路徑、設定鍵、`.mo` 載入與字型覆蓋必須維持完全相容。
2. **遊戲資料語言與顯示語言分離**：`base_game_language = English`（載入 `eusecode.flx` 與英文 `ENGL` 字幕），`localization_language = zh_TW`（載入 `remorse_zh_TW.mo` 或 `regret_zh_TW.mo`）。
3. **不修改原始檔**：絕不產出改寫後的 `.FLX`、`.TXT`、`.IFF` 或 `.ISO`；所有翻譯外部存放於 PO 原始碼，編譯為單一 `.mo` 供執行期讀取。

---

# 2. 預先盤點實測數據（Evidence Baseline）

以下為 2026-12-01 對本地安裝目錄與 ScummVM 原始碼的實測結果：

## 2.1 遊戲檔案與版本對照

| 項目 | Crusader: No Remorse | Crusader: No Regret |
|---|---|---|
| 本地安裝路徑 | `D:\MyGames\Gog Galaxy\games\Crusader No Remorse` | `D:\MyGames\Gog Galaxy\games\Crusader No Regret` |
| `EUSECODE.FLX` 大小 | 556,613 bytes（GOG V1.21，ScummVM `ADGF_USECODE_DEFAULT`） | 481,652 bytes（GOG V1.06，ScummVM `ADGF_UNSTABLE \| ADGF_USECODE_DEFAULT`） |
| `GAME.GOG` 格式 | 標準 ISO9660（2048 bytes/sector，535 MB） | 標準 ISO9660（2048 bytes/sector，477 MB） |
| ISO 內必備目錄 | `FLICS/`（161 AVI + 135 TXT）、`SOUND/*.AMF`、`STATIC/CREDITS.DAT`、`CRED.DAT` | `FLICS/`（97 AVI + 72 IFF）、`SOUND/*.AMF`、`STATIC/CREDITS.DAT`、`CRED.DAT`、`HELP1–5.BMP` |
| `FONTS.FLX` 字型槽 | 14 個（0–7, 12–17） | 16 個（0–8, 12–18） |
| ScummVM Intrinsics 完成度 | 307 / 312（5 個未用／不需實作的空槽） | 344 / 350（僅 6 個空槽，幾乎完整實作） |

## 2.2 全遊戲文字量統計

| 文字來源 | No Remorse | No Regret | 合計 |
|---|---|---|---|
| **FMV 過場字幕** | 135 `.TXT` / 1,004 行 / 46,845 字元 | 72 `.IFF` (`ENGL`) / 669 行 / 24,580 字元 | 207 檔 / 1,673 行 / 71,425 字元 |
| **電腦終端機 / DataLink / Usecode** | 311 條 / 23,798 字元（`TEXTFILE/1/2`, `DATALINK`, `VMAIL` 等） | 415 條 / 32,528 字元（`TEXTFILE/1/2/3`, `DATALINK`, `KEYPADNS`, `MONIT*`, `SECUR*`, `WATCH*`, `MORPH_5` 等） | 726 條 / 56,326 字元 |
| **武器與裝備名稱**（`ultima8.dat` INI） | 39 項（`remorseweapons.ini`） | 51 項（`regretweapons.ini`） | 90 項（大量共通） |
| **引擎／商店／UI 字串** | ~25 條（`WeaselGump`、`ComputerGump`、選單／難度／離開） | ~15 條（`ComputerGump`、選單／難度／離開） | ~40 條 |
| **總計（估算）** | **~1,375 條 / ~71.6K 字元** | **~1,150 條 / ~58.1K 字元** | **~2,525 條 / ~130K 字元** |

> 兩作合計約為 Ultima VIII（7,035 條 / ~575K 字元）的 **22.6%**。

### 無字幕檔 AVI 清查清單（需於 Phase 1 逐一確認是否含語音）
- **No Remorse（27 支）**：`16A`, `B01`, `MVA01`, `MVA03A/B`, `MVA04`, `MVA05A/B`, `MVA06–10`, `MVA11A/B`, `MVA12A/B`, `MVA13–14`, `MVA15A/B/C`, `O02`, `R01`, `S01`, `T01`, `WEC`（另有 `08G.TXT` 無對應 AVI）。
- **No Regret（26 支）**：`ORIGIN`, `ANIM02/03/05/07/11/14`, `IMAGER`, `MFHCAN`, `ORE-SEPR`, `WEAVED`, `*MVA`（15 支）（另有 `07C.IFF` 無對應 AVI）。

---

# 3. Crusader 特有技術風險與對策

以下問題已從 `scummvm-src` 原始碼提前識別，須在對應 Phase 徹底解決：

| # | 技術風險 | 原始碼位置 | 對策 |
|---|---|---|---|
| R1 | **`ComputerGump` 以 byte 切行與逐 byte 打字機**，會把 3-byte UTF-8 中文字截斷成亂碼，且 `MAX_LINE_LEN = 19` 依賴 ASCII 空白斷行、行距寫死 `9px`、硬編碼 `"<MORE>"` | `gumps/computer_gump.cpp` | 啟用 localization 且字型支援 UTF-8 時：改以字型寬度 + CJK 禁則自動斷行（保留 `^` 強制換行與 `*` 停頓符號）、以完整 UTF-8 碼點步進打字機、行距依 CJK 字高動態計算、`<MORE>` 經 `Localization::uiText()` 翻譯。關閉中文化時完全維持原版行為。 |
| R2 | **640×480 解析度與字型覆蓋機制差異**：`remorsegame.ini` 無 `[fontoverride]`，`ultima8.cpp` 的 `hd_text` 與 `Localization::configure()` 目前硬限 `GAME_IS_U8` | `ultima8.cpp`, `games/game_data.cpp`, `misc/localization.cpp` | 1) `Localization::configure()` 支援 `GAME_IS_REMORSE` / `GAME_IS_REGRET` 並自動對應 `remorse_<lang>.mo` / `regret_<lang>.mo`。<br>2) 建立 Crusader 字型表（Font 3/4 字幕、Font 6 終端機與 Weasel、Font 13 拾取品名；數字型 Font 12 維持原版點陣）。<br>3) 評估在 640×480 下直接用清晰 CJK 字級（16–20px）或同步啟用 HD 文字層，避免文字過小或模糊。 |
| R3 | **`MovieGump` 字幕排版與黑底框**：固定 600px 黑底與單行高度估算（`TextWidget(..., 640, 10)`），中文字級較高或換行兩行時可能超出或位置偏低 | `gumps/movie_gump.cpp` | 字幕改用合適寬度與自動高度計算，黑底框隨 `subtitle->getDims()` 動態包覆；並確認 Weasel 商店內嵌影片（600×450）的字幕定位不超出畫面。 |
| R4 | **`Crusader: No Regret` 的 `ADGF_UNSTABLE` 狀態**：部分小功能仍為 TODO（如 `QuitGump` 按鈕座標與音效、`I_playMovieCutsceneRegret` fade） | `detection_tables.h`, `gumps/quit_gump.cpp`, `gumps/movie_gump.cpp` | Phase 0 先檢查上游 `scummvm/scummvm` 最新 `engines/ultima/ultima8` 是否有新修正可 cherry-pick，並實機驗證 No Regret 主流程可玩性與存讀檔。 |
| R5 | **Bitmap UI（圖片按鈕）中文化**：主選單（`CruMenuGump`）、難度（`DifficultyGump`）、離開確認（`QuitGump`）、Weasel 按鈕（`WeaselGump`）均為 `GUMPS.FLX` 圖片 | `gumps/cru_menu_gump.cpp`, `difficulty_gump.cpp`, `quit_gump.cpp`, `weasel_gump.cpp` | 延續 U8 風格：不改 `GUMPS.FLX`，在 localization 啟用時以乾淨的中文字按鈕／文字覆蓋層取代英文圖片文字（或於圖片對應位置繪製中文字標籤），保留原本互動熱區、音效與快捷鍵（`1–6`、`Esc`、方向鍵）。 |
| R6 | **動態 Usecode 字串（如 `VMAIL` 擊殺榜）**：透過 `I_numToStr` 串接數字與字串 | `EUSECODE.FLX` (`VMAIL` 等) | 直接複用 U8 已驗證的句型比對機制（`{num}` / `{partN}`，見 U8 `ADR-001 D3`）。 |
| R7 | **GOG 玩家需要從 `GAME.GOG` 解出 `FLICS/` 與 `SOUND/`**：直接指到 GOG 資料夾會缺影片與音樂 | `games/cru_game.cpp` | 開發期於 `private_test/` 建立只讀解包測試環境；發布期提供一鍵 PowerShell / Python 解包準備腳本與圖文教學（絕不修改原 GOG 檔案）。 |

---

# 4. 翻譯 ID（Context）與目錄格式設計（預定 ADR-001 / ADR-002）

完全沿用 U8 的 gettext PO 原始檔 + gettext MO 執行檔（`msgctxt + "\x04" + msgid`），新增 Crusader 專屬 context：

| Context | 對象 | 識別方式 | 範例 |
|---|---|---|---|
| `movie <FLIC>:<FRAME>` | FMV 過場字幕（`.TXT` / `.IFF`） | 影片檔名（大寫去副檔名）+ 影格編號 | `movie 01A:105` |
| `computer` | 終端機訊息與 VMAIL（`I_readComputer`） | 共用 context + 英文全文或 `{num}` 動態密碼／擊殺數句型 | `computer` + `"From: Security^...{num}..."` |
| `datalink` | DataLink 動態任務目標（`DATALINK`） | 依標頭與各條任務目標分段查表 | `datalink` + `"^)Gain keycard..."` |
| `weapon` | 武器、彈藥、道具名稱（`weapons.ini`） | `WeaponInfo::_name` 原文（拾取橫幅與 Weasel 商店共用） | `weapon` + `"SG-A1"` |
| `ui` | 引擎介面、Weasel 商店文字、`<MORE>`、主選單／難度／離開按鈕 | `Localization::uiText(英文, font)` | `ui` + `"Are you sure you want to buy this?"` |

### 翻譯檔目錄結構（預定）

```text
D:\git\Crusader for zh\
├── CRUSADER_CHINESE_LOCALIZATION_MASTER_PLAN.md
├── README.md
├── docs/
│   ├── HANDOFF.md
│   ├── architecture/          # ADR-001, ADR-002
│   ├── research/              # 雙作文字與 UI 盤點報告
│   └── reports/               # P0–P7 階段驗收報告
├── localization/
│   ├── README.md              # 譯者指南（保留符號 ^ *、禁則、檢查指令）
│   └── zh_TW/
│       ├── authority.tsv      # 雙作共用權威術語檔（武器、勢力、角色、名詞）
│       ├── common/            # 共用武器與引擎 UI PO（或合併管理）
│       ├── remorse/
│       │   ├── flics/         # 依任務/影片分檔（mission01.po .. weasel.po）
│       │   ├── computer/      # 依 Usecode class 分檔（TEXTFILE.po, DATALINK.po, VMAIL.po）
│       │   └── ui/            # weapons.po, weasel.po, engine.po
│       └── regret/
│           ├── flics/         # 依任務/影片分檔（mission01.po .. anim.po）
│           ├── computer/      # 依 Usecode class 分檔（TEXTFILE.po .. TEXTFIL3.po, DATALINK.po）
│           └── ui/            # weapons.po, engine.po
├── tools/
│   ├── setup/                 # prepare_gog_data.py（從 GAME.GOG 解出測試/遊玩所需目錄）
│   ├── diagnostics/           # cru_dis.py（雙作 CFG Usecode 反組譯）, flic_inspect.py
│   ├── extract/               # cru_extract.py（抽取 Usecode + FLICS + weapons.ini）
│   ├── catalog/               # cru_catalog.py, po_compile.py, progress.py
│   ├── validate/              # font_coverage.py, save_text_check.py
│   ├── build/                 # build_dev.bat, build_release.bat
│   └── package/               # make_package.ps1, make_macos_bundle.sh
├── package/                   # 玩家文件、字型（Cubic 11 / jf open 粉圓）、預設設定
├── scummvm-src/               # （gitignore）pmanyeh/scummvm 分支 crusader-zh-tw-dev
├── private_test/              # （gitignore）本地測試資料、解包遊戲目錄、存檔、log
└── dist/                      # （gitignore）打包產出
```

---

# 5. 分階段執行計劃與 Phase Gate 驗收標準

每個 Phase 完成後一律 **STOP**、產出 `docs/reports/P<n>-*.md`、分別 commit 主 repo 與 `scummvm-src`，等使用者明確指示再進入下一 Phase。

| Phase | 名稱 | 主要產出與目標 | 關鍵驗收條件（PASS Gate） |
|---|---|---|---|
| **P0** | 基準環境與雙作啟動驗證 | 初始化本專案 repo；建立 `pmanyeh/scummvm` 分支 `crusader-zh-tw-dev`（檢查並視需要同步 upstream `No Regret` 修正）；編寫 `prepare_gog_data.py` 解包測試目錄；驗證 Dev Build 建置與雙作啟動 | 1) `build_dev.bat` 編譯成功<br>2) **No Remorse** 正常啟動、播放開場影片與原版英文字幕、開啟 DataLink / 終端機、存讀檔正常<br>3) **No Regret** 正常啟動並記錄實測穩定度與待修清單<br>4) 確認 **Ultima VIII** 未受影響 |
| **P1** | 完整文字與介面盤點 + ADR | 完成 `cru_dis.py`（雙作 `bad_ops = 0`）、完整盤點 Usecode 呼叫點、`VMAIL` 動態串接、`FLICS/*.TXT` & `*.IFF`、逐一清查無字幕 AVI 是否含語音、盤點所有 Bitmap UI 形狀與座標；定案 `ADR-001` 與 `ADR-002` | 1) 雙作所有可顯示文字路徑 100% 盤點完畢，無遺漏<br>2) 無字幕 AVI 語音盤點完成<br>3) `ADR-001` / `ADR-002` 定案 |
| **P2** | 引擎本地化開放與 CJK 字型基礎 | 擴充 `Localization` 支援 `remorse` / `regret`（載入 `remorse_zh_TW.mo` / `regret_zh_TW.mo`）；建立 Crusader 字型覆蓋（Font 3/4/6/13）與 640×480 清晰顯示策略（含 HD 文字層評估）；開放 Crusader 的 ScummVM 中文設定選項頁 | 1) 載入測試用 `.mo` 與 CJK 字型成功，無缺字型當機<br>2) 關閉 localization 時完全走原版英文路徑<br>3) 缺字型或 `.mo` 損毀時安全退回英文 |
| **P3** | 雙作核心 POC（**禁止大量翻譯**） | 實作 4 大核心掛點：`MovieGump` 字幕翻譯、`ComputerGump` UTF-8 逐字打字機與中文換行修復、`CruPickupGump` 武器品名、`WeaselGump` 商店文字；以少量測試譯文驗證（先 Remorse，再 Regret） | 1) Remorse 開場影片（`01A`）、DataLink、至少 1 台終端機、拾取武器、Weasel 商店全顯示繁中且無亂碼／截斷<br>2) Regret 開場影片（`ANIM01` / `01A`）、DataLink、終端機、拾取武器正常顯示繁中<br>3) 存檔檢查確認 0 筆中文字串寫入存檔<br>4) **核心架構證明完成（Core Localization Proven）** |
| **P4** | 抽取／編譯工具鏈與共通權威檔 | 實作 `cru_extract.py`、`cru_catalog.py`（update/check/stats）、`po_compile.py`、`progress.py`、`font_coverage.py`；產出雙作完整初始 PO 檔；彙整兩作共有與特有專有名詞建立 `authority.tsv` | 1) 抽取決定性重現、重新抽取不覆蓋既有譯文<br>2) `check` 自動驗證控制字元（`^`、`*`）、佔位符號、權威檔術語與換行<br>3) `authority.tsv` 經使用者審核定案 |
| **P5** | 圖片型介面與引擎 UI 中文化 | 依使用者決策實作 `CruMenuGump`、`DifficultyGump`、`QuitGump`、`WeaselGump` 按鈕之中文覆蓋（保留 HUD 框標題與 Credits 為英文）；視 P1 結果決定是否為含語音的無字幕過場補掛字幕；修正 P0 發現的必要 No Regret 小缺陷（如 `QuitGump` 座標） | 1) 主選單、難度、離開、Weasel 按鈕皆清晰顯示繁中且點擊／快捷鍵運作正常<br>2) 關閉中文化時完全恢復原版圖片按鈕<br>3) 不修改 `GUMPS.FLX` |
| **P6A** | 正式翻譯與校對 — *Crusader: No Remorse* | 依 `authority.tsv` 分批完成 Remorse 全部 FMV 字幕、終端機／DataLink／VMAIL、武器裝備與 UI 翻譯；自動檢查 + 字型覆蓋驗證 + 實機試玩校對 | 1) Remorse 翻譯完成度達 100%（刻意保留項目除外）<br>2) `check` 0 錯誤、`font_coverage` 0 缺字<br>3) 使用者實機試玩驗收通過 |
| **P6B** | 正式翻譯與校對 — *Crusader: No Regret* | 沿用同一 `authority.tsv` 完成 Regret 全部 FMV 字幕、終端機／DataLink、新增武器裝備與 UI 翻譯；自動檢查 + 實機試玩校對 | 1) Regret 翻譯完成度達 100%（刻意保留項目除外）<br>2) `check` 0 錯誤、`font_coverage` 0 缺字<br>3) 使用者實機試玩驗收通過 |
| **P7** | 回歸驗證、文件與打包發布 | 雙作存讀檔矩陣測試（中↔英存檔互換）、啟動回歸測試、確認 U8 零回歸；撰寫安裝／設定／GOG 解包說明文件；建置 Windows 與 macOS 免安裝包 | 1) 存讀檔矩陣全 PASS，存檔不含中文<br>2) Windows 與 macOS 發布包建置與驗證完成<br>3) 文件與授權宣告（`LICENSES.md`）完整 |

---

# 6. 硬性停止條件（STOP Conditions）與安全規則

延續 Ultima VIII 專案規範，發生以下任一狀況立即停止並回報：

1. 任何原始遊戲資料（`D:\MyGames\Gog Galaxy\games\Crusader*`）被修改的風險 → **一律只讀**，測試一律複製／解包至 `private_test/`。
2. 任何中文字串被寫入存檔或回流至 Usecode string heap → 立即修正，不得放行。
3. CJK 字型缺字或載入失敗時未安全退回英文（出現方塊／亂碼）→ 阻斷性缺陷。
4. **絕不自行 push 到官方 `scummvm/scummvm` upstream，也不從 fork 自動建立 PR**；push 至個人 repo 亦僅於使用者明確要求時執行。
5. **遊戲內互動測試由使用者親自操作**：提供明確啟動方式、測試步驟與預期畫面，不自行搶佔操作使用者桌面視窗（僅允許短時自動關閉的啟動檢查腳本）。
6. **在 P3 POC PASS 與 P4 權威檔定案之前，禁止大量翻譯遊戲內容。**
