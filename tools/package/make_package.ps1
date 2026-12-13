<#
.SYNOPSIS
Build a self-contained Windows x64 portable package for Crusader: No Remorse & No Regret (zh_TW).

.DESCRIPTION
Packages the Release x64 scummvm.exe, all required third-party DLLs + Visual C++ runtime DLLs,
compiled zh_TW .mo catalogs, jf-openhuninn-2.1.ttf + OFL license, ScummVM themes/translations,
GPL/third-party license files, handheld-safe portable scummvm.ini, pure ASCII CRLF launchers,
GOG extraction helper script, and player documentation into dist/<PackageName>/ and dist/<PackageName>.zip.

IMPORTANT: Never includes any original game data (FLICS, SOUND, STATIC, USECODE).
Smoke tests (if -SmokeTest is specified) run against a scratch INI so dist/scummvm.ini
is never mutated with development machine display dimensions.

.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File tools\package\make_package.ps1 -Version "v1.0.0"
#>
param(
    [string]$Version = "v1.0.0",
    [string]$ExePath = "",
    [string]$FontPath = "",
    [string]$VcpkgBinDir = "",
    [string]$OutDir = "",
    [switch]$SkipZip,
    [switch]$SmokeTest
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$ScummSrc = Join-Path $RepoRoot "scummvm-src"

if (-not $ExePath) {
    $ExePath = Join-Path $ScummSrc "build-dev\Releasex64\scummvm.exe"
}
if (-not (Test-Path $ExePath)) {
    throw "Release scummvm.exe not found at: $ExePath. Run tools\build\build_release.bat first."
}
$ExeDir = Split-Path -Parent $ExePath

# Locate jf-openhuninn-2.1.ttf
if (-not $FontPath) {
    $candidates = @(
        (Join-Path $RepoRoot "private_test\extra\jf-openhuninn-2.1.ttf"),
        (Join-Path $RepoRoot "package\extra\jf-openhuninn-2.1.ttf"),
        "D:\git\Fonts\jf-openhuninn-2.1.ttf"
    )
    foreach ($c in $candidates) {
        if (Test-Path $c) { $FontPath = $c; break }
    }
}
if (-not $FontPath -or -not (Test-Path $FontPath)) {
    throw "jf-openhuninn-2.1.ttf not found. Pass -FontPath or place it in private_test\extra\."
}

# Locate vcpkg bin dir for fallback DLLs if not already beside scummvm.exe
if (-not $VcpkgBinDir) {
    foreach ($rootCand in @($env:VCPKG_ROOT, "D:\vcpkg", "D:\git\vcpkg", "C:\vcpkg")) {
        if (-not $rootCand) { continue }
        foreach ($inst in @("installed_scummvm", "installed")) {
            $b = Join-Path $rootCand "$inst\x64-windows\bin"
            if (Test-Path $b) { $VcpkgBinDir = $b; break }
        }
        if ($VcpkgBinDir) { break }
    }
}

$PkgName = "Crusader-ZH-TW-$Version-Win64"
if (-not $OutDir) { $OutDir = Join-Path $RepoRoot "dist\$PkgName" }
$ZipPath = Join-Path (Split-Path -Parent $OutDir) "$PkgName.zip"

Write-Host "=== Packaging $PkgName ==="
Write-Host "  RepoRoot : $RepoRoot"
Write-Host "  ExePath  : $ExePath"
Write-Host "  FontPath : $FontPath"
Write-Host "  OutDir   : $OutDir"

if (Test-Path $OutDir) { Remove-Item -Recurse -Force $OutDir }
New-Item -ItemType Directory -Force -Path `
    $OutDir, `
    "$OutDir\extra", `
    "$OutDir\themes", `
    "$OutDir\LICENSES", `
    "$OutDir\games\remorse", `
    "$OutDir\games\regret", `
    "$OutDir\saves\remorse", `
    "$OutDir\saves\regret", `
    "$OutDir\tools" | Out-Null

# 1. Compile fresh .mo files from localization/zh_TW and verify font coverage
Write-Host "[1/7] Compiling fresh zh_TW .mo catalogs and checking font coverage..."
python (Join-Path $RepoRoot "tools\catalog\cru_catalog.py") check both
if ($LASTEXITCODE -ne 0) { throw "cru_catalog.py check failed" }
python (Join-Path $RepoRoot "tools\validate\font_coverage.py") $FontPath (Join-Path $RepoRoot "localization\zh_TW")
if ($LASTEXITCODE -ne 0) { throw "font_coverage.py failed" }
python (Join-Path $RepoRoot "tools\catalog\po_compile.py") -o "$OutDir\extra\remorse_zh_TW.mo" zh_TW (Join-Path $RepoRoot "localization\zh_TW\remorse")
if ($LASTEXITCODE -ne 0) { throw "po_compile remorse failed" }
python (Join-Path $RepoRoot "tools\catalog\po_compile.py") -o "$OutDir\extra\regret_zh_TW.mo" zh_TW (Join-Path $RepoRoot "localization\zh_TW\regret")
if ($LASTEXITCODE -ne 0) { throw "po_compile regret failed" }

# 2. Copy scummvm.exe, third-party DLLs, and VC++ CRT redistributable DLLs
Write-Host "[2/7] Copying scummvm.exe and runtime DLLs..."
Copy-Item $ExePath "$OutDir\scummvm.exe" -Force

$copiedDlls = @{}
Get-ChildItem $ExeDir -Filter "*.dll" | ForEach-Object {
    # Skip debug CRT or debug DLLs ending with d.dll unless explicitly needed
    if ($_.Name -match '^(vcruntime140d|msvcp140d|ucrtbased).*\.dll$') { return }
    Copy-Item $_.FullName "$OutDir\$($_.Name)" -Force
    $copiedDlls[$_.Name.ToLowerInvariant()] = $true
}

# Ensure core required DLLs exist (pull from vcpkg bin if missing from ExeDir)
$requiredDlls = @(
    "SDL2.dll", "SDL2_net.dll", "freetype.dll", "fribidi-0.dll",
    "libpng16.dll", "jpeg62.dll", "z.dll", "zlib1.dll",
    "FLAC.dll", "ogg.dll", "vorbis.dll", "vorbisfile.dll",
    "bz2.dll", "brotlicommon.dll", "brotlidec.dll", "libcurl.dll",
    "libfluidsynth-3.dll"
)
if ($VcpkgBinDir -and (Test-Path $VcpkgBinDir)) {
    foreach ($dll in $requiredDlls) {
        if (-not $copiedDlls.ContainsKey($dll.ToLowerInvariant())) {
            $srcDll = Join-Path $VcpkgBinDir $dll
            if (Test-Path $srcDll) {
                Copy-Item $srcDll "$OutDir\$dll" -Force
                $copiedDlls[$dll.ToLowerInvariant()] = $true
            }
        }
    }
}

# Bundle MSVC CRT runtime DLLs (vcruntime140.dll, vcruntime140_1.dll, msvcp140.dll, etc.)
$crtDllNames = @("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "msvcp140_atomic_wait.dll")
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$crtDir = $null
if (Test-Path $vswhere) {
    $vsInst = & $vswhere -latest -property installationPath
    if ($vsInst) {
        $crtMatches = Get-ChildItem (Join-Path $vsInst "VC\Redist\MSVC") -Recurse -Filter "vcruntime140.dll" -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -match '\\x64\\Microsoft\.VC\d+\.CRT\\' } |
            Sort-Object FullName -Descending
        if ($crtMatches) { $crtDir = $crtMatches[0].DirectoryName }
    }
}
if (-not $crtDir) { $crtDir = "$env:SystemRoot\System32" }
Write-Host "  CRT source: $crtDir"
foreach ($crt in $crtDllNames) {
    $srcCrt = Join-Path $crtDir $crt
    if (Test-Path $srcCrt) {
        Copy-Item $srcCrt "$OutDir\$crt" -Force
    }
}

# 3. Copy extra assets (font, OFL license, ultima8.dat) and ScummVM themes
Write-Host "[3/7] Copying extra assets and ScummVM themes..."
Copy-Item $FontPath "$OutDir\extra\jf-openhuninn-2.1.ttf" -Force
Copy-Item (Join-Path $RepoRoot "package\extra\jf-openhuninn-OFL.txt") "$OutDir\extra\jf-openhuninn-OFL.txt" -Force

$u8dat = Join-Path $ScummSrc "dists\engine-data\ultima8.dat"
if (-not (Test-Path $u8dat)) { $u8dat = Join-Path $RepoRoot "private_test\extra\ultima8.dat" }
Copy-Item $u8dat "$OutDir\extra\ultima8.dat" -Force

foreach ($fdat in @("fonts.dat", "fonts-cjk.dat")) {
    $srcFontDat = Join-Path $ScummSrc "dists\engine-data\$fdat"
    if (-not (Test-Path $srcFontDat)) {
        throw "Required ScummVM GUI font archive not found: $srcFontDat"
    }
    Copy-Item $srcFontDat "$OutDir\extra\$fdat" -Force
}

$themeFiles = @("scummremastered.zip", "gui-icons.dat", "shaders.dat", "translations.dat")
foreach ($tf in $themeFiles) {
    $srcTheme = Join-Path $ScummSrc "gui\themes\$tf"
    if (-not (Test-Path $srcTheme)) {
        throw "Required theme file not found: $srcTheme"
    }
    Copy-Item $srcTheme "$OutDir\themes\$tf" -Force
}

# 4. Copy docs, licenses, and GOG helper script
Write-Host "[4/7] Copying documentation, licenses, and GOG helper..."
$readmeZhName = "README_" + (-join ([char[]](0x5B89,0x88DD,0x8207,0x4F7F,0x7528,0x8AAA,0x660E))) + ".txt"
Copy-Item (Join-Path $RepoRoot "docs\TESTER_GUIDE_ZH.md") (Join-Path $OutDir $readmeZhName) -Force
Copy-Item (Join-Path $RepoRoot "package\LICENSES.md") "$OutDir\LICENSES.md" -Force
Copy-Item (Join-Path $RepoRoot "package\CHANGELOG.md") "$OutDir\CHANGELOG.md" -Force
Copy-Item (Join-Path $RepoRoot "package\TRANSLATION_CREDITS.md") "$OutDir\TRANSLATION_CREDITS.md" -Force
Copy-Item (Join-Path $RepoRoot "tools\setup\prepare_gog_data.py") "$OutDir\tools\prepare_gog_data.py" -Force

if (Test-Path (Join-Path $ScummSrc "COPYING")) {
    Copy-Item (Join-Path $ScummSrc "COPYING") "$OutDir\COPYING.txt" -Force
}
if (Test-Path (Join-Path $ScummSrc "AUTHORS")) {
    Copy-Item (Join-Path $ScummSrc "AUTHORS") "$OutDir\AUTHORS-ScummVM.txt" -Force
}
if (Test-Path (Join-Path $ScummSrc "COPYRIGHT")) {
    Copy-Item (Join-Path $ScummSrc "COPYRIGHT") "$OutDir\COPYRIGHT-ScummVM.txt" -Force
}
if (Test-Path (Join-Path $ScummSrc "LICENSES")) {
    Get-ChildItem (Join-Path $ScummSrc "LICENSES") -File | ForEach-Object {
        Copy-Item $_.FullName "$OutDir\LICENSES\$($_.Name)" -Force
    }
}

# 5. Write clean portable scummvm.ini (Windows backslash paths, handheld-safe defaults)
Write-Host "[5/7] Writing clean portable scummvm.ini and placeholders..."
$iniText = Get-Content (Join-Path $RepoRoot "package\scummvm.ini.template") -Raw -Encoding UTF8
$iniText = $iniText -replace 'path=games/remorse/', 'path=games\remorse\' `
                    -replace 'savepath=saves/remorse/', 'savepath=saves\remorse\' `
                    -replace 'path=games/regret/', 'path=games\regret\' `
                    -replace 'savepath=saves/regret/', 'savepath=saves\regret\'
[IO.File]::WriteAllText("$OutDir\scummvm.ini", ($iniText -replace "`r?`n", "`r`n"), (New-Object Text.UTF8Encoding($false)))

$placeholderRemorse = "Place extracted Crusader: No Remorse (V1.21) files here:`r`n  FLICS\`r`n  SOUND\`r`n  STATIC\`r`n  USECODE\EUSECODE.FLX`r`n`r`nIf you have GOG Galaxy installation with GAME.GOG, run:`r`n  python tools\prepare_gog_data.py --game remorse --src ""<GOG_DIR>"" --dst ""games\remorse""`r`n"
$placeholderRegret  = "Place extracted Crusader: No Regret (V1.06) files here:`r`n  FLICS\`r`n  SOUND\`r`n  STATIC\`r`n  USECODE\EUSECODE.FLX`r`n`r`nIf you have GOG Galaxy installation with GAME.GOG, run:`r`n  python tools\prepare_gog_data.py --game regret --src ""<GOG_DIR>"" --dst ""games\regret""`r`n"
[IO.File]::WriteAllText("$OutDir\games\remorse\PUT_REMORSE_GAME_FILES_HERE.txt", $placeholderRemorse, [Text.Encoding]::ASCII)
[IO.File]::WriteAllText("$OutDir\games\regret\PUT_REGRET_GAME_FILES_HERE.txt", $placeholderRegret, [Text.Encoding]::ASCII)

# 6. Write pure ASCII + CRLF launcher .bat files
Write-Host "[6/7] Generating pure ASCII CRLF .bat launchers..."
function Write-AsciiCrlf([string]$Path, [string]$Body) {
    $norm = ($Body -replace "`r?`n", "`r`n")
    # Validate pure ASCII
    foreach ($ch in $norm.ToCharArray()) {
        if ([int]$ch -gt 127) { throw "Non-ASCII character detected in $Path" }
    }
    [IO.File]::WriteAllBytes($Path, [Text.Encoding]::ASCII.GetBytes($norm))
}

$batRemorse = @'
@echo off
setlocal
pushd "%~dp0" || (echo [ERROR] Failed to enter folder: %~dp0 & pause & exit /b 1)
if not exist "saves\remorse" mkdir "saves\remorse"
if not exist "scummvm.exe" (echo [ERROR] scummvm.exe not found in %CD% & pause & exit /b 1)
if exist "games\remorse\usecode\eusecode.flx" goto :run
echo.
echo [ERROR] Crusader: No Remorse game files not found!
echo Expected file: %CD%\games\remorse\usecode\eusecode.flx
echo Please copy the extracted game files into games\remorse\
echo Or run Launch-ScummVM.bat to configure manually.
echo.
pause
popd
exit /b 1
:run
if exist "last-run.log" del /f /q "last-run.log" >nul 2>&1
"%~dp0scummvm.exe" --no-console --config=scummvm.ini --extrapath=extra --themepath=themes --logfile=last-run.log remorse
set RC=%ERRORLEVEL%
if not "%RC%"=="0" goto :err
popd
exit /b 0
:err
echo.
echo [ERROR] ScummVM exited with error code: %RC%
if exist "last-run.log" (
  echo --- last-run.log ---
  type "last-run.log"
) else (
  echo (No last-run.log created - possible missing DLL, Defender/SmartScreen block, or VC++ runtime issue)
)
echo.
pause
popd
exit /b %RC%
'@

$batRegret = @'
@echo off
setlocal
pushd "%~dp0" || (echo [ERROR] Failed to enter folder: %~dp0 & pause & exit /b 1)
if not exist "saves\regret" mkdir "saves\regret"
if not exist "scummvm.exe" (echo [ERROR] scummvm.exe not found in %CD% & pause & exit /b 1)
if exist "games\regret\usecode\eusecode.flx" goto :run
echo.
echo [ERROR] Crusader: No Regret game files not found!
echo Expected file: %CD%\games\regret\usecode\eusecode.flx
echo Please copy the extracted game files into games\regret\
echo Or run Launch-ScummVM.bat to configure manually.
echo.
pause
popd
exit /b 1
:run
if exist "last-run.log" del /f /q "last-run.log" >nul 2>&1
"%~dp0scummvm.exe" --no-console --config=scummvm.ini --extrapath=extra --themepath=themes --logfile=last-run.log regret
set RC=%ERRORLEVEL%
if not "%RC%"=="0" goto :err
popd
exit /b 0
:err
echo.
echo [ERROR] ScummVM exited with error code: %RC%
if exist "last-run.log" (
  echo --- last-run.log ---
  type "last-run.log"
) else (
  echo (No last-run.log created - possible missing DLL, Defender/SmartScreen block, or VC++ runtime issue)
)
echo.
pause
popd
exit /b %RC%
'@

$batLauncher = @'
@echo off
setlocal
pushd "%~dp0" || (echo [ERROR] Failed to enter folder: %~dp0 & pause & exit /b 1)
if not exist "saves\remorse" mkdir "saves\remorse"
if not exist "saves\regret" mkdir "saves\regret"
if not exist "scummvm.exe" (echo [ERROR] scummvm.exe not found in %CD% & pause & exit /b 1)
if exist "last-run.log" del /f /q "last-run.log" >nul 2>&1
"%~dp0scummvm.exe" --no-console --config=scummvm.ini --extrapath=extra --themepath=themes --savepath=saves --logfile=last-run.log
set RC=%ERRORLEVEL%
if not "%RC%"=="0" goto :err
popd
exit /b 0
:err
echo.
echo [ERROR] ScummVM exited with error code: %RC%
if exist "last-run.log" (
  echo --- last-run.log ---
  type "last-run.log"
) else (
  echo (No last-run.log created - possible missing DLL, Defender/SmartScreen block, or VC++ runtime issue)
)
echo.
pause
popd
exit /b %RC%
'@

Write-AsciiCrlf "$OutDir\Launch-NoRemorse.bat" $batRemorse
Write-AsciiCrlf "$OutDir\Launch-NoRegret.bat"  $batRegret
Write-AsciiCrlf "$OutDir\Launch-ScummVM.bat"   $batLauncher

# 7. Optional smoke test (strictly using scratch ini so dist scummvm.ini stays pristine!)
if ($SmokeTest) {
    Write-Host "[SmokeTest] Verifying packaged scummvm.exe --version and --detect..."
    $verOut = & "$OutDir\scummvm.exe" --version
    if ($LASTEXITCODE -ne 0) { throw "Packaged scummvm.exe --version failed" }
    Write-Host ($verOut | Select-Object -First 4 | Out-String).Trim()

    $remorseGame = Join-Path $RepoRoot "private_test\games\remorse"
    if (Test-Path $remorseGame) {
        $scratchIni = Join-Path $env:TEMP "crusader-pkg-smoke.ini"
        $scratchLog = Join-Path $env:TEMP "crusader-pkg-smoke.log"
        $iniCopy = (Get-Content "$OutDir\scummvm.ini" -Raw) -replace 'path=games\\remorse\\', ("path=" + $remorseGame.Replace('\','\\') + "\\")
        $iniCopy = $iniCopy -replace 'savepath=saves\\remorse\\', ("savepath=" + ($env:TEMP + "\crusader-pkg-saves").Replace('\','\\') + "\\")
        New-Item -ItemType Directory -Force -Path "$env:TEMP\crusader-pkg-saves" | Out-Null
        [IO.File]::WriteAllText($scratchIni, $iniCopy, (New-Object Text.UTF8Encoding($false)))
        powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $RepoRoot "tools\automation\startup_check.ps1") `
            -Config $scratchIni -Target remorse -Seconds 15 -Log $scratchLog `
            -Extra "$OutDir\extra" -Exe "$OutDir\scummvm.exe"
        Remove-Item -Force -ErrorAction SilentlyContinue $scratchIni, $scratchLog
    }
}

# Compress to ZIP
if (-not $SkipZip) {
    Write-Host "[7/7] Creating ZIP archive: $ZipPath"
    if (Test-Path $ZipPath) { Remove-Item -Force $ZipPath }
    Compress-Archive -Path $OutDir -DestinationPath $ZipPath -CompressionLevel Optimal
    $zipMB = [math]::Round((Get-Item $ZipPath).Length / 1MB, 2)
    Write-Host "=== Done: $ZipPath ($zipMB MB) ==="
} else {
    Write-Host "=== Done (ZIP skipped): $OutDir ==="
}
