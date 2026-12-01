# ADR-001 — Crusader Translation Identity & Matching Rules

**狀態：** Accepted（Phase 1，2026-12-01）  
**依據：** [crusader-text-surface-inventory.md](../research/crusader-text-surface-inventory.md)、Ultima VIII `ADR-001`

---

## 背景

與 Ultima VIII 相同，Crusader 兩部曲採用 **Presentation-Time Localization**（不修改 Usecode、原始檔與存檔）。但經 Phase 1 實證，Crusader 的文字輸送結構與 Ultima VIII 有兩個重要差異：

1. Crusader 沒有 `BarkGump` / `AskGump`；文字高度集中在 **FMV 字幕**、**電腦終端機（`ComputerGump`）**、**DataLink 任務清單**、**武器品名**與**商店／選單 UI**。
2. 終端機文字並非各 class 自行呼叫 `I_readComputer`，而是透過單一包裝函式（Remorse `TEXTFILE 0A17:001F`、Regret `TEXTFILE 0A16:0010`）集中顯示；且大量終端機訊息以 `I_numToStr` + `str_concat` 動態插入隨機密碼，`DATALINK` 則依任務進度動態串接多個目標項目。

---

## 決策

### D1. FMV 過場字幕（`movie`）

```text
context = movie <FLIC_ID>:<FRAME>      例：movie 01A:105、movie ANIM01:476
```

- `<FLIC_ID>` 為大寫去副檔名（並統一補齊 ScummVM 實際開啟的檔名，例如 `01A`、`ANIM01`）；`<FRAME>` 為十進位影格編號。
- 查表 key 為 `context + "\x04" + 英文原文`。英文原文取自 `.TXT` / `.IFF` 載入後的字串（比對前去除尾端 `\r\n`，避免 Regret `01I:488` 這類換行差異影響匹配，但保留正常內文與標點）。
- 清除字幕的空字串 cue 不進翻譯表，維持原邏輯關閉字幕 widget。

### D2. 電腦終端機與 VMAIL（`computer`）

```text
context = computer                     （共用 context + 英文原文或 {num} 句型精準比對）
```

- **為何不用 `computer <class>:<ip>`**：Phase 1 實證全遊戲 300+ 條終端機訊息幾乎全部共用單一呼叫點（`0A17:001F` / `0A16:0010`），呼叫點本身已無區分度；反而是每則終端機訊息皆為完整段落（含標題、寄件者、內文），英文全文（含 `^` / `*` 控制符）即具備天然唯一性。
- **動態數字（密碼、VMAIL 擊殺榜）**：直接複用 `TranslationCatalog` 既有的 `{num}` 句型比對機制！
  - 密碼終端機範例：`From: Security^...changed to {num}^Remember...` → 執行時自動擷取隨機密碼數字填入譯文 `{num}`，保證玩家看到的密碼與鍵盤實際密碼 **100% 一致**。
  - Remorse `VMAIL` 擊殺榜：單一句型含 9 個 `{num}`，一次精準匹配並填入全部 9 項擊殺數。
- 仍與 U8 `TranslationCatalog` 完全相容（`TranslationCatalog::lookup` 原生支援任意 context 下的精準匹配與 `{num}` 句型匹配）。

### D3. DataLink 動態任務目標（`datalink`）

```text
context = datalink                     （依標題與各條目標項目分段查表）
```

- Remorse 的 `DATALINK` 以 `"MISSION OBJECTIVES:^*"` 開頭並依任務進度動態附加 1–3 個 `"^)..."` 項目；Regret 的 `DATALINK` 以 `"MISSION OBJECTIVE:^------------------^^"` 開頭並依任務進度串接各目標段落。
- 執行時 `Localization::translateComputer(source)` 的查找順序：
  1. 先以完整 `source` 在 `computer` context 查表（精準匹配 + `{num}` 句型）。
  2. 若 MISS 且 `source` 符合 DataLink 標頭特徵，依 `^)`（Remorse）或雙換行／任務項目邊界拆分為「標頭 + 各目標項目」，逐段於 `datalink` context 查表並重新串接（任一段 MISS 時該段安全退回英文，不影響其他已翻譯段落）。
- 好處：避免列舉 $2^3$ 組合爆炸，每個任務目標在 PO 檔裡只需翻譯一次，所有進度組合皆自動生效。

### D4. 武器與裝備名稱（`weapon`）

```text
context = weapon                       （key = WeaponInfo::_name，例："SG-A1"、"BLAST PAC"）
```

- 同時供應 `CruPickupGump`（拾取橫幅）與 `WeaselGump`（軍火商列表），確保同一武器在拾取與商店中名稱 100% 一致。
- `WeaponInfo::_name` 本身在引擎記憶體中維持英文不變，僅於建立 `TextWidget` 時呼叫 `Localization::translate("weapon", name)`。

### D5. 引擎與介面文字（`ui`）

```text
context = ui                           （沿用 U8 的 Localization::uiText(english, fontnum)）
```

- 涵蓋 `ComputerGump`（`"<MORE>"`）、`WeaselGump`（確認問句與 `Credits:{num}` / `Cost:{num}` / `Purchased:{num}` / `Owned:{num}` 標籤，或對應 `ui` 標籤）、以及 Phase 5 圖片型介面覆蓋文字（主選單 6 項、難度標題與 4 級、離開確認問句與 Yes/No、Weasel 按鈕 Buy/Ammo/Weapons/Exit/Yes/No）。

### D6. 不變條件與 Fallback（同 U8 ADR-001 D4/D5）

- Usecode string heap、`WeaponInfo::_name`、存檔內任何字串一律保持英文原文。
- 查表 MISS、英文不符（`SOURCE-MISMATCH`）、`.mo` 不存在或損毀、或 CJK 字型載入失敗 → **一律安全退回原版英文**，絕不出現亂碼或當機。
