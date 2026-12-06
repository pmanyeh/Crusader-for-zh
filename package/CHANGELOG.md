# 更新日誌（Changelog）

## v1.0.0（2026-12-06）

- **引擎對應提交**：`pmanyeh/scummvm` (`crusader-zh-tw-dev`) @ `1737a40055`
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
