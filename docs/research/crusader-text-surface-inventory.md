# Crusader Series — Text Surface & UI Architecture Inventory (Phase 1)

**日期：** 2026-12-01  
**分析對象：**
- *Crusader: No Remorse*（GOG V1.21，`EUSECODE.FLX` 556,613 B）
- *Crusader: No Regret*（GOG V1.06，`EUSECODE.FLX` 481,652 B）
- ScummVM `ultima8` 引擎原始碼（`crusader-zh-tw-dev` @ `e3556dfa57`）

---

## 1. 全遊戲文字顯示路徑總表

經完整盤點 `remorse_intrinsics.h`、`regret_intrinsics.h` 與所有 Crusader gump 原始碼，兩款遊戲**沒有** `BarkGump` 對話樹與 `AskGump` 選項系統；所有文字與介面顯示完全收斂於以下 **7 類 surface**：

| # | Surface | 引擎元件 | 使用字型 | 翻譯範圍 | 雙作差異 |
|---|---|---|---|---|---|
| 1 | **FMV 過場字幕** | `MovieGump` (`movie_gump.cpp`) | Remorse: Font 4 (`7×9`)<br>Regret: Font 3 (`8×8`) | **全部翻譯** | Remorse 讀 `FLICS/*.TXT`（`@frame`）；Regret 讀 `FLICS/*.IFF`（`ENGL` chunk，1 筆含 `\r\n`） |
| 2 | **電腦終端機與 DataLink** | `ComputerGump` (`computer_gump.cpp`) | Font 6 (`7×9`, 綠色 `#00B60C`) | **全部翻譯** | 經由 `I_readComputer`（Remorse `0x00FE`、Regret `0x00C0`）；含隨機密碼 `{num}` 動態串接與 `DATALINK` 動態條列；Remorse 另有 `VMAIL` 9 數字擊殺榜 |
| 3 | **拾取物品橫幅** | `CruPickupGump` (`cru_pickup_gump.cpp`) | 品名: Font 13 (`5×9`, 紅色 `#E70808`)<br>數量: Font 12 (`3×5`, 金黃 `#FFB618`) | **品名翻譯**（數字維持點陣字型） | 品名來自 `ultima8.dat` 內 `remorseweapons.ini`（39 項）／`regretweapons.ini`（51 項） |
| 4 | **Weasel 軍火商商店** | `WeaselGump` (`weasel_gump.cpp`) | Font 6 (`7×9`, 綠色 `#00B60C`) + Bitmap 按鈕 | **文字與按鈕皆翻譯** | **僅 Remorse 有**（Regret 無此系統）；含 6 條硬編碼文字、39 項武器名與 9 個圖片按鈕 |
| 5 | **圖片型主介面** | `CruMenuGump`、`DifficultyGump`、`QuitGump` | `GUMPS.FLX` 圖片形狀 | **以程式覆蓋中文**（不改 `GUMPS.FLX`） | Remorse 與 Regret 選單尺寸相同，僅 Y 座標偏移 +45px；`QuitGump` 背景與按鈕尺寸不同 |
| 6 | **底部 HUD 狀態欄** | `CruStatusGump` 及 5 個子 gump | `GUMPS.FLX` Shape 1 + Font 12 數字 | **維持英文**（使用者決策） | 無需中文化 |
| 7 | **製作人員名單與數字鍵盤** | `CruCreditsGump`、`KeypadGump` | Font 16/17（`23×32`）、鍵盤圖片 0–9 | **維持英文／數字**（使用者決策） | 無需中文化 |

---

## 2. Usecode 字串與動態組句實證（`cru_dis.py`）

使用 CFG 反組譯遍歷全部 event entry 與跳躍目標，兩作皆達到 **`bad_ops = 0`**。

### 2.1 *Crusader: No Remorse*（402 classes, `bad_ops = 0`）
- `I_readComputer`（`0x00FE`）全遊戲僅 **2 個呼叫點**：
  1. `0367 VMAIL` @ `01AB`：動態組裝 9 個擊殺數字（`I_numToStr` × 9 + `str_concat` × 17）：
     `KILL BOARD:^-----------^Guards: {num}^Soldiers: {num}^Storm troopers: {num}^Elite troopers: {num}^Enforcers: {num}^^Androids: {num}^Thermatrons: {num}^Vetrons: {num}^Solartrons: {num}`
  2. `0A17 TEXTFILE` @ `001F`（event `0x20`）：集中式顯示包裝函式 `showText(string)`。所有終端機與 DataLink（`TEXTFILE`、`TEXTFIL1`、`TEXTFIL2`、`DATALINK`、`MONITNS`、`MONITEW`）皆把組好的字串傳給此單一函式顯示。
- **隨機密碼動態組句**：`TEXTFILE`（12 處 `numToStr`）、`TEXTFIL1`（13 處）、`TEXTFIL2`（多處）將隨機產生的鍵盤密碼透過 `I_numToStr` + `str_concat` 嵌入訊息中。
- **DataLink 動態任務清單**：`04D4 DATALINK`（`str_concat = 43`）以 `"MISSION OBJECTIVES:^*"` 開頭，依任務進度旗標動態串接 1–3 條 `"^)..."` 任務目標項目。
- 其餘未呼叫 `I_readComputer` 之 class 中的 `push_str`（如 `FLICTEST` 342 筆、`MISS1–15`、`REBEL_TV`、`*_BOOT`、`TELEPAD` 等）皆為**影片檔名 ID**（如 `"01a"`, `"mva1"`, `"wec"`），**不可翻譯**。

### 2.2 *Crusader: No Regret*（479 classes, `bad_ops = 0`）
- `I_readComputer`（`0x00C0`）全遊戲共 **25 個呼叫點**：
  1. `0A16 TEXTFILE` @ `0010`（event `0x20`）：集中式顯示包裝函式，承接 `TEXTFILE`、`TEXTFIL1`、`TEXTFIL2`、`TEXTFIL3` 及 `MONIT*`、`SECUR*`、`WATCH*`、`MORPH_5`、`DOOR3`、`ELEVATOR`、`TELEPAD`、`WALLM*` 的全部終端機訊息。
  2. `04D4 DATALINK`（22 個呼叫點，`str_concat = 39`）：以 `"MISSION OBJECTIVE:^------------------^^"` 開頭，依任務進度串接各關目標文字。
  3. `044B KEYPADNS`（2 個呼叫點，IP `0129`、`0367`）：作弊選單文字（含 1 處 `numToStr`）。
- **隨機密碼動態組句**：同 Remorse，`TEXTFILE`–`TEXTFIL3` 內大量使用 `I_numToStr` + `str_concat` 動態插入密碼。
- 其餘未呼叫 `I_readComputer` 之短字串（`FLICTEST`、`TRAMFLOR`、`FADE`、`SHEPHERD`、`DENNING` 等）皆為影片檔名 ID，**不可翻譯**。

---

## 3. FMV 字幕與無字幕影片音軌盤點（`flic_inspect.py`）

### 3.1 內建字幕檔統計

| 項目 | No Remorse (`FLICS/*.TXT`) | No Regret (`FLICS/*.IFF`) |
|---|---|---|
| 字幕檔數 | 135 檔（另 `08G.TXT` 無對應 AVI） | 72 檔（另 `07C.IFF` 無對應 AVI） |
| 非空字幕行數 | 1,003 行（46,845 英文字元） | 669 行（24,580 英文字元） |
| 清除字幕 cue（空字串） | 173 筆 | 135 筆 |
| 單行最長字元 | 69 字元（`04A:160`） | 71 字元（`05G:588`） |
| 非 ASCII / 控制字元 | 無 | 1 筆含 `\r\n`（`01I:488`） |
| 內含語言 chunk | 純英文 `.TXT` | `ENGL`、`FREN`、`GERM` |

### 3.2 無字幕檔 AVI 清查結果
- **No Remorse（27 支）**：
  - **21 支完全無音軌**（`MVA01`–`MVA15C` 全像戰術圖 20 支 + `16A`）。
  - **6 支有音軌**：`T01`（Origin 片頭 Logo）、`B01`、`O02`、`R01`、`S01`、`WEC`（片頭標誌、傳送與爆炸過場音效動畫，無英語台詞）。
- **No Regret（26 支）**：
  - 26 支皆含音軌：`ORIGIN`（Logo）、15 支 `*MVA`（科技全像音效）、`IMAGER`、`MFHCAN`、`ORE-SEPR`、`WEAVED`、以及 6 支過場動作動畫 `ANIM02/03/05/07/11/14`（註：有英語對白的開場 `ANIM01` 與結局 `ANIM13` 均有對應 `.IFF` 字幕檔，確認原版已為全部含英語對白之過場提供字幕）。
- **結論**：兩作皆**不需要**額外補製無字幕影片的外掛時間軸字幕；100% 對白字幕皆已由既有 `.TXT` / `.IFF` 覆蓋。

---

## 4. `FONTS.FLX` 實際字高與調色盤色碼（Crusader2D 格式）

兩款遊戲的 `FONTS.FLX` 關鍵字型規格完全一致：

| Font ID | 用途 | 原版尺寸 | 原版主要色碼（`GAMEPAL.PAL`） | Phase 2 CJK 覆蓋規劃 |
|---|---|---|---|---|
| **Font 3** | Regret FMV 字幕 | `8×8` | 由 `MovieGump` 混色為白 `#FFFFFF` | 覆蓋 CJK（白字 `#FFFFFF` + 黑邊 `border=1`） |
| **Font 4** | Remorse FMV 字幕 | `7×9` | 由 `MovieGump` 混色為白 `#FFFFFF` | 覆蓋 CJK（白字 `#FFFFFF` + 黑邊 `border=1`） |
| **Font 6** | 終端機（`ComputerGump`）、Weasel 商店 | `7×9` | 終端機綠 `#00B60C`（建議亮綠 `#20E030` 提升易讀性） | 覆蓋 CJK（終端機綠，無粗黑邊） |
| **Font 12** | 拾取與底部 HUD 數量數字 | `3×5` | 金黃 `#FFB618` / `#FFD71C` | **不覆蓋**（純數字） |
| **Font 13** | 拾取物品橫幅名稱（`CruPickupGump`） | `5×9` | 亮紅 `#E70808` | 覆蓋 CJK（紅字 `#FF3030` + 細邊） |
| **Font 16/17** | 製作人員名單（`CruCreditsGump`） | `23×32` | 綠／金／橘漸層 | **不覆蓋**（Credits 維持英文） |

---

## 5. `GUMPS.FLX` 圖片型介面尺寸與座標清單（Phase 5 依據）

| Gump | Shape ID | 尺寸（px） | 備註 |
|---|---|---|---|
| **主選單 `CruMenuGump`** | 58 New Game / 59 Load / 60 Save / 61 Options / 62 Credits / 63 Quit | `82×27`, `82×27`, `82×28`, `159×18`, `113×12`, `53×22` | 雙作尺寸相同；Remorse Y=`{50,101,151,58,151,198}`，Regret Y=`{95,147,197,103,196,243}` |
| **難度選單 `DifficultyGump`** | 73 Title / 74–77 四個難度 | Title `270×22`；各難度 `170+151 = 321×42` | 雙作完全相同，X=`158`, Y=`120 + 59*i` |
| **離開確認 `QuitGump`** | 21 Bg / 19 Yes / 20 No | Remorse: `231×70`（Yes `53×12`, No `41×12`）<br>Regret: `178×130`（Yes `34×12`, No `24×12`） | Regret 之按鈕座標在原 ScummVM 標有 TODO，可於 P5 一併微調 |
| **Weasel 商店 `WeaselGump`** | 15 No / 16 Yes / 27 Ammo / 28 Buy / 29 Exit / 83 Weapons | No/Yes `78×37`, Ammo/Weapons `172×37`, Buy `170×38`, Exit `120×36` | 僅 Remorse；Left(13)/Right(14) 箭頭圖示無文字，可保留原圖 |
| **電腦終端機 `ComputerGump`** | 30（top + bot） | `252 × (160 + 61) = 252 × 221` | 內框文字起始 `(41, 38)`，可用寬度約 `170px`、可用高度約 `145px` |
| **拾取橫幅 `CruPickupGump`** | 2（可平鋪底塊） | 單塊 `28×28`，預設 5 塊 = `140×28` | 圖示區寬 `60px`，品名從 `x=60` 開始；中文名稱較寬時可依字寬動態增加底塊數 |
