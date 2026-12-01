# Phase 0 Report — Baseline Environment, Upstream Audit & Dual-Game Readiness

**日期：** 2026-12-01  
**狀態：** **PASS**（自動化基準建置與使用者實機驗證均已通過）。

---

## 1. 倉庫與分支基準

| 項目 | 狀態 |
|---|---|
| 主專案倉庫 | `D:\git\Crusader for zh`（branch `main`） |
| 引擎 Worktree | `D:\git\Crusader for zh\scummvm-src`（共用 `pmanyeh/scummvm` git 物件，未影響 `D:\git\Ultima 8 for ZH\scummvm-src`） |
| 引擎開發分支 | `crusader-zh-tw-dev`，起點 `e3556dfa57`（`ultima8-zh-tw-dev` 最新 commit） |
| Remote 安全確認 | `origin` = `https://github.com/pmanyeh/scummvm.git`；`upstream` push 網址維持 `DISABLED-do-not-push-to-upstream` |

---

## 2. 官方 ScummVM Upstream 近期修正盤點

已執行 `git fetch upstream master`（只讀更新至 `3e2bd60a34`），篩選自 `ultima8-zh-tw-dev` 分叉以來（2026-10-14 → 2026-12-01）所有影響 `engines/ultima/ultima8/` 與 `engines/ultima/detection_tables.h` 的提交：

| Commit | 日期 | 作者 | 說明 | 處置建議 |
|---|---|---|---|---|
| `a1a37aa206` | 2026-10-22 | pmanyeh | `ULTIMA8: Fix actors placed inside objects when a large step hits them` | 已在 `ultima8-zh-tw-dev`（`882443b14e`），不需重複合入 |
| `10b1c806c7` | 2026-10-21 | Matthew Jimenez | `ULTIMA8: Change key of TTF font cache to a string` | 已在 `ultima8-zh-tw-dev` 修正（`88656e047d`），不需重複合入 |
| `a60993f5ee` | 2026-11-02 | Matthew Jimenez | `ULTIMA8: Remove collideMove when leaving fast area`（Fixes bug #16036，4 行註解修正） | 可於 Phase 2 引擎修改時順手 cherry-pick（低風險、通用於 U8 與 Crusader） |

### 關於 *Crusader: No Regret* 的上游進度
- 官方 `upstream/master` 在 2026-10-14 至 2026-12-01 期間**沒有新增任何 Crusader / No Regret 專屬提交**。
- 上游最近一筆明確提及 Crusader 的提交為 `db08e33af8`（2024-05-23，`Avoid crash if no mouse cursors loaded yet`），已在現有分支內。
- 我們檢查了 `regret_intrinsics.h`：350 個 intrinsic 中已實作 **344 個**（僅 6 個為空槽），`MovieGump` 亦已原生支援 `.IFF` 字幕。實機可玩性將透過下方的使用者測試步驟直接驗證並記錄。

---

## 3. GOG 遊戲資料只讀準備與雜湊驗證

工具：`tools/setup/prepare_gog_data.py`（嚴格只讀來源 GOG 目錄，先解出 `GAME.GOG` ISO9660 內的 `FLICS/`、`SOUND/`、`STATIC/`，再以硬碟已更新的 `STATIC/`、`USECODE/`、`SOUND/` 覆蓋，確保不誤用 ISO 內未更新的 Remorse V1.01）。

| 遊戲 | 來源（只讀） | 測試目錄（gitignore） | ISO 解出檔數 | `USECODE/EUSECODE.FLX` 驗證 | 結果 |
|---|---|---|---|---|---|
| **Crusader: No Remorse** | `D:\MyGames\Gog Galaxy\games\Crusader No Remorse` | `private_test\games\remorse` | 343 檔（含 161 AVI、135 TXT） | 556,613 bytes，前 5000B MD5 `0a0f64507adc4f280129c735ee9cad42` | **PASS** |
| **Crusader: No Regret** | `D:\MyGames\Gog Galaxy\games\Crusader No Regret` | `private_test\games\regret` | 240 檔（含 97 AVI、72 IFF） | 481,652 bytes，前 5000B MD5 `1bb360156b7240a1f05eb9bda01c54db` | **PASS** |

---

## 4. ScummVM Dev Build 建置與偵測驗證

- 建置工具：`tools/build/build_dev.bat`（VS 2026 / x64 Debug / vcpkg `D:\vcpkg\installed_scummvm\` / `--disable-all-engines --enable-engine=ultima,ultima8`）
- 產出：`scummvm-src\build-dev\Debugx64\scummvm.exe`（0 錯誤）
- 版本：`ScummVM 2026.3.1git (Dec 1 2026 15:37:35)`，確認編入 `FreeType2`、`FriBiDi`、`SDL2`、`OpenGL (with shaders)`。
- `--detect` 驗證結果：
  - `ultima:remorse` — `Crusader: No Remorse (DOS/English)`：**PASS**
  - `ultima:regret` — `Crusader: No Regret (DOS/English)`：**PASS**
  - `ultima:ultima8` — `Ultima VIII: Pagan (Gold Edition/DOS/English)`：**PASS（無回歸）**

---

## 5. 使用者實機基準驗證步驟（請操作）

測試啟動檔皆位於 `private_test\`，每次執行都會自動產出時間戳記 log（`private_test\remorse-*.log` 與 `private_test\regret-*.log`），測完可直接讓我檢視 log 確認有無錯誤或 warning。

### 測試 A：Crusader: No Remorse
1. 執行 `private_test\launch-remorse.bat`
2. 確認標題動畫、主選單畫面與音樂正常播放。
3. 開始新遊戲（選任一難度）→ 確認開場任務簡報影片（`01A.AVI`）與**原版底部英文字幕**正常顯示。
4. 進入關卡後：
   - 按 `F1`（或開啟 DataLink）與操作附近終端機，確認 `ComputerGump` 打字機文字正常。
   - 拾取任一物品／武器，確認左上角拾取橫幅顯示英文名稱。
   - 測試存檔與讀檔各一次（`Esc` → Save / Load）。

### 測試 B：Crusader: No Regret
1. 執行 `private_test\launch-regret.bat`
2. 確認開場動畫（`ORIGIN` / `ANIM01`）與**原版底部英文字幕（IFF）**正常顯示、主選單與音樂正常。
3. 開始新遊戲進入第一關：
   - 測試移動、射擊、開啟 DataLink / 終端機。
   - 測試存檔與讀檔，以及 `Esc` → Quit 確認畫面（觀察 `QuitGump` 按鈕位置是否偏移）。
### 實機驗證紀錄（2026-12-01，使用者回報 + log 核驗）
- **Crusader: No Remorse**（`private_test\remorse-20261201-1512SS.log`）：啟動、主選單、進地圖 1、鍵盤操作與結束皆正常、零錯誤。
- **Crusader: No Regret**（`private_test\regret-20261201-155205.log`）：點選 `ADGF_UNSTABLE` 警告頁「Start anyway」後順利進入第一關，畫面、主選單、底部 HUD、敵人鎖定與存檔（slot 1 `234234`）均成功、零當機。log 中 `SurrenderProcess` 迴圈由既有保護機制安全中止。
- **額外發現與處置**：未指定 `gui_language` 時，ScummVM 偵測系統繁中語系將 `OK`/`Cancel` 轉成中文，但 P0 未掛載 ScummVM 介面中文字型導致按鈕空白；已先於 `private_test\scummvm-p0.ini` 加入 `gui_language=en` 作為 P0 英文基準，並於 Phase 2 正式掛接繁體中文 ScummVM GUI。
- 修正 `launch-remorse.bat` / `launch-regret.bat` 時間戳格式（`HHMMSS` → `HHmmss`）。
