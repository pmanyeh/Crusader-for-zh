<#
.SYNOPSIS
Automated Phase 7 regression matrix for Crusader: No Remorse, Crusader: No Regret, and Ultima VIII.

.DESCRIPTION
Runs non-interactive validation gates without ever mutating original game files or dist/scummvm.ini:
  1. PO catalog check (both games, 0 errors) & progress (100%)
  2. Font glyph coverage check (0 missing glyphs)
  3. Savegame 0-CJK engine state check (all saves in private_test/saves)
  4. ScummVM --version & --detect (remorse, regret, ultima8)
  5. Startup check: Remorse ZH-TW (normal localized + HD text)
  6. Startup check: Remorse EN (localization_zh_tw=false, clean English path)
  7. Startup check: Remorse Fail-Open (missing CJK font -> safe fallback, no crash)
  8. Startup check: Remorse Fail-Open (corrupted .mo -> safe fallback, no crash)
  9. Startup check: Ultima VIII (zero regression, clean startup)
 10. Savegame load check: Remorse ZH-TW save loaded in EN mode (ZH -> EN interoperability)

.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File tools\validate\run_p7_matrix.ps1 -BuildType Release
#>
param(
    [ValidateSet("Debug", "Release")]
    [string]$BuildType = "Release",
    [string]$ExePath = "",
    [string]$Ultima8Dir = "G:\GOG Galaxy\Games\Ultima 8\ENGLISH"
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$PtDir = Join-Path $RepoRoot "private_test"
$ThemesDir = Join-Path $RepoRoot "scummvm-src\gui\themes"
$ExtraDir = Join-Path $PtDir "extra"

if (-not $ExePath) {
    $sub = if ($BuildType -eq "Debug") { "Debugx64" } else { "Releasex64" }
    $ExePath = Join-Path $RepoRoot "scummvm-src\build-dev\$sub\scummvm.exe"
}
if (-not (Test-Path $ExePath)) {
    throw "ScummVM executable not found: $ExePath"
}

$ScratchDir = Join-Path $RepoRoot "scratch\p7-matrix"
if (Test-Path $ScratchDir) { Remove-Item -Recurse -Force $ScratchDir }
New-Item -ItemType Directory -Force -Path $ScratchDir | Out-Null

$results = New-Object System.Collections.ArrayList
function Record-Result([string]$Name, [bool]$Passed, [string]$Detail) {
    $status = if ($Passed) { "PASS" } else { "FAIL" }
    [void]$results.Add([PSCustomObject]@{ Gate = $Name; Status = $status; Detail = $Detail })
    Write-Host "[$status] $Name :: $Detail"
}

# Gate 1: PO catalog check & progress
Write-Host "`n=== Gate 1: PO catalog check & progress ==="
$catOut = & python (Join-Path $RepoRoot "tools\catalog\cru_catalog.py") check both 2>&1
$catOk = ($LASTEXITCODE -eq 0)
$progOut = & python (Join-Path $RepoRoot "tools\catalog\progress.py") 2>&1
$progLine = ($progOut | Select-String "COMBINED" | Select-Object -First 1).Line
Record-Result "PO Catalog & Progress" $catOk "$progLine"

# Gate 2: Font coverage
Write-Host "`n=== Gate 2: Font coverage ==="
$fontPath = Join-Path $ExtraDir "jf-openhuninn-2.1.ttf"
$fcOut = & python (Join-Path $RepoRoot "tools\validate\font_coverage.py") $fontPath (Join-Path $RepoRoot "localization\zh_TW") 2>&1
$fcOk = ($LASTEXITCODE -eq 0)
$fcLine = ($fcOut | Select-String "distinct characters" | Select-Object -First 1).Line
Record-Result "Font Coverage (jf-openhuninn-2.1)" $fcOk "$fcLine"

# Gate 3: Savegame 0 CJK check
Write-Host "`n=== Gate 3: Savegame 0 CJK check ==="
$saveDirs = @()
if (Test-Path (Join-Path $PtDir "saves\remorse")) {
    if (Get-ChildItem (Join-Path $PtDir "saves\remorse") -File | Where-Object { $_.Name -match '\.\d{3}$' }) {
        $saveDirs += (Join-Path $PtDir "saves\remorse")
    }
}
if (Test-Path (Join-Path $PtDir "saves\regret")) {
    if (Get-ChildItem (Join-Path $PtDir "saves\regret") -File | Where-Object { $_.Name -match '\.\d{3}$' }) {
        $saveDirs += (Join-Path $PtDir "saves\regret")
    }
}
if ($saveDirs.Count -gt 0) {
    $svOut = & python (Join-Path $RepoRoot "tools\validate\save_text_check.py") @saveDirs 2>&1
    $svOk = ($LASTEXITCODE -eq 0)
    $svPassCount = ($svOut | Select-String "PASS: 0 CJK").Count
    Record-Result "Savegame 0-CJK Invariant" $svOk "$svPassCount save(s) checked, 0 CJK in engine state"
} else {
    Record-Result "Savegame 0-CJK Invariant" $true "No save files present to check"
}

# Gate 4: Detection matrix (--detect)
Write-Host "`n=== Gate 4: ScummVM --version & --detect ==="
$prevEap = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
$verLine = (& $ExePath --version 2>&1 | Select-Object -First 1) -as [string]
$detRem = (& $ExePath --detect ("--path=" + (Join-Path $PtDir "games\remorse")) 2>&1 | Out-String)
$detReg = (& $ExePath --detect ("--path=" + (Join-Path $PtDir "games\regret")) 2>&1 | Out-String)
$ErrorActionPreference = $prevEap
$remOk = ($detRem -match "ultima:remorse")
$regOk = ($detReg -match "ultima:regret")
Record-Result "Detect No Remorse" $remOk "ultima:remorse detected ($verLine)"
Record-Result "Detect No Regret"  $regOk "ultima:regret detected"

if (Test-Path $Ultima8Dir) {
    $ErrorActionPreference = 'Continue'
    $detU8 = (& $ExePath --detect "--path=$Ultima8Dir" 2>&1 | Out-String)
    $ErrorActionPreference = $prevEap
    $u8DetOk = ($detU8 -match "ultima:ultima8")
    Record-Result "Detect Ultima VIII" $u8DetOk "ultima:ultima8 detected"
} else {
    Record-Result "Detect Ultima VIII" $true "Skipped (Ultima 8 folder not found at $Ultima8Dir)"
}

# Helper to run headless-like startup check with a custom ini & extra dir
function Invoke-StartupCase(
    [string]$CaseName,
    [string]$Target,
    [string]$IniContent,
    [string]$CaseExtraDir,
    [string[]]$ExtraArgs = @(),
    [int]$Seconds = 15
) {
    $iniPath = Join-Path $ScratchDir "$CaseName.ini"
    $logPath = Join-Path $ScratchDir "$CaseName.log"
    [IO.File]::WriteAllText($iniPath, $IniContent, (New-Object Text.UTF8Encoding($false)))
    if (Test-Path $logPath) { Remove-Item -Force $logPath }

    $argList = @(
        "--no-console",
        "--config=$iniPath",
        "--logfile=$logPath",
        "--extrapath=$CaseExtraDir",
        "--themepath=$ThemesDir",
        "--debuglevel=1",
        "--debugflags=Localization"
    ) + $ExtraArgs + @($Target)

    $p = Start-Process -FilePath $ExePath -ArgumentList ($argList | ForEach-Object { "`"$_`"" }) -PassThru
    $started = $false
    $exitedEarly = $false
    $exitCode = 0
    $deadline = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $deadline) {
        if ($p.HasExited) {
            $exitedEarly = $true
            $exitCode = $p.ExitCode
            break
        }
        if ((Test-Path $logPath) -and (Select-String -Path $logPath -Pattern "-- Game Started --|Game Initialized|Starting game" -Quiet)) {
            $started = $true
            Start-Sleep -Seconds 2
            break
        }
        Start-Sleep -Milliseconds 350
    }
    if (-not $p.HasExited) {
        Stop-Process -Id $p.Id -Force
        $p.WaitForExit()
    }
    $logText = if (Test-Path $logPath) { Get-Content $logPath -Raw } else { "" }
    return [PSCustomObject]@{
        Started = $started
        ExitedEarly = $exitedEarly
        ExitCode = $exitCode
        LogPath = $logPath
        LogText = $logText
    }
}

$baseIni = Get-Content (Join-Path $PtDir "scummvm-dev.ini") -Raw

# Gate 5: Remorse ZH-TW normal startup
Write-Host "`n=== Gate 5: Remorse ZH-TW startup ==="
$r5 = Invoke-StartupCase -CaseName "remorse_zhtw" -Target "remorse" -IniContent $baseIni -CaseExtraDir $ExtraDir
$r5Ok = (-not $r5.ExitedEarly) -and ($r5.LogText -match "remorse_zh_TW\.mo.*1288")
Record-Result "Startup Remorse ZH-TW" $r5Ok ("started=$($r5.Started), mo_loaded=" + ($r5.LogText -match "1288"))

# Gate 6: Remorse EN mode (localization_zh_tw=false)
Write-Host "`n=== Gate 6: Remorse EN mode (localization disabled) ==="
$enIni = $baseIni -replace 'localization_zh_tw=true', 'localization_zh_tw=false'
$r6 = Invoke-StartupCase -CaseName "remorse_en" -Target "remorse" -IniContent $enIni -CaseExtraDir $ExtraDir
$r6NoMo = -not ($r6.LogText -match "remorse_zh_TW\.mo.*loaded")
$r6Ok = (-not $r6.ExitedEarly) -and $r6.Started -and $r6NoMo
Record-Result "Startup Remorse EN Toggle" $r6Ok ("started=$($r6.Started), mo_not_loaded=$r6NoMo")

# Gate 7: Fail-Open — missing CJK font
Write-Host "`n=== Gate 7: Fail-Open missing CJK font ==="
$noFontExtra = Join-Path $ScratchDir "extra_nofont"
New-Item -ItemType Directory -Force -Path $noFontExtra | Out-Null
Copy-Item (Join-Path $ExtraDir "ultima8.dat") "$noFontExtra\ultima8.dat" -Force
Copy-Item (Join-Path $ExtraDir "remorse_zh_TW.mo") "$noFontExtra\remorse_zh_TW.mo" -Force
$r7 = Invoke-StartupCase -CaseName "remorse_failopen_nofont" -Target "remorse" -IniContent $baseIni -CaseExtraDir $noFontExtra
$r7Ok = (-not $r7.ExitedEarly) -and $r7.Started
Record-Result "Fail-Open Missing Font" $r7Ok ("started=$($r7.Started), exitedEarly=$($r7.ExitedEarly)")

# Gate 8: Fail-Open — corrupted .mo catalog
Write-Host "`n=== Gate 8: Fail-Open corrupted .mo ==="
$badMoExtra = Join-Path $ScratchDir "extra_badmo"
New-Item -ItemType Directory -Force -Path $badMoExtra | Out-Null
Copy-Item (Join-Path $ExtraDir "ultima8.dat") "$badMoExtra\ultima8.dat" -Force
Copy-Item (Join-Path $ExtraDir "jf-openhuninn-2.1.ttf") "$badMoExtra\jf-openhuninn-2.1.ttf" -Force
[IO.File]::WriteAllBytes("$badMoExtra\remorse_zh_TW.mo", [byte[]](0xDE,0xAD,0xBE,0xEF,0x00,0x01,0x02,0x03))
$r8 = Invoke-StartupCase -CaseName "remorse_failopen_badmo" -Target "remorse" -IniContent $baseIni -CaseExtraDir $badMoExtra
$r8Ok = (-not $r8.ExitedEarly) -and $r8.Started
Record-Result "Fail-Open Corrupt MO" $r8Ok ("started=$($r8.Started), exitedEarly=$($r8.ExitedEarly)")

# Gate 9: ZH -> EN Savegame interoperability (load slot 1 created in ZH-TW under EN mode)
Write-Host "`n=== Gate 9: ZH -> EN Savegame Load Interoperability ==="
$slot1 = Join-Path $PtDir "saves\remorse\remorse.001"
if (Test-Path $slot1) {
    $enSaveIni = $enIni -replace '\[remorse\]', "[remorse]`r`nskip_intro=true"
    $zhSaveIni = $baseIni -replace '\[remorse\]', "[remorse]`r`nskip_intro=true"
    $r9 = Invoke-StartupCase -CaseName "remorse_zh_save_in_en" -Target "remorse" -IniContent $enSaveIni -CaseExtraDir $ExtraDir -ExtraArgs @("--save-slot=1")
    $r9ResetCount = ([regex]::Matches($r9.LogText, "-- Resetting Engine --")).Count
    $r9Ok = (-not $r9.ExitedEarly) -and $r9.Started -and ($r9ResetCount -ge 2) -and ($r9.LogText -notmatch "Failed to load|Error loading")
    Record-Result "Save Interop (ZH Save in EN Mode)" $r9Ok ("slot=1, resets=$r9ResetCount, started=$($r9.Started)")

    $r9b = Invoke-StartupCase -CaseName "remorse_zh_save_in_zh" -Target "remorse" -IniContent $zhSaveIni -CaseExtraDir $ExtraDir -ExtraArgs @("--save-slot=1")
    $r9bResetCount = ([regex]::Matches($r9b.LogText, "-- Resetting Engine --")).Count
    $r9bOk = (-not $r9b.ExitedEarly) -and $r9b.Started -and ($r9bResetCount -ge 2) -and ($r9b.LogText -match "1288") -and ($r9b.LogText -notmatch "Failed to load|Error loading")
    Record-Result "Save Interop (ZH Save in ZH Mode)" $r9bOk ("slot=1, resets=$r9bResetCount, mo_loaded=" + ($r9b.LogText -match "1288"))
} else {
    Record-Result "Save Interop (ZH <-> EN)" $true "Skipped (no remorse.001 save found)"
}

# Gate 10: Ultima VIII zero-regression startup
Write-Host "`n=== Gate 10: Ultima VIII Zero-Regression Startup ==="
if (Test-Path $Ultima8Dir) {
    $r10 = Invoke-StartupCase -CaseName "ultima8_regression" -Target "ultima8" -IniContent $baseIni -CaseExtraDir $ExtraDir
    $r10Ok = (-not $r10.ExitedEarly) -and $r10.Started
    Record-Result "Ultima VIII Zero-Regression" $r10Ok ("started=$($r10.Started), exitedEarly=$($r10.ExitedEarly)")
} else {
    Record-Result "Ultima VIII Zero-Regression" $true "Skipped (Ultima 8 not found)"
}

Write-Host "`n================ PHASE 7 MATRIX SUMMARY ================"
$results | Format-Table -AutoSize
$failed = ($results | Where-Object { $_.Status -ne "PASS" }).Count
if ($failed -gt 0) {
    Write-Error "$failed gate(s) failed!"
    exit 1
}
Write-Host "ALL $($results.Count) GATES PASSED!"
exit 0
