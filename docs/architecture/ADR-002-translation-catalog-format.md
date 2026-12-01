# ADR-002 — Crusader Translation Catalog Format & Dual-Game Layout

**狀態：** Accepted（Phase 1，2026-12-01）  
**依據：** [ADR-001-translation-identity.md](ADR-001-translation-identity.md)、Ultima VIII `ADR-002`

---

## 決策

### 1. 原始檔與執行檔格式（與 Ultima VIII 完全相容）
- **原始翻譯檔**：標準 **gettext PO（UTF-8）**，便於版本控管、審查、Poedit 編輯與自動化檢查。
  - `msgctxt`：對應 ADR-001 的 context（`movie 01A:105`、`computer`、`datalink`、`weapon`、`ui`）
  - `msgid`：英文原文或 `{num}` 句型（保留 `^`、`*` 控制字元與結尾空白）
  - `msgstr`：正體中文譯文
  - `#.`：抽取工具自動附註上下文（所屬 Usecode class / 影片檔名 / 影格編號 / 前後句提示）
- **執行期編譯檔**：標準 **gettext MO**，沿用 `TranslationCatalog` 零改動讀取：
  - *Crusader: No Remorse*：`remorse_zh_TW.mo`（`localization_file` 未設定時自動依 `GAME_IS_REMORSE` 預設）
  - *Crusader: No Regret*：`regret_zh_TW.mo`（`localization_file` 未設定時自動依 `GAME_IS_REGRET` 預設）
  - *Ultima VIII: Pagan*：維持 `u8_zh_TW.mo`（100% 向後相容）
- MO 內英文 key 採 CP437 / Latin-1 byte 編碼（Phase 1 實證雙作字幕與終端機文字皆為純 ASCII 0x20–0x7E，無特殊高位元組），譯文採 UTF-8。

### 2. 雙作 PO 分檔結構

```text
localization/zh_TW/
├── authority.tsv                  # 雙作共用權威術語檔（勢力、人物、武器、物品、系統詞）
├── remorse/
│   ├── flics/                     # 依任務編號分檔（m01.po .. m15.po, weasel.po, misc.po）
│   ├── computer/                  # TEXTFILE.po, TEXTFIL1.po, TEXTFIL2.po, DATALINK.po, VMAIL.po, misc.po
│   └── ui/                        # weapons.po, ui.po
└── regret/
    ├── flics/                     # 依任務編號分檔（m01.po .. m10.po, anim.po）
    ├── computer/                  # TEXTFILE.po, TEXTFIL1.po, TEXTFIL2.po, TEXTFIL3.po, DATALINK.po, misc.po
    └── ui/                        # weapons.po, ui.po
```

- 兩作各自獨立編譯成 `remorse_zh_TW.mo` 與 `regret_zh_TW.mo`，避免同名影片（例如兩作都有 `01A`、`04D`）或相同武器差異造成互相干擾。
- 兩作共享同一份 `localization/zh_TW/authority.tsv`，確保共通名詞（Silencer、WEC、Resistance、BlastPac、DataLink、BA-40、SG-A1 等）與口吻在系列前後作 100% 統一。

### 3. 譯文品質自動檢查規則（於 Phase 4 實作於 `cru_catalog.py check`）
1. **控制符號守恆**：`computer` 譯文若原句含 `^` / `*`，檢查是否誤刪或出現不合法控制碼；`{num}` 佔位符數量必須與 `msgid` 完全相同。
2. **權威檔術語檢查**：對照 `authority.tsv` 檢查核定專有名詞是否一致。
3. **字型覆蓋檢查**：確保所有譯文字元皆存在於預設 CJK 字型（`Cubic_11.ttf` / `jf-openhuninn-2.1.ttf`），0 缺字。
4. **確定性抽取與合併**：重新執行 `cru_catalog.py update` 僅更新來源差異，絕不覆蓋既有譯文。
