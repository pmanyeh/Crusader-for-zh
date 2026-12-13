#!/usr/bin/env bash
# Build and package a self-contained macOS .app bundle + portable ZIP for
# Crusader: No Remorse & No Regret (zh_TW).
#
# Usage (on macOS with Homebrew deps installed):
#   ./tools/package/make_macos_bundle.sh [--version v1.0.0] [--build] [--scummvm-bin /path/to/scummvm] [--font /path/to/jf-openhuninn-2.1.ttf]
#
# Homebrew dependencies:
#   brew install pkg-config sdl2 freetype fribidi libpng jpeg-turbo dylibbundler
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
SCUMM_SRC="${REPO_ROOT}/scummvm-src"

VERSION="v1.0.0"
DO_BUILD=0
SCUMM_BIN=""
FONT_PATH=""
ARCH="$(uname -m)"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --version) VERSION="$2"; shift 2 ;;
    --build) DO_BUILD=1; shift ;;
    --scummvm-src) SCUMM_SRC="$2"; shift 2 ;;
    --scummvm-bin) SCUMM_BIN="$2"; shift 2 ;;
    --font) FONT_PATH="$2"; shift 2 ;;
    --arch) ARCH="$2"; shift 2 ;;
    -h|--help)
      sed -n '2,12p' "$0"
      exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

# Locate font (or download official SIL OFL 1.1 jf-openhuninn-2.1.ttf)
if [[ -z "$FONT_PATH" ]]; then
  for cand in \
    "${REPO_ROOT}/private_test/extra/jf-openhuninn-2.1.ttf" \
    "${REPO_ROOT}/package/extra/jf-openhuninn-2.1.ttf"; do
    if [[ -f "$cand" ]]; then
      FONT_PATH="$cand"
      break
    fi
  done
fi
if [[ -z "$FONT_PATH" || ! -f "$FONT_PATH" ]]; then
  echo "[INFO] Downloading jf-openhuninn-2.1.ttf from official justfont release..."
  mkdir -p "${REPO_ROOT}/scratch"
  FONT_PATH="${REPO_ROOT}/scratch/jf-openhuninn-2.1.ttf"
  curl -fL "https://github.com/justfont/open-huninn-font/releases/download/v2.1/jf-openhuninn-2.1.ttf" -o "$FONT_PATH"
fi

if [[ "$DO_BUILD" -eq 1 ]]; then
  echo "=== Building macOS ScummVM (${ARCH}, ultima,ultima8 only) ==="
  BREW_PREFIX="$(brew --prefix)"
  export PKG_CONFIG_PATH="${BREW_PREFIX}/lib/pkgconfig:${BREW_PREFIX}/opt/jpeg-turbo/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
  export CPPFLAGS="-I${BREW_PREFIX}/include -I${BREW_PREFIX}/opt/jpeg-turbo/include ${CPPFLAGS:-}"
  export LDFLAGS="-L${BREW_PREFIX}/lib -L${BREW_PREFIX}/opt/jpeg-turbo/lib ${LDFLAGS:-}"

  BUILD_DIR="${SCUMM_SRC}/build-macos-${ARCH}"
  mkdir -p "$BUILD_DIR"
  pushd "$BUILD_DIR" >/dev/null
  "${SCUMM_SRC}/configure" \
    --disable-all-engines \
    --enable-engine=ultima,ultima8 \
    --enable-release \
    --enable-optimizations
  make -j"$(sysctl -n hw.ncpu)" scummvm
  SCUMM_BIN="${BUILD_DIR}/scummvm"
  popd >/dev/null
fi

if [[ -z "$SCUMM_BIN" ]]; then
  if [[ -x "${SCUMM_SRC}/build-macos-${ARCH}/scummvm" ]]; then
    SCUMM_BIN="${SCUMM_SRC}/build-macos-${ARCH}/scummvm"
  elif [[ -x "${SCUMM_SRC}/scummvm" ]]; then
    SCUMM_BIN="${SCUMM_SRC}/scummvm"
  else
    echo "[ERROR] macOS scummvm binary not found. Pass --build or --scummvm-bin <path>." >&2
    exit 1
  fi
fi

PKG_NAME="Crusader-ZH-TW-${VERSION}-macOS-${ARCH}"
OUT_DIR="${REPO_ROOT}/dist/${PKG_NAME}"
APP_DIR="${OUT_DIR}/Crusader-ZH-TW.app"
ZIP_PATH="${REPO_ROOT}/dist/${PKG_NAME}.zip"

echo "=== Packaging ${PKG_NAME} ==="
rm -rf "$OUT_DIR"
mkdir -p \
  "${APP_DIR}/Contents/MacOS" \
  "${APP_DIR}/Contents/Resources" \
  "${APP_DIR}/Contents/Libs" \
  "${OUT_DIR}/extra" \
  "${OUT_DIR}/themes" \
  "${OUT_DIR}/LICENSES" \
  "${OUT_DIR}/games/remorse" \
  "${OUT_DIR}/games/regret" \
  "${OUT_DIR}/saves/remorse" \
  "${OUT_DIR}/saves/regret" \
  "${OUT_DIR}/tools"

echo "[1/6] Checking PO catalogs, font coverage, and compiling .mo..."
python3 "${REPO_ROOT}/tools/catalog/cru_catalog.py" check both
python3 "${REPO_ROOT}/tools/validate/font_coverage.py" "$FONT_PATH" "${REPO_ROOT}/localization/zh_TW"
python3 "${REPO_ROOT}/tools/catalog/po_compile.py" -o "${OUT_DIR}/extra/remorse_zh_TW.mo" zh_TW "${REPO_ROOT}/localization/zh_TW/remorse"
python3 "${REPO_ROOT}/tools/catalog/po_compile.py" -o "${OUT_DIR}/extra/regret_zh_TW.mo"  zh_TW "${REPO_ROOT}/localization/zh_TW/regret"

echo "[2/6] Assembling Crusader-ZH-TW.app bundle..."
cp "$SCUMM_BIN" "${APP_DIR}/Contents/MacOS/scummvm"
chmod +x "${APP_DIR}/Contents/MacOS/scummvm"
printf "APPL????" > "${APP_DIR}/Contents/PkgInfo"

if [[ -f "${SCUMM_SRC}/dists/macosx/Info.plist" ]]; then
  sed -e 's/$(PRODUCT_BUNDLE_IDENTIFIER)/org.pmanyeh.crusader-zh-tw/' \
      "${SCUMM_SRC}/dists/macosx/Info.plist" > "${APP_DIR}/Contents/Info.plist"
else
  cat > "${APP_DIR}/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleExecutable</key><string>scummvm</string>
  <key>CFBundleIdentifier</key><string>org.pmanyeh.crusader-zh-tw</string>
  <key>CFBundleName</key><string>Crusader ZH-TW (ScummVM)</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleIconFile</key><string>scummvm.icns</string>
  <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST
fi
[[ -f "${SCUMM_SRC}/icons/scummvm.icns" ]] && cp "${SCUMM_SRC}/icons/scummvm.icns" "${APP_DIR}/Contents/Resources/scummvm.icns"

echo "[3/6] Bundling Homebrew dylibs into .app..."
if command -v dylibbundler >/dev/null 2>&1; then
  dylibbundler -od -b \
    -x "${APP_DIR}/Contents/MacOS/scummvm" \
    -d "${APP_DIR}/Contents/Libs" \
    -p "@executable_path/../Libs/"
else
  echo "[WARN] dylibbundler not installed; binary will depend on system/Homebrew dylibs." >&2
fi

# Homebrew's sdl2 is sdl2-compat, which dlopen()s libSDL3.dylib / libSDL3.0.dylib
# instead of linking via LC_LOAD_DYLIB (so dylibbundler does not copy it).
# Bundle libSDL3.0.dylib + libSDL3.dylib symlink and ensure LC_RPATH points to Contents/Libs.
BREW_PREFIX_CUR="$(brew --prefix 2>/dev/null || true)"
if [[ -n "$BREW_PREFIX_CUR" && -f "${BREW_PREFIX_CUR}/opt/sdl3/lib/libSDL3.0.dylib" ]]; then
  echo "  Bundling libSDL3.0.dylib + libSDL3.dylib symlink (required by sdl2-compat)..."
  cp -L "${BREW_PREFIX_CUR}/opt/sdl3/lib/libSDL3.0.dylib" "${APP_DIR}/Contents/Libs/libSDL3.0.dylib"
  chmod +w "${APP_DIR}/Contents/Libs/libSDL3.0.dylib"
  install_name_tool -id "@executable_path/../Libs/libSDL3.0.dylib" "${APP_DIR}/Contents/Libs/libSDL3.0.dylib"
  ln -sf "libSDL3.0.dylib" "${APP_DIR}/Contents/Libs/libSDL3.dylib"
  install_name_tool -add_rpath "@executable_path/../Libs" "${APP_DIR}/Contents/MacOS/scummvm" 2>/dev/null || true
  if [[ -f "${APP_DIR}/Contents/Libs/libSDL2-2.0.0.dylib" ]]; then
    chmod +w "${APP_DIR}/Contents/Libs/libSDL2-2.0.0.dylib"
    install_name_tool -add_rpath "@loader_path" "${APP_DIR}/Contents/Libs/libSDL2-2.0.0.dylib" 2>/dev/null || true
  fi
fi

echo "[4/6] Copying extra assets, themes, docs, and licenses..."
cp "$FONT_PATH" "${OUT_DIR}/extra/jf-openhuninn-2.1.ttf"
cp "${REPO_ROOT}/package/extra/jf-openhuninn-OFL.txt" "${OUT_DIR}/extra/jf-openhuninn-OFL.txt"
cp "${SCUMM_SRC}/dists/engine-data/ultima8.dat" "${OUT_DIR}/extra/ultima8.dat"
cp "${SCUMM_SRC}/dists/engine-data/fonts.dat" "${OUT_DIR}/extra/fonts.dat"
cp "${SCUMM_SRC}/dists/engine-data/fonts-cjk.dat" "${OUT_DIR}/extra/fonts-cjk.dat"

for tf in scummremastered.zip gui-icons.dat shaders.dat translations.dat; do
  cp "${SCUMM_SRC}/gui/themes/${tf}" "${OUT_DIR}/themes/${tf}"
done

# Mirror extra + themes inside .app Resources so launching .app directly also finds them
cp -r "${OUT_DIR}/extra/." "${APP_DIR}/Contents/Resources/"
cp -r "${OUT_DIR}/themes/." "${APP_DIR}/Contents/Resources/"

cp "${REPO_ROOT}/docs/TESTER_GUIDE_ZH.md" "${OUT_DIR}/README_安裝與使用說明.txt"
cp "${REPO_ROOT}/package/LICENSES.md" "${OUT_DIR}/LICENSES.md"
cp "${REPO_ROOT}/package/CHANGELOG.md" "${OUT_DIR}/CHANGELOG.md"
cp "${REPO_ROOT}/package/TRANSLATION_CREDITS.md" "${OUT_DIR}/TRANSLATION_CREDITS.md"
cp "${REPO_ROOT}/tools/setup/prepare_gog_data.py" "${OUT_DIR}/tools/prepare_gog_data.py"
[[ -f "${SCUMM_SRC}/COPYING" ]] && cp "${SCUMM_SRC}/COPYING" "${OUT_DIR}/COPYING.txt"
[[ -f "${SCUMM_SRC}/AUTHORS" ]] && cp "${SCUMM_SRC}/AUTHORS" "${OUT_DIR}/AUTHORS-ScummVM.txt"
[[ -f "${SCUMM_SRC}/COPYRIGHT" ]] && cp "${SCUMM_SRC}/COPYRIGHT" "${OUT_DIR}/COPYRIGHT-ScummVM.txt"
[[ -d "${SCUMM_SRC}/LICENSES" ]] && cp -r "${SCUMM_SRC}/LICENSES/." "${OUT_DIR}/LICENSES/"

echo "[5/6] Writing portable scummvm.ini, .command launchers, and ad-hoc codesign..."
cp "${REPO_ROOT}/package/scummvm.ini.template" "${OUT_DIR}/scummvm.ini"

cat > "${OUT_DIR}/games/remorse/PUT_REMORSE_GAME_FILES_HERE.txt" <<'EOF'
Place extracted Crusader: No Remorse (V1.21) files here:
  FLICS/
  SOUND/
  STATIC/
  USECODE/EUSECODE.FLX
EOF

cat > "${OUT_DIR}/games/regret/PUT_REGRET_GAME_FILES_HERE.txt" <<'EOF'
Place extracted Crusader: No Regret (V1.06) files here:
  FLICS/
  SOUND/
  STATIC/
  USECODE/EUSECODE.FLX
EOF

cat > "${OUT_DIR}/Launch-ScummVM.command" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p saves/remorse saves/regret
exec ./Crusader-ZH-TW.app/Contents/MacOS/scummvm --config=./scummvm.ini --extrapath=./extra --themepath=./themes --savepath=./saves --logfile=./last-run.log
EOF

cat > "${OUT_DIR}/Launch-NoRemorse.command" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p saves/remorse
exec ./Crusader-ZH-TW.app/Contents/MacOS/scummvm --config=./scummvm.ini --extrapath=./extra --themepath=./themes --logfile=./last-run.log remorse
EOF

cat > "${OUT_DIR}/Launch-NoRegret.command" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p saves/regret
exec ./Crusader-ZH-TW.app/Contents/MacOS/scummvm --config=./scummvm.ini --extrapath=./extra --themepath=./themes --logfile=./last-run.log regret
EOF

chmod +x "${OUT_DIR}/Launch-ScummVM.command" "${OUT_DIR}/Launch-NoRemorse.command" "${OUT_DIR}/Launch-NoRegret.command"

# Ad-hoc sign every bundled dylib in Contents/Libs/ explicitly (codesign --deep skips Contents/Libs/),
# then sign the main binary and the .app bundle so Apple Silicon allows loading every library after xattr -cr.
for lib in "${APP_DIR}/Contents/Libs/"*.dylib; do
  if [[ -f "$lib" && ! -L "$lib" ]]; then
    codesign --force --sign - "$lib"
  fi
done
codesign --force --sign - "${APP_DIR}/Contents/MacOS/scummvm"
codesign --force --deep --sign - "${APP_DIR}"

echo "[6/6] Creating ZIP archive: ${ZIP_PATH}"
(cd "${REPO_ROOT}/dist" && ditto -c -k --sequesterRsrc --keepParent "${PKG_NAME}" "${ZIP_PATH}")
echo "=== Done: ${ZIP_PATH} ==="
