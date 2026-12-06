# 授權聲明（Licenses）

## 本中文化與現代操控專案

| 內容 | 授權 |
|---|---|
| 譯文（`remorse_zh_TW.mo`、`regret_zh_TW.mo`、原始 PO 檔、權威術語檔） | GNU General Public License v3.0 或更新版本（GPL-3.0-or-later） |
| ScummVM 引擎與本專案之修改（中文化、現代操控、寬螢幕、戰術地圖等） | GNU General Public License v3.0 或更新版本（GPL-3.0-or-later），全文見 `COPYING.txt` |
| 翻譯、驗證與打包工具（`tools/`，位於原始碼倉庫） | GNU General Public License v3.0 或更新版本（GPL-3.0-or-later） |

依 GPL 授權條款，你可以自由使用、修改與散布，散布時須一併提供對應原始碼並保留授權聲明。原始碼倉庫：

- **引擎原始碼**：<https://github.com/pmanyeh/scummvm>（分支 `crusader-zh-tw-dev`；對應 commit 見 `CHANGELOG.md`）
- **翻譯檔與工具鏈**：<https://github.com/pmanyeh/Crusader-for-zh>

---

## 原版遊戲與遊戲文字

- *Crusader: No Remorse*（《十字軍：義無反顧》，1995）與 *Crusader: No Regret*（《十字軍：絕不後悔》，1996）及其文字、美術、音效與影片之著作權均屬於原權利人（Origin Systems / Electronic Arts）。
- **本發布包不含任何原版遊戲資料**，玩家須自備合法正版遊戲（例如 GOG.com 版本或原版 DOS 光碟）。
- 翻譯檔（`.mo` / `.po`）中保留英文原文，僅作為顯示階段（Presentation-Time Localization）比對原文並查找對應譯文之用，不會修改任何原版遊戲檔案或存檔格式。
- 本專案與 Electronic Arts、Origin Systems 及 ScummVM 官方無關。

---

## 中文字型

- **jf open 粉圓（jf open huninn）2.1**，由 justfont 發行：採用 **SIL Open Font License 1.1**，授權全文見 `extra/jf-openhuninn-OFL.txt`（<https://justfont.com/huninn/>）。

---

## ScummVM 使用的第三方函式庫

本發布包內隨附之動態函式庫（Windows DLL / macOS dylib / Linux 系統函式庫）各自採用其原授權（授權全文見 `LICENSES/` 資料夾）：

| 函式庫 | 授權 |
|---|---|
| SDL2、SDL2_net、zlib | zlib License |
| FreeType | FreeType License（BSD 類） |
| FluidSynth、FriBidi | LGPL-2.1 |
| FLAC、libogg、libvorbis | BSD |
| libcurl | curl License（MIT 類） |
| libpng | libpng License |
| libjpeg-turbo | IJG / BSD |
| Brotli | MIT |
| bzip2 | BSD 類 |
| Microsoft Visual C++ 執行階段（Windows 版 `vcruntime140*.dll`、`msvcp140*.dll`） | Microsoft Visual C++ 可轉散發套件授權 |
