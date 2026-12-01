# Start the dev build with a given config and target, wait until the game has
# initialized (or timeout), close it and print log lines matching -Pattern.
# Only the process started here is closed; the game window is not interacted with.
#
#   startup_check.ps1 -Config my.ini -Target remorse [-Seconds 20] [-Pattern 'U8-L10N|WARNING|Setting Video']
param(
    [Parameter(Mandatory = $true)][string]$Config,
    [string]$Target = 'remorse',
    [int]$Seconds = 20,
    [string]$Pattern = 'U8-L10N|WARNING|Setting Video|HD',
    [string]$Log = '',
    [string]$Extra = '',
    [string]$Exe = ''
)
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $Exe) { $Exe = Join-Path $root 'scummvm-src\build-dev\Debugx64\scummvm.exe' }
if (-not $Extra) { $Extra = Join-Path $root 'private_test\extra' }
$themes = Join-Path $root 'scummvm-src\gui\themes'
if (-not $Log) { $Log = [IO.Path]::ChangeExtension($Config, '.log') }
if (Test-Path $Log) { Remove-Item $Log }

$argList = @(
    "--config=$Config",
    "--logfile=$Log",
    "--extrapath=$Extra",
    "--themepath=$themes",
    '--debuglevel=1',
    '--debugflags=Localization',
    $Target
)
$p = Start-Process -FilePath $Exe -ArgumentList ($argList | ForEach-Object { "`"$_`"" }) -PassThru

$deadline = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $deadline -and -not $p.HasExited) {
    Start-Sleep -Milliseconds 400
    if ((Test-Path $Log) -and (Select-String -Path $Log -Pattern '-- Game Started --|Game Initialized' -Quiet)) {
        Start-Sleep -Seconds 1
        break
    }
}
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force; $p.WaitForExit() }

Write-Output "== $Target ($Config)"
if (Test-Path $Log) {
    Select-String -Path $Log -Pattern $Pattern | ForEach-Object { $_.Line }
} else {
    Write-Output '(no log)'
}
