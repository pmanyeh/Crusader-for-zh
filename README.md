# Crusader 雙作正體中文化 & 現代操控改良計畫

**Crusader: No Remorse（《十字軍：義無反顧》）＆ Crusader: No Regret（《十字軍：絕不後悔》）**  
基於 [ScummVM](https://www.scummvm.org/) `ultima8` 引擎的**零修改原始檔正體中文化（Presentation-Time Localization）**、**現代鍵鼠與雙搖桿操控**、**平滑鏡頭**與**可開關輔助功能**專案。

> 配套 ScummVM 引擎原始碼分支：[`pmanyeh/scummvm` (`crusader-zh-tw-dev`)](https://github.com/pmanyeh/scummvm/tree/crusader-zh-tw-dev)（維持 100%《創世紀 8：異教徒》相容、不改動任何存檔二進位格式）。  
> **測試夥伴請先閱讀：** [**詳細安裝、GOG 遊戲檔準備、操作教學與常見問題指南 (`docs/TESTER_GUIDE_ZH.md`)**](docs/TESTER_GUIDE_ZH.md)

## 實機畫面預覽

| 《十字軍：義無反顧》16:9 寬螢幕＋小地圖 | 《十字軍：絕不後悔》16:9 寬螢幕＋中文 HUD |
|---|---|
| ![No Remorse 寬螢幕實機](docs/images/01-widescreen-hud.png) | ![No Regret 寬螢幕實機](docs/images/03-regret-widescreen.png) |

| 45° 科幻戰術大地圖 | 正體中文選單與 ScummVM 即時引擎設定 |
|---|---|
| ![45° 科幻戰術大地圖](docs/images/04-tactical-map.png) | ![正體中文主選單](docs/images/05-chinese-menu.png) |

**即時過場影片畫質增強（`hq_movies`，原版 50% 黑色掃描線 vs v1.0.0 實機同格對比）：**

![過場影片畫質增強同格對比](docs/images/02-fmv-compare.png)

---

## 專案特色

### 1. 雙作 100% 完整正體中文化（合計 2,302 / 2,302 條）
- **零修改原始遊戲檔**：不修補 GOG／原版 CD 的任何 `.flx`、`.dat`、`.flic` 檔案，純於渲染階段透過 `.mo` 翻譯目錄即時呈現正體中文。
- **零存檔汙染**：所有中文字串僅用於顯示，存檔二進位格式與原版 ScummVM 100% 互通（可隨時在中／英文介面之間切換載入同一個存檔）。
- **高解析度中文字層（`hd_text`）**：於視窗原生解析度繪製清晰中文字體（預設搭配 [jf open 粉圓字型](https://justfont.com/huninn/) `jf-openhuninn-2.1.ttf`），同時保留遊戲原味像素美術。
- **全面涵蓋所有文字介面**：
  - *Crusader: No Remorse*（V1.21）：**1,288 / 1,288（100%）** — 全過場影片字幕、反抗軍基地與任務電腦終端、DataLink 目標、語音信箱、Weasel 軍火商、拾取提示、主選單／難度選單／按鈕中文覆蓋。
  - *Crusader: No Regret*（V1.06）：**1,014 / 1,014（100%）** — 同步修正 ScummVM 上游 IFF 2-byte 對齊 Bug（找回 107 句遺漏字幕），完整涵蓋雙作共用術語與全任務文本。
- **統一術語表**：165 條核定雙作共用權威譯名收錄於 [`localization/zh_TW/authority.tsv`](localization/zh_TW/authority.tsv)。

### 2. 現代操控、搖桿支援與體驗改良（皆可即時開關）
所有新增功能均已整合進 ScummVM 的 **「遊戲選項 → 引擎」**（遊戲中隨時按 `Ctrl+F5 → 選項 → 引擎` 即可即時切換，完全不需重啟）：

| ScummVM 引擎選項 | 設定鍵名 | 預設 | 說明 |
|---|---|:-:|---|
| **繁體中文翻譯** | `localization_zh_tw` | 開 | 啟用／停用正體中文翻譯顯示 |
| **高解析中文字** | `hd_text` | 開 | 於視窗原生解析度繪製銳利中文字 |
| **現代操控模式** | `modern_controls` | 開 | WASD 自由移動、16 向滑鼠／右搖桿瞄準、防中文輸入法攔截、沿牆滑走、游標優先互動與反抗軍 NPC 一鍵對話 |
| **平滑鏡頭跟隨** | `smooth_camera` | 開 | 搭配「鏡頭跟隨 Silencer」，採 30Hz 同頻等角 `(u, v, z)` 阻尼平滑，消除水平移動上下抖動與高更新率螢幕重影 |
| **介面方向鍵導航** | `ui_dpad_nav` | 開 | 密碼鎖與軍火商（Weasel）介面支援十字鍵／方向鍵焦點跳轉與搖桿 A 鍵點擊 |
| **狀態列顯示武器與物件名稱** | `hud_item_name` | 開 | 在畫面下方狀態列的武器與道具欄上方即時顯示中文名稱 |
| **寬螢幕模式 16:9 / 16:10** | `widescreen` | 開 | 採 Hor+ 真寬螢幕左右視野擴展（1:1 正方形像素零變形；16:9 為 `854×480`／`1280×720`、16:10 為 `768×480`／`1152×720`），全介面置中與過場黑邊自動適配，支援即時切換 |
| **戰術地圖與小地圖雷達** | `tactical_map` | 開 | 45° 等角科幻藍圖右上角半透明雷達＋獨立完整戰術大地圖，具牆壁／關門真視線遮擋迷霧與外部 sidecar 記錄（零存檔汙染） |
| **地圖雷達顯示敵我訊號** | `tactical_map_radar` | 開 | 於戰術地圖上顯示偵測半徑內的活體敵人／砲塔紅點與友方 NPC 綠點 |
| **地圖全圖顯示／關閉迷霧** | `tactical_map_reveal` | 關 | 顯示整層關卡地形藍圖（亦可在大地圖介面內按 `F` / `Y` 一鍵切換迷霧或全圖） |
| **密技：無敵模式** | `cheat_invincible` | 關 | 純執行期判定（不寫入存檔），免疫敵人火力、陷阱、爆炸與腳本扣血 |
| **密技：無限彈藥與能量** | `cheat_infinite_ammo` | 關 | 實彈與能量武器射擊不扣彈藥／能量，護盾吸收傷害不消耗能量 |
| **密技：軍火商免費購物** | `cheat_free_shop` | 關 | 僅適用於《十字軍：義無反顧》Weasel 商店，無視信用點餘額免費購買武器與彈藥 |
| **密技：道具無限使用** | `cheat_infinite_items` | 關 | 醫療包、能量電池、炸彈、蜘蛛機器人等消耗品使用後不減少數量 |

---

## 現代操控按鍵配置（`crusader_modern`）

### 鍵盤與滑鼠
- **移動與動作**：`WASD` / 方向鍵（8 向移動）｜`Shift`（衝刺）｜`Space`（戰鬥翻滾／短跳）｜`C` / `Ctrl`（蹲下）
- **瞄準與射擊**：滑鼠移動（16 向瞄準）｜左鍵（開火，按住連發）｜右鍵按住（舉槍瞄準＋橫移）｜滾輪 / `Q`（切換武器）
- **互動、地圖與道具**：`E` / `Enter`（游標優先互動／拾取／NPC 對話）｜`G`（拾取周圍物品）｜`R`（切換互動目標）｜`Tab`（開啟／關閉完整戰術地圖）｜`N`（顯示／隱藏右上角小地圖）｜`K`（DataLink 任務目標）｜`1`/`M`（醫療包）｜`2`（能量方塊）｜`3`/`I`（切換道具）｜`4`/`U`（使用道具）｜`B`（引爆炸彈）
- **系統**：`F1` / `F5` / `F7`（快存／存檔／讀檔）｜`Esc`（選單／解除機甲遙控；內建「系統設定」調整音訊與引擎選項可立即生效）｜`Ctrl+F5`（ScummVM 選單與自訂按鍵）

### 搖桿（Xbox / Windows 掌機即插即用）
- **戰鬥與探索**：
  - 左搖桿：8 向移動（內建圓形防飄移死區）｜右搖桿：16 向雙搖桿瞄準
  - `RT`：開火｜`LT`：舉槍瞄準／橫移鎖定｜`LB`：按住衝刺｜`L3`：切換跑步鎖定（鎖定時 HUD 右側顯示提示）｜`B` / `RB`：翻滾／短跳｜`R3`：蹲下
  - `A`：一鍵互動／拾取／與 NPC 對話｜`X`：使用目前道具｜`Y`：引爆炸彈（DET PAC）
  - 十字鍵 上／下：切換上一把／下一把武器｜十字鍵 左／右：切換上一個／下一個道具
  - `Back` / `View`：**短按**開啟完整戰術地圖｜**長按**開啟 DataLink｜`Start` / `Menu`：遊戲選單／解除機甲遙控
- **完整戰術地圖介面**：
  - 平移：滑鼠拖曳 / `WASD` / 方向鍵 / 左搖桿 / 十字鍵｜縮放：滾輪 / `+` `-` / `LB` `RB`｜置中主角：`C` / `Space` / `L3`｜切換迷霧／全圖：`F` / `Y`｜開關小地圖：`H` / `X`｜開關雷達訊號：`R` / `R3`｜關閉：`Tab` / `Esc` / `Back` / `B`
- **密碼鎖 & 軍火商介面**：
  - 十字鍵／左搖桿：移動焦點或切換商品｜`A`：點擊確認｜`B` / `Y`：取消／離開｜`LB`：軍火商切換武器／彈藥分頁

> **Windows 掌機顯示提示**：若在 Windows 11 掌機上使用 `gfx_mode=opengl` 遇到全螢幕閃屏，於 `scummvm.ini` 的 `[scummvm]` 區塊設定 `fullscreen=false`、`window_maximized=true`、`vsync=true` 即可保留高解析中文字且穩定無閃爍。

---

## 開發進度里程碑

| 階段 | 狀態 | 內容摘要 | 報告 |
|---|:-:|---|---|
| **Phase 0** | 完成 | 建置環境、GOG 解包工具、雙作與 U8 偵測基準 | [P0-baseline.md](docs/reports/P0-baseline.md) |
| **Phase 1** | 完成 | Usecode / FLICS / 字型全面清查與架構決策（ADR-001 / 002） | [P1-text-surface-audit.md](docs/reports/P1-text-surface-audit.md) |
| **Phase 2** | 完成 | Crusader 本地化基礎、HD 文字層與 4 字型 CJK 覆蓋 | [P2-localization-cjk-foundation.md](docs/reports/P2-localization-cjk-foundation.md) |
| **Phase 3** | 完成 | 過場字幕、終端機、拾取、軍火商核心掛點與 0 CJK 存檔驗證 | [P3-core-poc.md](docs/reports/P3-core-poc.md) |
| **Phase 4** | 完成 | 純 Python 抽取／編譯／檢查／進度工具鏈與 165 條權威術語檔 | [P4-toolchain-and-authority.md](docs/reports/P4-toolchain-and-authority.md) |
| **Phase 5** | 完成 | 主選單、難度選單、Weasel 按鈕中文覆蓋與上游 IFF 字幕修復 | [P5-bitmap-ui.md](docs/reports/P5-bitmap-ui.md) |
| **Phase 6A** | 完成 | *No Remorse* 全部 25 檔 **1,288 / 1,288（100%）** 譯完零缺字 | [P6A-remorse-translation.md](docs/reports/P6A-remorse-translation.md) |
| **Phase 6B** | 完成 | *No Regret* 全部 19 檔 **1,014 / 1,014（100%）** 譯完零缺字 | [P6B-regret-translation.md](docs/reports/P6B-regret-translation.md) |
| **Phase 6C** | 完成 (v4) | 現代鍵鼠與雙搖桿操控、L3 跑步鎖定、搖桿隱藏游標、可跨過敵方屍體、Hor+ 寬螢幕、動態 HD 中文字、45° 科幻戰術地圖（真視線迷霧＋雷達＋大圖）、介面導航、HUD 名稱、即時音訊同步與四項密技開關 | [P6C-modern-controls.md](docs/reports/P6C-modern-controls.md) |
| **Phase 7** | 完成 | 13/13 自動化回歸矩陣（跨語系存檔互通、Fail-Open、U8 零回歸）、Windows Release x64 可攜包封裝與煙霧驗證、Linux / macOS 打包腳本與 GitHub Actions CI | [P7-release-packaging.md](docs/reports/P7-release-packaging.md) |

---

## 目錄結構

```text
.
├── CRUSADER_CHINESE_LOCALIZATION_MASTER_PLAN.md  # 整體技術計畫書
├── docs/
│   ├── HANDOFF.md                                # 最新開發狀態與交接備忘
│   ├── architecture/                             # ADR 架構決策文件
│   ├── research/                                 # 雙作文字面盤點
│   └── reports/                                  # 各階段驗證報告（P0 ~ P6C）
├── localization/zh_TW/
│   ├── authority.tsv                             # 雙作共用權威術語表（165 條）
│   ├── remorse/                                  # No Remorse PO 譯文（25 檔，1,288 條）
│   └── regret/                                   # No Regret PO 譯文（19 檔，1,014 條）
└── tools/
    ├── setup/prepare_gog_data.py                 # GOG 版 GAME.GOG 光碟映像唯讀解包工具
    ├── extract/cru_extract.py                    # Usecode / FLICS / 武器文本抽取工具
    ├── catalog/                                  # PO 檢查、進度統計與 .mo 編譯器
    ├── validate/                                 # 字型缺字檢查與存檔 0 CJK 驗證工具
    ├── diagnostics/                              # Crusader Usecode 反組譯與 FLIC 檢查工具
    ├── build/                                    # Windows Debug / Release x64 編譯腳本
    └── automation/startup_check.ps1              # 自動化啟動煙霧測試腳本
```

---

## 開發與建置指令速查

### 1. 準備個人合法遊戲資料（不修改原始安裝目錄）
```powershell
python tools\setup\prepare_gog_data.py --help
```

### 2. 翻譯品質檢查、缺字驗證與編譯 `.mo`
```powershell
# 檢查雙作 PO 格式、變數預留字與術語一致性
python tools\catalog\cru_catalog.py check both

# 查看翻譯進度統計
python tools\catalog\progress.py

# 編譯雙作正體中文 .mo 檔案
python tools\catalog\po_compile.py -o private_test\extra\remorse_zh_TW.mo zh_TW localization\zh_TW\remorse
python tools\catalog\po_compile.py -o private_test\extra\regret_zh_TW.mo  zh_TW localization\zh_TW\regret

# 驗證字型涵蓋率（確保 0 缺字）
python tools\validate\font_coverage.py private_test\extra\jf-openhuninn-2.1.ttf localization\zh_TW

# 驗證存檔 0 CJK（確保無汙染原版存檔格式）
python tools\validate\save_text_check.py private_test\saves\remorse private_test\saves\regret

# 執行 Phase 7 全套 13 項自動化回歸驗證矩陣
powershell -NoProfile -ExecutionPolicy Bypass -File tools\validate\run_p7_matrix.ps1 -BuildType Release

# 封裝 Windows Release x64 可攜發布包（含煙霧測試）
powershell -NoProfile -ExecutionPolicy Bypass -File tools\package\make_package.ps1 -Version v1.0.0 -SmokeTest
```

### 3. 編譯 ScummVM（Windows MSVC + vcpkg x64）
將 [`pmanyeh/scummvm`](https://github.com/pmanyeh/scummvm) 的 `crusader-zh-tw-dev` 分支檢出至 `scummvm-src/` 後執行：
```powershell
# Debug 開發版
cmd /c "tools\build\build_dev.bat"

# Release 正式版
cmd /c "tools\build\build_release.bat"
```

---

## 法律聲明與授權

- 本專案**不包含**任何《Crusader: No Remorse》或《Crusader: No Regret》原版遊戲素材、音樂、影片或執行檔；請自行於 GOG.com 或合法管道購買原版遊戲。
- 搭配使用的中文字型 **jf open 粉圓（jf-openhuninn-2.1）** 採用 [SIL Open Font License 1.1](https://scripts.sil.org/OFL)。
- ScummVM 引擎原始碼改動遵循 **GNU General Public License v3.0 or later (GPL-3.0-or-later)**。
