# 更新日誌（Changelog）

## v1.0.0（2026-12-13）

- **引擎對應提交**：`pmanyeh/scummvm` (`crusader-zh-tw-dev`) @ `c48c0b11c8`
- **雙作實機完整通關驗證與 ScummVM 上游引擎修復**：
  - *Crusader: No Remorse*（《十字軍：義無反顧》）與 *Crusader: No Regret*（《十字軍：絕不後悔》）皆已實機從頭完整打通。
  - **修復《絕不後悔》過場影片色彩異常**（`Xxan` 編解碼器自動偵測 WC4 16-bit / 8-bit 色度表並將色度緩衝初始化為中性 `0x80`，全 97 支 AVI 驗證通過）。
  - **修復《絕不後悔》蜘蛛地雷無限掉落、存檔閃退與放置後不動**（Z 軸下溢保護、`ActorAnimProcess` 釋放後存取修正、補接 `I_isKneeling` 與蹲姿判定）。
  - **修復開啟無敵密技跳入無底洞（`PIT`）卡死凍結**（放行致命陷阱結束同步死亡迴圈）。
  - **修復《絕不後悔》電梯關門冒出前作殘留慘叫聲**（`SoundFlex` 正確解析 20-byte `ASFX` 檔頭長度，一次修好 53 個殘留尾音音效）。
  - **修復《絕不後悔》第 5 關結尾等連續動畫疊播與電腦終端提早恢復問題**（`I_playMovieCutsceneRegret` 與 `ComputerGump::I_readComputer` 掛起等待關閉）。
  - **修復《絕不後悔》關卡中使用 DataLink 後下方 HUD 消失**（補接 intrinsic `0x00B6` 恢復狀態欄，並於讀檔自動復原受影響既有存檔）。
  - **《絕不後悔》聖誕節音樂彩蛋改為預設關閉且可即時開關**（修正上游 `always_christmas` 預設誤開導致全年播放聖誕鈴聲的問題，讀檔自動還原原關卡配樂，並支援遊戲中於引擎選項即時切換）。
  - **修復雙作通關播完人員清單後按 `ESC` 關閉選單卡死黑畫面**（通關／陣亡／Demo 結束彈出的主選單禁止以 `ESC` 關閉，且 `cruStasis` 期間隱藏小地圖）。
  - **修復無 TTS 平台（Linux / macOS）直接啟動遊戲時警告對話框未套用繁中語系**（`engines/engine.cpp` 先初始化 `g_gui` 再求值翻譯字串），並於預設 `scummvm.ini` 為《絕不後悔》設 `enable_unsupported_game_warning=false` 免重複點擊確認。
  - **即時過場影片畫質增強（`hq_movies`，預設開啟）**：針對 258 支過場與 DataLink 影片於播放時即時去 50% 黑色掃描線、動作感知時域降噪、4×4 去方塊、亮度導向 YCoCg 色度濾波、2× 斜線邊緣平滑與無光暈純亮度 CAS 銳化，並以 SWAR 雙線性拉伸至視窗高清解析度（支援遊戲中按 `Ctrl+F5` 即時開關對比；`usehighres=true` 時亦自動等比例撐滿全螢幕過場高度）。
  - **三平台打包補齊 ScummVM 全語系介面字型檔與 macOS SDL3 簽章修正**（`extra/fonts.dat` + `extra/fonts-cjk.dat`），確保 Windows / Linux / macOS 皆穩定載入現代繁中 `scummremastered` 主題；macOS Bundle 補齊 `libSDL3.dylib -> libSDL3.0.dylib` 軟連結、`LC_RPATH` 與 `Contents/Libs/*.dylib` 逐檔 ad-hoc 重簽並通過 Apple Silicon 實機驗證；Linux 啟動腳本於偵測到 WSLg 時自動切換 `SDL_VIDEODRIVER=wayland` 解決 XWayland 雙游標問題。
- **實機體驗修正（v4.1 ～ v4.2）**：
  - 密碼鎖介面原生搖桿操作與金黃色高亮框（停用 `VirtualMouse` 攔截、支援左搖桿含抗漂移死區與長按連發／十字鍵移動高亮、`A` 輸入、`X` 退格、`B` 退格／離開、`Start` 直接送出、`Y`/`Back` 立即關閉）。
  - 抗漂移搖桿自動隱藏游標（切換 Keymap／選單時自動歸零 `VirtualMouse` 殘留速度，偵測到搖桿即隱藏游標、僅實體滑鼠移動或點擊時顯示且免疫搖桿原地漂移）。
  - 搖桿 `A` 智慧互動忽略隱形游標，並優先拾取範圍內散落門禁卡／武器／彈藥／道具，再互動旁邊的電腦終端機與開關。
  - 修正放置遙控炸彈／蜘蛛炸彈或使用醫療站時 `SnapProcess` 誤跳 SnapEgg 造成畫面位移與小地圖閃爍的問題。
  - 修復原版 1995 *No Remorse* 反抗軍基地開啟 DataLink 漏呼叫 `I_showStatusGump()` 導致底部狀態列永久消失的腳本 Bug，並於讀取受影響存檔時自動復原。
- **雙作 100% 正體中文化（Presentation-Time Localization，零修改原始檔、零存檔汙染）**：
  - *Crusader: No Remorse*（《十字軍：義無反顧》V1.21）：全部 25 檔 **1,288 / 1,288（100%）** 譯完，0 錯 0 缺字。
  - *Crusader: No Regret*（《十字軍：絕不後悔》V1.06）：全部 19 檔 **1,014 / 1,014（100%）** 譯完，0 錯 0 缺字；修正上游 IFF 2-byte 對齊 Bug 找回 107 句字幕。
  - 雙作合計 **2,302 / 2,302（100%）**，依 165 條核定權威術語表（`authority.tsv`）統一譯名。
  - 內附 `jf-openhuninn-2.1.ttf` 高解析度中文字層（`hd_text`），支援視窗縮放／最大化／全螢幕動態重建字型。
- **現代操控、寬螢幕與戰術地圖（全部可於 ScummVM 引擎選項即時開關）**：
  - 鍵鼠 16 向瞄準、雙搖桿＋防飄移死區、`L3` 切換跑步鎖定與 HUD 提示、搖桿操作自動隱藏游標、可跨過敵方屍體（`passable_corpses`）、防中文輸入法攔截（IME）。
  - 30Hz 等角平滑鏡頭（`smooth_camera`）、密碼鎖與軍火商十字鍵／方向鍵焦點導航（`ui_dpad_nav`）、狀態列武器／物件名稱顯示（`hud_item_name`）。
  - 16:9 / 16:10 Hor+ 真寬螢幕模式（`widescreen`），自動置中選單／過場影片並補齊黑邊。
  - 45° 科幻戰術藍圖地圖與雷達小地圖（`tactical_map`），360 射線 DDA 真視線迷霧與外部 sidecar 記錄（零存檔汙染）。
  - 內附四項預設關閉之純執行期密技開關（無敵、無限彈藥與能量、軍火商免費購物、道具無限使用）。
- **跨平台封裝與驗證（Phase 7）**：
  - 完整驗證雙作 0 CJK 存檔不變量、中↔英存檔互通、Fail-Open 退回機制與 *Ultima VIII: Pagan* 零回歸。
  - 提供 Windows x64 免安裝可攜包、Linux x86_64 建置／封裝腳本、macOS `.app` Bundle 封裝腳本與 GitHub Actions 三平台自動化建置流程。
