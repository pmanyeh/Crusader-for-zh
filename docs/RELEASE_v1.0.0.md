# 《十字軍：義無反顧》＆《十字軍：絕不後悔》雙作正體中文版＋現代化改良 v1.0.0

**Crusader: No Remorse（V1.21）＆ Crusader: No Regret（V1.06）**  
基於 [ScummVM](https://www.scummvm.org/) `ultima8` 引擎打造，提供**零修改原始檔正體中文化**、**現代鍵鼠與雙搖桿操控**、**真寬螢幕**、**即時影片畫質增強**、**45° 科幻戰術地圖**與多項原版／上游引擎 Bug 修復。**雙作皆已完成實機從頭完整通關驗證，並通過 Windows、macOS（Apple Silicon）與 Linux 三平台實機測試。**

> ⚠️ **版權聲明**：本發布包僅包含改進版 ScummVM 執行檔、正體中文翻譯檔與開源字型，**不包含任何原版遊戲檔案**。玩家須自行準備合法持有之原版 CD 或 GOG 版遊戲資料（內附 `tools/prepare_gog_data.py` 可協助安全解包 `GAME.GOG`）。

![《十字軍：義無反顧》16:9 真寬螢幕實機畫面、中文 HUD 與右上角 45° 雷達小地圖](https://raw.githubusercontent.com/pmanyeh/Crusader-for-zh/main/docs/images/01-widescreen-hud.png)

---

## ✨ 主要特色

### 1. 雙作 100% 完整正體中文化（零改檔、零存檔汙染）
- **《十字軍：義無反顧》（No Remorse）**：**1,288 / 1,288（100%）**
- **《十字軍：絕不後悔》（No Regret）**：**1,014 / 1,014（100%）**（同步修復上游 IFF 字幕 2-byte 對齊 Bug，補回 107 句遺漏字幕）
- 雙作合計 **2,302 條**，全面涵蓋真人過場字幕、電腦終端、DataLink 目標、語音信箱、Weasel 軍火商、拾取提示與選單按鈕，並以 165 條權威術語表統一譯名。
- **高解析度中文字層（`hd_text`）**：搭配開源「jf open 粉圓字型」，於視窗原生解析度繪製清晰中文字，縮放視窗或切換全螢幕自動重建字型，完全不破壞原版像素畫風。
- **存檔 100% 原版互通**：翻譯僅於顯示層生效，不寫入任何中文字元至存檔，隨時可於中／英文之間自由切換載入同一進度。

![《十字軍：絕不後悔》16:9 真寬螢幕、高解析中文字 HUD 與雷達小地圖](https://raw.githubusercontent.com/pmanyeh/Crusader-for-zh/main/docs/images/03-regret-widescreen.png)

### 2. 即時過場影片畫質增強（`hq_movies`，預設開啟）
- 針對 1995～1996 年 258 支過場與 DataLink 通訊影片，於播放時即時處理（零額外容量、不改動原始 `.AVI`）：
  - **移除 50% 黑色掃描線**，亮度與縱向細節直接還原。
  - **動作感知時域降噪**（含切鏡偵測零殘影）＋ **4×4 去方塊** ＋ **亮度導向 YCoCg 色度修復** ＋ **2× 斜線邊緣導向平滑** ＋ **無光暈純亮度 CAS 銳化**，直接輸出至視窗高清解析度。
  - 修正開高解析度模式（`usehighres=true`）時全螢幕過場縮水的問題，自動等比例撐滿高度。
  - 支援影片播放中按 `Ctrl + F5 → 選項 → 引擎` 即時開關對比原版畫質。

![一、二代過場影片原版掃描線 vs v1.0.0 即時畫質增強（hq_movies）同格對比](https://raw.githubusercontent.com/pmanyeh/Crusader-for-zh/main/docs/images/02-fmv-compare.png)

### 3. 現代鍵鼠、雙搖桿與掌機體驗（皆可即時開關）
- **鍵鼠現代操控**：`WASD` 自由移動、滑鼠 16 向瞄準、左鍵連發、右鍵舉槍橫移、`E` 一鍵互動／拾取／NPC 對話、防中文輸入法（IME）攔截。
- **手把／掌機即插即用**：雙類比搖桿（含圓形防飄移死區）、`L3` 切換跑步鎖定、偵測搖桿自動隱藏游標、密碼鎖與軍火商十字鍵／搖桿原生操作。
- **真寬螢幕（`widescreen`）**：Hor+ 16:9 / 16:10 視野擴展，1:1 正方形像素零拉伸。
- **45° 科幻戰術地圖與小地圖雷達（`tactical_map`）**：右上角半透明藍圖雷達＋獨立戰術大地圖，具真視線探索迷霧，進度另存於獨立 sidecar 檔（不汙染存檔）。
- **貼心改良**：30Hz 平滑鏡頭（`smooth_camera`）、狀態列顯示武器／物件名稱（`hud_item_name`）、可跨過敵方屍體（`passable_corpses`），並內附四項預設關閉之純執行期密技（無敵、無限彈藥與能量、軍火商免費購物、道具無限使用）。

![45° 科幻戰術大地圖介面（含圖例、雷達與搖桿快捷列）](https://raw.githubusercontent.com/pmanyeh/Crusader-for-zh/main/docs/images/04-tactical-map.png)

![正體中文遊戲主選單按鈕覆蓋](https://raw.githubusercontent.com/pmanyeh/Crusader-for-zh/main/docs/images/05-chinese-menu.png)

![ScummVM 繁中引擎選項總覽（全改良功能與密技皆可即時開關）](https://raw.githubusercontent.com/pmanyeh/Crusader-for-zh/main/docs/images/06-engine-options.png)

### 4. 雙作實機通關過程修復之關鍵引擎 Bug
- 修復《絕不後悔》`Xxan` 過場影片色偏異常（全 97 支 AVI 色彩恢復正常）。
- 修復《絕不後悔》蜘蛛地雷無限掉落／存檔閃退／放置後不動，以及無敵狀態跳入無底洞卡死凍結。
- 修復《絕不後悔》電梯關門誤播殘留慘叫聲（修正 `ASFX` 20-byte 檔頭長度，一次修好 53 個異常音效）。
- 修復《絕不後悔》連續過場動畫疊播與電腦終端未等待關閉的問題。
- 修復雙作使用 DataLink 後底部 HUD 消失，以及通關播完人員清單後按 `ESC` 卡死黑畫面的問題。
- 《絕不後悔》聖誕節音樂彩蛋（`always_christmas`）改為預設關閉、可隨時開關，並自動還原卡在聖誕曲的既有存檔。

---

## 📦 下載與校驗（v1.0.0）

| 平台 | 檔案 | 大小 | SHA-256 |
|---|---|---:|---|
| **Windows 10/11 (x64)** | `Crusader-ZH-TW-v1.0.0-Win64.zip` | 131.60 MB | `595043f92300de0ff0cca80a6bb9406e9150f3cc6149af3b99a782261451e130` |
| **macOS Apple Silicon (M1–M4 / arm64)** | `Crusader-ZH-TW-v1.0.0-macOS-arm64.zip` | 108.45 MB | `b09a965da689f75cac42299cf0383e372132f806755cf0c18d4d11999593816d` |
| **Linux (x86_64, Ubuntu 24.04+ / WSL2)** | `Crusader-ZH-TW-v1.0.0-Linux-x86_64.tar.gz` | 56.51 MB | `27bce1f01047ec0bfc2f3f9447ae173e2f22d8dd3d03aa2f321514b01472c5bd` |

---

## 🚀 安裝與遊戲檔案放置說明（必看！）

### 步驟一：解壓縮
將下載好的壓縮檔解壓到任意可寫入的資料夾（**請勿放在 `Program Files` 等系統唯讀目錄**）。

### 步驟二：放入原版遊戲檔案（⚠️ 切勿多包一層資料夾！）
請將合法取得之原版遊戲內容複製到 `games/remorse/`（一代）與 `games/regret/`（二代）。  
**最常見的啟動失敗原因是「多包了一層資料夾」**，請務必對照下方正確結構：

```text
✅ 正確目錄結構（games/remorse/ 與 games/regret/ 底下直接看得到四個資料夾）：
Crusader-ZH-TW-v1.0.0-.../
├── games/
│   ├── remorse/                   ← 一代《十字軍：義無反顧》
│   │   ├── FLICS/
│   │   ├── SOUND/
│   │   ├── STATIC/
│   │   └── USECODE/
│   │       └── EUSECODE.FLX
│   └── regret/                    ← 二代《十字軍：絕不後悔》
│       ├── FLICS/
│       ├── SOUND/
│       ├── STATIC/
│       └── USECODE/
│           └── EUSECODE.FLX
├── saves/
├── extra/
├── themes/
├── scummvm.ini
└── Launch-NoRemorse.* / Launch-NoRegret.* / Launch-ScummVM.*
```

```text
❌ 常見錯誤（會跳出「找不到遊戲目錄 / 遊戲目錄錯誤」）：
games/remorse/remorse/USECODE/...   ← 多包了一層同名資料夾！
games/regret/remorse/USECODE/...    ← 不小心把一代拖進二代資料夾裡！
games/remorse/GAME.GOG              ← GOG 版尚未解包，請先用 tools/prepare_gog_data.py 解包！
```

> **GOG 版解包教學**：若你的 GOG 安裝目錄裡是 `GAME.GOG`（光碟映像檔）而不是直接看得到 `FLICS / SOUND / STATIC / USECODE`，請執行套件內附的小工具（不改動原 GOG 資料夾）：
> ```bash
> # Windows (PowerShell / CMD) 或 macOS / Linux (python3)
> python tools/prepare_gog_data.py --game remorse --src "<你的 GOG 一代安裝路徑>" --dst "games/remorse"
> python tools/prepare_gog_data.py --game regret  --src "<你的 GOG 二代安裝路徑>" --dst "games/regret"
> ```

### 步驟三：依平台啟動

#### 🪟 Windows 10 / 11 (x64 / Windows 掌機)
- 雙擊 **`Launch-NoRemorse.bat`**（直進一代）、**`Launch-NoRegret.bat`**（直進二代）或 **`Launch-ScummVM.bat`**（開啟繁中啟動器）。
- 若 Windows 11 跳出「已被貴組織的 Device Guard 原則封鎖」（錯誤碼 `1073751882`），原因是出廠預載的「智慧應用程式控制（Smart App Control）」阻擋未購買商業憑證的開源執行檔，詳見包內 `README_安裝與使用說明.txt` 第六節 Q1。

#### 🍎 macOS（Apple Silicon M1～M4）
1. **首次啟動前**：開啟「終端機（Terminal）」，切換到解壓資料夾並執行一次以下命令解除 macOS 未簽章下載隔離：
   ```bash
   cd "<你的解壓資料夾路徑>"
   xattr -cr .
   ```
2. 雙擊 **`Launch-NoRemorse.command`**、**`Launch-NoRegret.command`** 或 **`Launch-ScummVM.command`** 即可開始遊戲。
   *(請透過 `.command` 啟動，它會自動帶入隨附的 `scummvm.ini`、`games/` 與 `saves/` 相對路徑；若只直接雙擊 `.app`，需自行在 ScummVM 介面中「新增遊戲」指定路徑。)*

#### 🐧 Linux (x86_64 / Ubuntu 24.04+ / WSL2)
1. 確認已安裝基礎執行期套件（Ubuntu / Debian）：
   ```bash
   sudo apt-get update && sudo apt-get install -y \
     libsdl2-2.0-0 libsdl2-net-2.0-0 libfreetype6 libfribidi0 \
     libpng16-16t64 libjpeg-turbo8 zlib1g libflac12t64 \
     libvorbisfile3 libogg0 libfluidsynth3 libcurl4t64 libbz2-1.0
   ```
2. 執行 `./launch-remorse.sh`、`./launch-regret.sh` 或 `./launch-scummvm.sh`（WSLg 環境會自動啟用 Wayland 避免雙游標）。

---

## 🔗 相關連結
- 配套 ScummVM 引擎原始碼：[`pmanyeh/scummvm` (`crusader-zh-tw-dev` @ `c48c0b11c8`)](https://github.com/pmanyeh/scummvm/tree/crusader-zh-tw-dev)
- 完整說明書與鍵鼠／搖桿按鍵對照表：壓縮包內 `README_安裝與使用說明.txt`（[docs/TESTER_GUIDE_ZH.md](TESTER_GUIDE_ZH.md)）
- 詳細更新日誌：[package/CHANGELOG.md](../package/CHANGELOG.md)
