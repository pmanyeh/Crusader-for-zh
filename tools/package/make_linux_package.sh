#!/usr/bin/env bash
# Build and/or package a portable Linux x86_64 release archive for
# Crusader: No Remorse & No Regret (zh_TW).
#
# Usage:
#   ./tools/package/make_linux_package.sh [--version v1.0.0] [--build] [--scummvm-bin /path/to/scummvm] [--font /path/to/jf-openhuninn-2.1.ttf]
#
# Prerequisites for --build on Ubuntu/Debian (WSL2 or native Linux):
#   sudo apt-get update && sudo apt-get install -y \
#     build-essential pkg-config python3 \
#     libsdl2-dev libsdl2-net-dev libfreetype-dev libfribidi-dev \
#     libpng-dev libjpeg-dev zlib1g-dev libflac-dev libvorbis-dev \
#     libogg-dev libfluidsynth-dev libcurl4-openssl-dev libbz2-dev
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
      sed -n '2,15p' "$0"
      exit 0
      ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

# Locate font (or download official SIL OFL 1.1 jf-openhuninn-2.1.ttf if needed)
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
  echo "=== Building Linux ScummVM (ultima,ultima8 only) ==="
  BUILD_DIR="${SCUMM_SRC}/build-linux"
  mkdir -p "$BUILD_DIR"
  pushd "$BUILD_DIR" >/dev/null
  "${SCUMM_SRC}/configure" \
    --disable-all-engines \
    --enable-engine=ultima,ultima8 \
    --enable-release \
    --enable-optimizations
  make -j"$(nproc)" scummvm
  strip scummvm || true
  SCUMM_BIN="${BUILD_DIR}/scummvm"
  popd >/dev/null
fi

if [[ -z "$SCUMM_BIN" ]]; then
  if [[ -x "${SCUMM_SRC}/build-linux/scummvm" ]]; then
    SCUMM_BIN="${SCUMM_SRC}/build-linux/scummvm"
  elif [[ -x "${SCUMM_SRC}/scummvm" ]]; then
    SCUMM_BIN="${SCUMM_SRC}/scummvm"
  else
    echo "[ERROR] Linux scummvm binary not found. Pass --build or --scummvm-bin <path>." >&2
    exit 1
  fi
fi

PKG_NAME="Crusader-ZH-TW-${VERSION}-Linux-${ARCH}"
OUT_DIR="${REPO_ROOT}/dist/${PKG_NAME}"
TAR_PATH="${REPO_ROOT}/dist/${PKG_NAME}.tar.gz"

echo "=== Packaging ${PKG_NAME} ==="
rm -rf "$OUT_DIR"
mkdir -p \
  "${OUT_DIR}/extra" \
  "${OUT_DIR}/themes" \
  "${OUT_DIR}/LICENSES" \
  "${OUT_DIR}/games/remorse" \
  "${OUT_DIR}/games/regret" \
  "${OUT_DIR}/saves/remorse" \
  "${OUT_DIR}/saves/regret" \
  "${OUT_DIR}/tools"

echo "[1/5] Checking PO catalogs, font coverage, and compiling .mo..."
python3 "${REPO_ROOT}/tools/catalog/cru_catalog.py" check both
python3 "${REPO_ROOT}/tools/validate/font_coverage.py" "$FONT_PATH" "${REPO_ROOT}/localization/zh_TW"
python3 "${REPO_ROOT}/tools/catalog/po_compile.py" -o "${OUT_DIR}/extra/remorse_zh_TW.mo" zh_TW "${REPO_ROOT}/localization/zh_TW/remorse"
python3 "${REPO_ROOT}/tools/catalog/po_compile.py" -o "${OUT_DIR}/extra/regret_zh_TW.mo"  zh_TW "${REPO_ROOT}/localization/zh_TW/regret"

echo "[2/5] Copying binary, extra assets, and themes..."
cp "$SCUMM_BIN" "${OUT_DIR}/scummvm"
chmod +x "${OUT_DIR}/scummvm"
cp "$FONT_PATH" "${OUT_DIR}/extra/jf-openhuninn-2.1.ttf"
cp "${REPO_ROOT}/package/extra/jf-openhuninn-OFL.txt" "${OUT_DIR}/extra/jf-openhuninn-OFL.txt"
cp "${SCUMM_SRC}/dists/engine-data/ultima8.dat" "${OUT_DIR}/extra/ultima8.dat"
cp "${SCUMM_SRC}/dists/engine-data/fonts.dat" "${OUT_DIR}/extra/fonts.dat"
cp "${SCUMM_SRC}/dists/engine-data/fonts-cjk.dat" "${OUT_DIR}/extra/fonts-cjk.dat"

for tf in scummremastered.zip gui-icons.dat shaders.dat translations.dat; do
  cp "${SCUMM_SRC}/gui/themes/${tf}" "${OUT_DIR}/themes/${tf}"
done

echo "[3/5] Copying docs, licenses, and GOG helper..."
cp "${REPO_ROOT}/docs/TESTER_GUIDE_ZH.md" "${OUT_DIR}/README_安裝與使用說明.txt"
cp "${REPO_ROOT}/package/LICENSES.md" "${OUT_DIR}/LICENSES.md"
cp "${REPO_ROOT}/package/CHANGELOG.md" "${OUT_DIR}/CHANGELOG.md"
cp "${REPO_ROOT}/package/TRANSLATION_CREDITS.md" "${OUT_DIR}/TRANSLATION_CREDITS.md"
cp "${REPO_ROOT}/tools/setup/prepare_gog_data.py" "${OUT_DIR}/tools/prepare_gog_data.py"
[[ -f "${SCUMM_SRC}/COPYING" ]] && cp "${SCUMM_SRC}/COPYING" "${OUT_DIR}/COPYING.txt"
[[ -f "${SCUMM_SRC}/AUTHORS" ]] && cp "${SCUMM_SRC}/AUTHORS" "${OUT_DIR}/AUTHORS-ScummVM.txt"
[[ -f "${SCUMM_SRC}/COPYRIGHT" ]] && cp "${SCUMM_SRC}/COPYRIGHT" "${OUT_DIR}/COPYRIGHT-ScummVM.txt"
[[ -d "${SCUMM_SRC}/LICENSES" ]] && cp -r "${SCUMM_SRC}/LICENSES/." "${OUT_DIR}/LICENSES/"

echo "[4/5] Writing portable scummvm.ini and launcher scripts..."
sed 's/^window_maximized=true$/window_maximized=false/' "${REPO_ROOT}/package/scummvm.ini.template" > "${OUT_DIR}/scummvm.ini"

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

cat > "${OUT_DIR}/launch-scummvm.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p saves/remorse saves/regret
# On WSLg, prefer native Wayland so SDL_ShowCursor(SDL_DISABLE) hides the host cursor cleanly
if [[ -z "${SDL_VIDEODRIVER:-}" && -n "${WSL_INTEROP:-}" && -n "${WAYLAND_DISPLAY:-}" ]]; then
  export SDL_VIDEODRIVER=wayland
fi
exec ./scummvm --config=./scummvm.ini --extrapath=./extra --themepath=./themes --savepath=./saves --logfile=./last-run.log "$@"
EOF

cat > "${OUT_DIR}/launch-remorse.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p saves/remorse
if [[ -z "${SDL_VIDEODRIVER:-}" && -n "${WSL_INTEROP:-}" && -n "${WAYLAND_DISPLAY:-}" ]]; then
  export SDL_VIDEODRIVER=wayland
fi
exec ./scummvm --config=./scummvm.ini --extrapath=./extra --themepath=./themes --logfile=./last-run.log remorse
EOF

cat > "${OUT_DIR}/launch-regret.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p saves/regret
if [[ -z "${SDL_VIDEODRIVER:-}" && -n "${WSL_INTEROP:-}" && -n "${WAYLAND_DISPLAY:-}" ]]; then
  export SDL_VIDEODRIVER=wayland
fi
exec ./scummvm --config=./scummvm.ini --extrapath=./extra --themepath=./themes --logfile=./last-run.log regret
EOF

chmod +x "${OUT_DIR}/launch-scummvm.sh" "${OUT_DIR}/launch-remorse.sh" "${OUT_DIR}/launch-regret.sh"

echo "[5/5] Creating archive: ${TAR_PATH}"
tar -C "${REPO_ROOT}/dist" -czf "$TAR_PATH" "$PKG_NAME"
echo "=== Done: ${TAR_PATH} ==="
