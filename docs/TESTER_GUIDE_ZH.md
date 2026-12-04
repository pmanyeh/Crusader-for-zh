# 鐵血十字軍 雙作正體中文版 — 測試夥伴安裝與使用指南

歡迎參與 *Crusader: No Remorse*（《鐵血十字軍：無怨無悔》）與 *Crusader: No Regret*（《鐵血十字軍：絕不後悔》）正體中文＆現代操控測試版！  
本測試包為 **Windows 64 位元免安裝可攜版**，已內附 Release 版 ScummVM 主程式、全部相依 DLL（含 VC++ 執行檔）、雙作 100% 正體中文翻譯檔、高解析中文字型與中文啟動介面。

---

## 一、事前準備

1. **測試壓縮包**：取得 `Crusader-ZH-TW-Test-Win64.zip`。
2. **個人合法遊戲資料**（二擇一或兩代皆可）：
   - GOG.com 購買的 *Crusader: No Remorse*（V1.21）與／或 *Crusader: No Regret*（V1.06）
   - 原版 DOS 光碟安裝資料

> 本測試包**不包含**原版遊戲檔案，且採用「零修改原始檔」架構，絕不會更動你的原始 GOG 目錄或汙染原版存檔格式。

---

## 二、安裝步驟（約 2 分鐘）

### 步驟 1：解除封鎖並解壓縮測試包
1. 若 `Crusader-ZH-TW-Test-Win64.zip` 是從網路／雲端下載的，建議先對壓縮檔**按右鍵 → 內容**，若底部出現 **「解除封鎖」** 核取方塊，請勾選後按「確定」。
2. 將壓縮檔**完整解壓縮**到電腦或 Windows 掌機的任意資料夾，例如：
   ```text
   C:\Games\Crusader-ZH-TW\
   ```
   > 請勿直接在 ZIP 預覽視窗中雙擊 `.bat`，務必先解壓縮出來。

解壓後會看到以下結構：
```text
Crusader-ZH-TW-Test-Win64/
├── scummvm.exe               # 客製版 ScummVM (Release x64)
├── scummvm.ini               # 預先調校好的可攜設定檔
├── Launch-ScummVM.bat        # 開啟 ScummVM 中文啟動器
├── Launch-NoRemorse.bat      # 直接啟動《無怨無悔》
├── Launch-NoRegret.bat       # 直接啟動《絕不後悔》
├── extra/                    # 正體中文翻譯 (.mo) 與粉圓字型 (.ttf)
├── themes/                   # ScummVM 中文介面佈景與語系檔
├── games/
│   ├── remorse/              # ← 《無怨無悔》遊戲檔放這裡
│   └── regret/               # ← 《絕不後悔》遊戲檔放這裡
└── saves/                    # 測試存檔自動保存在此（不影響系統其他位置）
```

---

### 步驟 2：準備並放入原版遊戲檔案

#### 情況 A：你已經拿到解包好的遊戲資料夾（散檔）
直接將檔案複製進對應資料夾，並**確認資料夾層級完全正確**（最常見錯誤是多包了一層資料夾！）：

- **《無怨無悔 (No Remorse)》** 放到 `games\remorse\`：
  ```text
  games\remorse\
  ├── flics\       (過場影片與字幕)
  ├── sound\       (音樂與音效)
  ├── static\      (地圖、貼圖、劇本資料)
  └── usecode\
      └── eusecode.flx   ← 必須在這個位置！
  ```
- **《絕不後悔 (No Regret)》** 放到 `games\regret\`：
  ```text
  games\regret\
  ├── flics\
  ├── sound\
  ├── static\
  └── usecode\
      └── eusecode.flx   ← 必須在這個位置！
  ```
> 注意：請勿變成 `games\remorse\remorse\usecode\eusecode.flx`。

#### 情況 B：你只有 GOG Galaxy 安裝好的資料夾（內含 `GAME.GOG` 映像檔）
GOG 版把過場影片與字幕放在 `GAME.GOG` 光碟映像檔內，而把更新後的 V1.21 / V1.06 檔案放在資料夾裡，**不能只複製資料夾內的檔案**（否則會缺少過場影片與字幕）。

若電腦裝有 Python 3，可以直接使用本專案附的唯讀解包腳本 `tools/setup/prepare_gog_data.py`（不會修改你的 GOG 原資料夾）：
```powershell
# 解包《無怨無悔》(No Remorse)
python tools/setup/prepare_gog_data.py --game remorse --src "你的GOG目錄\Crusader No Remorse" --dst "C:\Games\Crusader-ZH-TW\games\remorse"

# 解包《絕不後悔》(No Regret)
python tools/setup/prepare_gog_data.py --game regret  --src "你的GOG目錄\Crusader No Regret"  --dst "C:\Games\Crusader-ZH-TW\games\regret"
```
執行成功時腳本會自動驗證 `USECODE/EUSECODE.FLX` 的 MD5 與版本是否正確。

> 若沒有 Python，也可以用 7-Zip 開啟 `GAME.GOG` 先解出裡面的 `FLICS`、`SOUND`、`STATIC` 資料夾，**再將 GOG 安裝目錄裡原本的 `STATIC`、`USECODE`、`SOUND` 覆蓋上去**（順序不能顛倒，務必讓 GOG 修正後的 V1.21 / V1.06 覆蓋光碟內的舊版檔案）。

#### 情況 C：不想複製檔案，想直接指向原本電腦上的路徑
執行 `Launch-ScummVM.bat` → 點選列表中的遊戲 → 點右側 **「遊戲選項」→「路徑」**，把遊戲路徑改指向你原本已解包好的遊戲資料夾即可。

---

### 步驟 3：啟動遊戲
- **`Launch-NoRemorse.bat`**：直接進入《鐵血十字軍：無怨無悔》
- **`Launch-NoRegret.bat`**：直接進入《鐵血十字軍：絕不後悔》
  > 註：ScummVM 上游將《絕不後悔》標記為測試中，啟動時會跳出一次提示視窗，直接點 **「開始遊戲」**（或按搖桿 `A` / 鍵盤 `Enter`）即可進入。
- **`Launch-ScummVM.bat`**：開啟 ScummVM 中文啟動器，適合切換遊戲、調整圖形解析度、或調整引擎開關。

---

## 三、操作方式一覽（現代操控模式）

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
| 切換視窗／全螢幕 | `Alt + Enter` |

### 搖桿（Xbox / Windows 掌機）
| 情境 | 功能 | 按鍵 |
|---|---|---|
| **戰鬥與探索** | 8 方向移動（含防飄移死區） | 左類比搖桿 |
| | 16 方向雙搖桿瞄準 | 右類比搖桿 |
| | 開火（按住連發） | `RT`（右板機） |
| | 舉槍瞄準／橫移鎖定 | `LT`（左板機） |
| | 衝刺（奔跑） | `LB` 或 `L3`（壓左蘑菇頭） |
| | 戰鬥翻滾／短跳 | `B` 或 `RB` |
| | 蹲下／站起 | `R3`（壓右蘑菇頭） |
| | 一鍵互動／拾取／NPC 對話 | `A` |
| | 切換上一把／下一把武器 | 十字鍵 上／下 |
| | 切換上一個／下一個物件 | 十字鍵 左／右 |
| | 使用目前選中物件 | `X` |
| | 引爆炸彈（DET PAC） | `Y` |
| | 戰術地圖（短按）／ DataLink（長按） | `Back` / `View` |
| | 遊戲選單／解除機甲遙控 | `Start` / `Menu` |
| **戰術大地圖介面** | 平移 / 縮放 | 左搖桿或十字鍵 / `LB`・`RB` |
| | 切換迷霧或全圖 / 開關小地圖 / 置中 | `Y` / `X` / `L3` |
| | 關閉戰術地圖 | `Back` 或 `B` |
| **密碼鎖 & 軍火商介面** | 在按鍵或商品間移動 | 十字鍵 或 左搖桿 |
| | 點擊／確認 | `A` |
| | 取消／離開 | `B` 或 `Y` |
| | 軍火商切換 武器／彈藥 分頁 | `LB` |

> 若使用 Steam / Armoury Crate / Playnite 啟動，可將 `Launch-ScummVM.bat` 加入遊戲庫，或直接加入 `scummvm.exe` 並填入啟動參數：`--no-console --config=scummvm.ini`（工作目錄設為解壓資料夾）。

---

## 四、自由開關各項額外功能與密技

所有改良功能與密技都**支援遊戲中即時切換**，只要在遊戲中按 **`Ctrl + F5` →「選項」→「引擎」**（或於啟動器點「遊戲選項 → 引擎」）勾選或取消即可：

### 改良功能（預設開啟）
- **繁體中文翻譯（`localization_zh_tw`）**：取消勾選可即時切回原版英文介面做對照。
- **高解析中文字（`hd_text`）**：需重啟遊戲生效，預設開啟以呈現銳利中文字。
- **現代操控模式（`modern_controls`）**：取消勾選可還原 1995 原版鍵盤操作。
- **平滑鏡頭跟隨（`smooth_camera`）**：搭配「鏡頭跟隨 Silencer」，讓鏡頭平順跟隨主角。
- **介面方向鍵導航（`ui_dpad_nav`）**：密碼鎖與軍火商支援方向鍵／十字鍵焦點跳轉。
- **狀態列顯示武器與物件名稱（`hud_item_name`）**：在底部武器與物件格上方顯示中文名稱。
- **戰術地圖與小地圖雷達（`tactical_map`）**：右上角半透明 45° 等角科幻藍圖小地圖與獨立完整大地圖，具備牆壁／關門真視線探索迷霧，並自動將迷霧進度存為獨立外部檔案（不影響原版存檔）。
- **地圖雷達顯示敵我訊號（`tactical_map_radar`）**：於戰術地圖上顯示偵測範圍內的活體敵人／砲塔與友方 NPC。
- **地圖全圖顯示／關閉迷霧（`tactical_map_reveal`，預設關閉）**：開啟後直接顯示整層關卡地形，亦可於大地圖內按 `F`／`Y` 即時切換。

### 測試用密技開關（預設關閉，純執行期生效、絕不寫死到存檔）
- **密技：無敵模式（`cheat_invincible`）**：免受敵人火力、陷阱、爆炸與腳本傷害；關閉後立刻恢復正常受傷。
- **密技：無限彈藥與能量（`cheat_infinite_ammo`）**：射擊不消耗子彈與能量，護盾擋傷害不扣能量。
- **密技：軍火商免費購物（`cheat_free_shop`，僅《無怨無悔》）**：Weasel 商店價格顯示為 0，無視餘額免費購買武器與彈藥。
- **密技：道具無限使用（`cheat_infinite_items`）**：醫療包、能量電池、炸彈、蜘蛛機器人等使用後不減少數量。
- （原版內建密碼鎖萬能密碼：**`74697689`**，在任意密碼鎖輸入皆可直接解鎖。）

---

## 五、常見問題排解（FAQ）

### Q1：點擊 `.bat` 跳出「已被貴組織的 Device Guard 原則封鎖」（錯誤碼 `1073751882`）
- **原因**：本測試包的 `scummvm.exe` 是自行編譯、尚未購買商業數位簽章的執行檔。出廠預載 Windows 11 的個人電腦或掌機（如 ROG Ally、Legion Go、MSI Claw 等）預設開啟 **「智慧應用程式控制（Smart App Control）」**，其底層透過 Device Guard 封鎖未簽章的 exe，因此會跳出這句制式提示。
- **處理方式**：
  - 若為**個人電腦／個人掌機**：到 **Windows 安全性 → 應用程式與瀏覽器控制 → 智慧應用程式控制設定** 確認是否為「開啟」；若願意執行自編開源／漢化軟體，將其改為「關閉」即可啟動。（**注意**：Windows 11 規定此功能關閉後，需重設／重灌 Windows 才能再次開啟，請先自行評估。）
  - 若為**公司或學校受管電腦**：屬於組織 IT 原則管控，請改用個人裝置測試。

### Q2：畫面一直閃爍（常見於 Windows 11 掌機或高更新率螢幕）
- 本測試包已預設為 **`fullscreen=false` + `window_maximized=true` + `vsync=true`**（最大化視窗），可避開絕大多數 OpenGL 全螢幕與 VRR/FreeSync 的閃屏問題。
- 若仍會閃爍：
  1. 暫時關閉掌機的 **FPS 效能監控疊加層**（Armoury Crate / Legion Space / AMD Adrenalin / Steam 內嵌）。
  2. 用記事本打開 `scummvm.ini`，將 `[scummvm]` 底下的 `gfx_mode=opengl` 改成 **`gfx_mode=surfacesdl`**（改走 Direct3D 11 渲染）。

### Q3：點 `.bat` 出現找不到 `usecode\eusecode.flx`
- 請檢查 `games\remorse\`（或 `games\regret\`）底下是否直接看得到 `usecode` 資料夾，不要多包一層 `games\remorse\remorse\`。
- 若檔案是直接從 GOG 資料夾複製而未解包 `GAME.GOG`，也請參考上方「步驟 2 → 情況 B」。

### Q4：測試過程中發現翻譯問題、排版溢出或操作 Bug，該怎麼回報？
歡迎將以下資訊提供給開發者，能幫我們最快定位與修正：
1. **遊戲代數與場景**：《無怨無悔》或《絕不後悔》、第幾關／哪段劇情或介面。
2. **問題描述與截圖／短錄影**：例如哪句字幕漏翻、字體裁切、按鍵或搖桿異常。
3. **使用的環境與設定**：桌機鍵鼠或哪款掌機／搖桿、開啟了哪些引擎選項。
4. **錯誤記錄檔**：若發生啟動失敗或閃退，請一併附上套件資料夾內自動產生的 **`last-run.log`**。
