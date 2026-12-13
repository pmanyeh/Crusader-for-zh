# 十字軍 雙作正體中文版 v1.0.0 — 安裝與使用說明（Windows / macOS / Linux）

歡迎使用 *Crusader: No Remorse*（《十字軍：義無反顧》）與 *Crusader: No Regret*（《十字軍：絕不後悔》）正體中文＆現代操控 **v1.0.0 正式可攜版**！

本發布包已通過雙作從頭至尾完整實機通關驗證，內附客製 Release 版 ScummVM 引擎（已修復多項 ScummVM 上游《絕不後悔》影片色彩、音效、過場、蜘蛛地雷與 DataLink 問題）、雙作 **100% 正體中文翻譯檔（2,302 / 2,302）**、高解析粉圓中文字型（`jf-openhuninn-2.1.ttf`）與全語系 ScummVM 現代介面字型。

---

## 一、事前準備

1. **對應平台的 v1.0.0 可攜包**：
   - **Windows x64**：`Crusader-ZH-TW-v1.0.0-Win64.zip`
   - **macOS（Apple Silicon M1～M4）**：`Crusader-ZH-TW-v1.0.0-macOS-arm64.zip`
   - **Linux x86_64**：`Crusader-ZH-TW-v1.0.0-Linux-x86_64.tar.gz`
2. **個人合法遊戲資料**（二擇一或兩代皆可）：
   - GOG.com 購買的 *Crusader: No Remorse*（V1.21）與／或 *Crusader: No Regret*（V1.06）
   - 原版 DOS 光碟安裝資料

> 本發布包**不包含**原版受版權保護的遊戲資料，且採用「零修改原始檔（Presentation-Time Localization）」架構，絕不會更動你的原始 GOG 目錄或汙染原版存檔格式（中／英文存檔完全互通，亦可在 Windows / macOS / Linux 三平台間直接互相複製續玩）。

---

## 二、各平台安裝與首次啟動步驟

### 1. Windows（桌機／筆電／Windows 掌機）
1. 若 ZIP 檔是從網路下載，先對壓縮檔 **按右鍵 → 內容**，若底部出現 **「解除封鎖」** 請勾選並按確定。
2. **完整解壓縮**到任意資料夾（例如 `C:\Games\Crusader-ZH-TW-v1.0.0-Win64\`），請勿直接在 ZIP 預覽視窗內雙擊 `.bat`。
3. 依下方「步驟三」將遊戲檔放入 `games\remorse\` 與／或 `games\regret\`。
4. 雙擊任一啟動器開始遊玩：
   - **`Launch-NoRemorse.bat`**：直接進入《十字軍：義無反顧》
   - **`Launch-NoRegret.bat`**：直接進入《十字軍：絕不後悔》
   - **`Launch-ScummVM.bat`**：開啟 ScummVM 中文啟動器（可切換遊戲與調整設定）

---

### 2. macOS（Apple Silicon：M1 / M2 / M3 / M4）
> 本版已內包全部動態函式庫（含 `SDL2`、`SDL3`、`FreeType`、`FriBiDi`、`libpng`、`libjpeg`），**不需安裝 Homebrew** 即可獨立執行。

1. 雙擊解壓 `Crusader-ZH-TW-v1.0.0-macOS-arm64.zip`（例如解到桌面或 `~/Games/Crusader-ZH-TW-v1.0.0-macOS-arm64`）。
2. **首次解除 macOS 隔離屬性（重要！）**：
   因本軟體為開源社群自編、未向 Apple 購買付費開發者憑證，macOS Gatekeeper 預設會擋下「已損毀／無法驗證開發者」。請打開「終端機（Terminal）」，輸入下面指令（將路徑換成你的解壓資料夾）執行一次即可：
   ```bash
   cd ~/Downloads/Crusader-ZH-TW-v1.0.0-macOS-arm64
   xattr -cr .
   ```
3. 依下方「步驟三」將遊戲檔放入 `games/remorse/` 與／或 `games/regret/`。
4. 雙擊以下任一啟動檔即可遊玩（若出現權限提示請按允許）：
   - **`Launch-NoRemorse.command`**：直接進入《十字軍：義無反顧》
   - **`Launch-NoRegret.command`**：直接進入《十字軍：絕不後悔》
   - **`Launch-ScummVM.command`**：開啟 ScummVM 中文啟動器

---

### 3. Linux（x86_64 桌面 / SteamOS / WSL2 Ubuntu）
1. 解壓縮發布包：
   ```bash
   tar -xzf Crusader-ZH-TW-v1.0.0-Linux-x86_64.tar.gz
   cd Crusader-ZH-TW-v1.0.0-Linux-x86_64
   ```
2. 若系統為精簡版 Linux（如剛裝好的 Ubuntu / WSL2），請確認已安裝基本執行期函式庫：
   ```bash
   sudo apt-get update && sudo apt-get install -y \
     libsdl2-2.0-0 libsdl2-net-2.0-0 libfreetype6 libfribidi0 \
     libpng16-16t64 libjpeg-turbo8 zlib1g libflac12t64 libvorbisfile3 \
     libfluidsynth3 libcurl4t64 libgl1
   ```
   （不同發行版套件尾碼如 `t64` 可能略有差異，請依系統 `apt`／`dnf`／`pacman` 對應名稱安裝。）
3. 依下方「步驟三」將遊戲檔放入 `games/remorse/` 與／或 `games/regret/`。
4. 執行啟動腳本：
   - **`./launch-remorse.sh`**：直接進入《十字軍：義無反顧》
   - **`./launch-regret.sh`**：直接進入《十字軍：絕不後悔》
   - **`./launch-scummvm.sh`**：開啟 ScummVM 中文啟動器
   > 註：在 Windows **WSL2 / WSLg** 環境下，啟動腳本會自動切換 `SDL_VIDEODRIVER=wayland` 以正常隱藏系統鼠標；原生 Linux 桌面不受影響。

---

## 三、放入原版遊戲檔案

### 情況 A：你已經有解包好的遊戲資料夾（散檔）
直接將檔案複製進對應資料夾，並**確認資料夾層級完全正確**（最常見錯誤是多包了一層資料夾！）：

- **《十字軍：義無反顧 (No Remorse)》** 放到 `games/remorse/`：
  ```text
  games/remorse/
  ├── flics/       (過場影片與字幕)
  ├── sound/       (音樂與音效)
  ├── static/      (地圖、貼圖、劇本資料)
  └── usecode/
      └── eusecode.flx   ← 必須在這個位置！
  ```
- **《十字軍：絕不後悔 (No Regret)》** 放到 `games/regret/`：
  ```text
  games/regret/
  ├── flics/
  ├── sound/
  ├── static/
  └── usecode/
      └── eusecode.flx   ← 必須在這個位置！
  ```
> 注意：請勿變成 `games/remorse/remorse/usecode/eusecode.flx`。

### 情況 B：你只有 GOG 安裝目錄（內含 `GAME.GOG` 映像檔）
GOG 版把過場影片與字幕放在 `GAME.GOG` 光碟映像檔內，而把更新後的 V1.21 / V1.06 檔案放在資料夾裡，**不能只複製資料夾內的散檔**（否則會缺少過場影片與字幕）。

若電腦裝有 Python 3，可使用本發布包內附的唯讀解包腳本 `tools/prepare_gog_data.py`（絕不修改你的 GOG 原資料夾）：
```bash
# 解包《十字軍：義無反顧》(No Remorse)
python3 tools/prepare_gog_data.py --game remorse --src "/你的GOG目錄/Crusader No Remorse" --dst "./games/remorse"

# 解包《十字軍：絕不後悔》(No Regret)
python3 tools/prepare_gog_data.py --game regret  --src "/你的GOG目錄/Crusader No Regret"  --dst "./games/regret"
```
（Windows 請把 `python3` 改為 `python`。）執行成功時會自動驗證 `USECODE/EUSECODE.FLX` 的 MD5 與版本。

> 若沒有 Python，也可用 7-Zip / Keka 開啟 `GAME.GOG` 先解出裡面的 `FLICS`、`SOUND`、`STATIC` 資料夾，**再將 GOG 安裝目錄裡原本的 `STATIC`、`USECODE`、`SOUND` 覆蓋上去**（順序不能顛倒，務必讓修正後的 V1.21 / V1.06 覆蓋光碟舊檔）。

### 情況 C：不想複製檔案，直接指向電腦上既有路徑
開啟 ScummVM 啟動器 → 點選遊戲 → 點右側 **「遊戲選項」→「路徑」**，把遊戲路徑改指到原本已解包好的遊戲資料夾即可。

---

## 四、操作方式一覽（現代操控模式）

### 鍵盤 ＋ 滑鼠
| 功能 | 按鍵 |
|---|---|
| 8 方向自由移動 | `W` `A` `S` `D` 或 方向鍵 |
| 衝刺（奔跑） | 按住 `Shift` |
| 戰鬥翻滾／短跳 | `Space` |
| 蹲下／站起 | `C` 或 `Ctrl` |
| 16 方向瞄準 | 移動滑鼠 |
| 開火（按住連發） | 滑鼠左鍵 |
| 舉槍瞄準＋橫移鎖定 | 按住滑鼠右鍵 |
| 切換武器 | 滑鼠滾輪 或 `Q` |
| 一鍵互動／拾取／與反抗軍 NPC 對話 | `E` 或 `Enter`（游標指到哪優先互動哪裡） |
| 掃地拾取周圍物品 | `G` |
| 切換下一個互動目標 | `R` |
| 開啟／關閉完整戰術地圖 | `Tab` |
| 顯示／隱藏右上角雷達小地圖 | `N` |
| 開啟 DataLink 任務目標 | `K` |
| 醫療包 / 能量方塊 | `1`（或 `M`） / `2` |
| 切換道具 / 使用目前道具 | `3`（或 `I`） / `4`（或 `U`） |
| 引爆已放置的炸彈（DET PAC） | `B` |
| 快存 / 存檔選單 / 讀檔選單 | `F1` / `F5` / `F7` |
| 遊戲選單 / 解除機甲遙控 | `Esc` |
| **ScummVM 即時設定選單（開關功能與密技）** | **`Ctrl + F5`** |
| 切換視窗／全螢幕 | `Alt + Enter`（macOS：`Option + Enter`） |

### 搖桿（Xbox / Windows 掌機 / macOS & Linux 支援之手把）
| 情境 | 功能 | 按鍵 |
|---|---|---|
| **戰鬥與探索** | 8 方向移動（含防飄移死區） | 左類比搖桿 |
| | 16 方向雙搖桿瞄準 | 右類比搖桿 |
| | 開火（按住連發） | `RT`（右板機） |
| | 舉槍瞄準／橫移鎖定 | `LT`（左板機） |
| | 衝刺（按住奔跑） | `LB` |
| | 切換跑步鎖定（再按解除） | `L3`（壓左蘑菇頭） |
| | 戰鬥翻滾／短跳 | `B` 或 `RB` |
| | 蹲下／站起 | `R3`（壓右蘑菇頭） |
| | 一鍵互動／拾取／NPC 對話 | `A`（優先拾取散落物，再互動終端機） |
| | 切換上一把／下一把武器 | 十字鍵 上／下 |
| | 切換上一個／下一個物件 | 十字鍵 左／右 |
| | 使用目前選中物件 | `X` |
| | 引爆炸彈（DET PAC） | `Y` |
| | 戰術地圖（短按）／ DataLink（長按） | `Back` / `View` |
| | 遊戲選單／解除機甲遙控 | `Start` / `Menu` |
| **戰術大地圖介面** | 平移 / 縮放 | 左搖桿或十字鍵 / `LB`・`RB` |
| | 切換迷霧或全圖 / 開關小地圖 / 雷達 / 置中 | `Y` / `X` / `R3` / `L3` |
| | 關閉戰術地圖 | `Back` 或 `B` |
| **密碼鎖介面** | 移動金黃色高亮格 | 十字鍵 或 左搖桿（含長按連發） |
| | 輸入數字 / 退格 / 直接送出 / 立即關閉 | `A` / `X`（或 `B`） / `Start` / `Y`（或 `Back`） |
| **軍火商介面** | 移動商品 / 購買或確認 / 切換分頁 / 離開 | 十字鍵或左搖桿 / `A` / `LB` / `B` 或 `Y` |

> 若使用 Steam / Armoury Crate / Playnite 啟動 Windows 版，可將 `Launch-ScummVM.bat` 加入遊戲庫，或直接加入 `scummvm.exe` 並填入啟動參數：`--no-console --config=scummvm.ini --extrapath=extra --themepath=themes`（工作目錄設為解壓資料夾）。

---

## 五、自由開關各項額外功能與密技

所有改良功能與密技都**支援遊戲中即時切換**，只要在遊戲中按 **`Ctrl + F5` →「選項」→「引擎」**（或於啟動器點「遊戲選項 → 引擎」）勾選或取消即可：

### 改良功能（預設開啟）
- **繁體中文翻譯（`localization_zh_tw`）**：取消勾選可即時切回原版英文介面做對照。
- **高解析中文字（`hd_text`）**：需重啟遊戲生效，預設開啟以呈現銳利中文字。
- **現代操控模式（`modern_controls`）**：取消勾選可還原 1995 原版鍵盤操作。
- **平滑鏡頭跟隨（`smooth_camera`）**：搭配「鏡頭跟隨 Silencer」，讓鏡頭平順跟隨主角。
- **介面方向鍵導航（`ui_dpad_nav`）**：密碼鎖與軍火商支援方向鍵／十字鍵焦點跳轉。
- **狀態列顯示武器與物件名稱（`hud_item_name`）**：在底部武器與物件格上方顯示中文名稱。
- **可跨過敵方屍體（`passable_corpses`）**：避免敵方屍體堵住窄廊或門口。
- **寬螢幕模式 16:9 / 16:10（`widescreen`）**：自動配合螢幕比例左右擴展真寬螢幕視野（1:1 像素零變形），支援遊戲中即時切換。
- **影片畫質增強（`hq_movies`）**：即時移除過場與 DataLink 影片的 50% 黑色掃描線，套用時域降噪、4×4 去方塊、亮度導向色度修復、斜線平滑與無光暈銳化，並直接縮放至視窗高清解析度（支援影片中按 `Ctrl + F5` 即時開關對比；高解析模式下也會自動將全螢幕過場等比例撐滿高度）。
- **戰術地圖與小地圖雷達（`tactical_map`）**：右上角半透明 45° 等角科幻藍圖小地圖與獨立完整大地圖，具備牆壁／關門真視線探索迷霧，並自動存為獨立外部 sidecar 檔案（不影響原版存檔）。
- **地圖雷達顯示敵我訊號（`tactical_map_radar`）**：顯示偵測範圍內的活體敵人／砲塔與友方 NPC。
- **地圖全圖顯示／關閉迷霧（`tactical_map_reveal`，預設關閉）**：開啟後直接顯示整層關卡地形，亦可於大地圖內按 `F`／`Y` 即時切換。
- **聖誕節音樂彩蛋（`always_christmas`，預設關閉，僅《絕不後悔》）**：原版彩蛋會將所有關卡配樂替換成聖誕鈴聲；本版改為預設關閉（正常聆聽原版 18 首關卡配樂），需要時可隨時在引擎選項即時開啟。

### 密技開關（預設關閉，純執行期生效、絕不寫入存檔）
- **密技：無敵模式（`cheat_invincible`）**：免受敵人火力、爆炸與一般陷阱傷害（無底洞等劇情即死陷阱仍正常判定避免卡死）；關閉後立刻恢復正常受傷。
- **密技：無限彈藥與能量（`cheat_infinite_ammo`）**：射擊不消耗子彈與能量，護盾擋傷害不扣能量。
- **密技：軍火商免費購物（`cheat_free_shop`，僅《十字軍：義無反顧》）**：Weasel 商店免費購買武器與彈藥。
- **密技：道具無限使用（`cheat_infinite_items`）**：醫療包、能量方塊、炸彈、蜘蛛地雷等使用後不減少數量。
- （原版內建密碼鎖萬能密碼：**`74697689`**，在任意密碼鎖輸入皆可直接解鎖。）

---

## 六、常見問題排解（FAQ）

### Q1（Windows）：點擊 `.bat` 跳出「已被貴組織的 Device Guard 原則封鎖」（錯誤碼 `1073751882`）
- **原因**：`scummvm.exe` 為社群自編、尚未購買商業數位簽章的執行檔。出廠預載 Windows 11 的個人電腦或掌機預設開啟 **「智慧應用程式控制（Smart App Control）」**，底層透過 Device Guard 封鎖未簽章的 exe。
- **處理方式**：若為個人裝置，請到 **Windows 安全性 → 應用程式與瀏覽器控制 → 智慧應用程式控制設定** 確認是否為「開啟」；願意執行自編開源軟體時將其改為「關閉」即可啟動（注意：Windows 11 關閉後須重設系統才能再次開啟，請先自行評估）。

### Q2（macOS）：雙擊跳出「Crusader-ZH-TW.app 已損毀，無法打開」或「無法驗證開發者」
- 這是 macOS 對未付費 Apple 簽章 ZIP 的標準隔離提示。打開終端機切到解壓資料夾執行一次 **`xattr -cr .`** 即可正常開啟。

### Q3（Windows 掌機／高更新率螢幕）：畫面閃爍
- 本發布包已預設視窗最大化＋垂直同步（`fullscreen=false`、`window_maximized=true`、`vsync=true`）。
- 若仍閃爍：請暫時關閉 FPS 監控疊加層（Armoury Crate / Legion Space / Steam 內嵌），或打開 `scummvm.ini` 將 `gfx_mode=opengl` 改成 **`gfx_mode=surfacesdl`**。

### Q4：找不到 `usecode/eusecode.flx` 或沒有過場影片與字幕
- 請檢查 `games/remorse/`（或 `games/regret/`）底下是否直接看得到 `usecode`、`flics`、`sound`、`static` 四個資料夾，不要多包一層同名資料夾。
- 若來源為 GOG 版且未解包 `GAME.GOG`，請參考上方「第三節 → 情況 B」。

### Q5：如何回報翻譯問題或 Bug？
請提供：
1. **遊戲代數與場景**（《義無反顧》或《絕不後悔》、第幾關／哪段劇情或介面）
2. **問題描述與截圖**
3. **平台與操作環境**（Windows / macOS / Linux、鍵鼠或搖桿型號）
4. **套件目錄內的 `last-run.log`**
