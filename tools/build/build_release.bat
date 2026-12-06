@echo off
setlocal
rem Release build for portable package (Release x64, branch crusader-zh-tw-dev)
for %%I in ("%~dp0..\..") do set "REPO_ROOT=%%~fI"
set "SRC=%REPO_ROOT%\scummvm-src"

rem Locate Visual Studio via vswhere (fallback to VS 18 Community)
set "VS_DEVCMD="
if exist "%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" (
  for /f "usebackq delims=" %%P in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -property installationPath`) do (
    if exist "%%P\Common7\Tools\VsDevCmd.bat" set "VS_DEVCMD=%%P\Common7\Tools\VsDevCmd.bat"
  )
)
if not defined VS_DEVCMD if exist "C:\Program Files\Microsoft Visual Studio\18\Community\Common7\Tools\VsDevCmd.bat" (
  set "VS_DEVCMD=C:\Program Files\Microsoft Visual Studio\18\Community\Common7\Tools\VsDevCmd.bat"
)
if not defined VS_DEVCMD (
  echo [ERROR] Visual Studio VsDevCmd.bat not found!
  exit /b 1
)
call "%VS_DEVCMD%" -arch=x64 -host_arch=x64 >nul || exit /b 1

rem Locate vcpkg root that actually has x64-windows installed (VsDevCmd sets VCPKG_ROOT to VS's empty bundled vcpkg)
set "FOUND_VCPKG_ROOT="
set "VCPKG_INSTALLED="
for %%R in ("%VCPKG_ROOT%" "D:\vcpkg" "D:\git\vcpkg" "C:\vcpkg") do (
  if not defined VCPKG_INSTALLED (
    if exist "%%~R\installed_scummvm\x64-windows" (
      set "FOUND_VCPKG_ROOT=%%~R"
      set "VCPKG_INSTALLED=%%~R\installed_scummvm"
    ) else if exist "%%~R\installed\x64-windows" (
      set "FOUND_VCPKG_ROOT=%%~R"
      set "VCPKG_INSTALLED=%%~R\installed"
    )
  )
)
if not defined FOUND_VCPKG_ROOT (
  echo [ERROR] vcpkg with x64-windows packages not found ^(checked VCPKG_ROOT, D:\vcpkg, D:\git\vcpkg, C:\vcpkg^)
  exit /b 1
)
set "VCPKG_ROOT=%FOUND_VCPKG_ROOT%"

rem Locate or build create_project.exe
set "CREATE_PROJ=%SRC%\devtools\create_project\cmake\Debug\create_project.exe"
if not exist "%CREATE_PROJ%" (
  echo [INFO] Building create_project.exe via CMake...
  pushd "%SRC%\devtools\create_project\cmake" || exit /b 1
  cmake -S . -B . -A x64 && cmake --build . --config Debug
  if errorlevel 1 (popd & exit /b 1)
  popd
)

if not exist "%SRC%\build-dev" mkdir "%SRC%\build-dev"
cd /d "%SRC%\build-dev" || exit /b 1
"%CREATE_PROJ%" .. --msvc --vcpkg --disable-all-engines --enable-engine=ultima,ultima8 >nul || exit /b 1

msbuild scummvm.sln /m /p:Configuration=Release /p:Platform=x64 /p:PreferredToolArchitecture=x64 /p:BuildInParallel=true ^
  /p:VcpkgRoot="%VCPKG_ROOT%\\" /p:VcpkgEnableManifest=true /p:VcpkgManifestInstall=false ^
  /p:VcpkgInstalledDir="%VCPKG_INSTALLED%\\" ^
  /p:ForceImportAfterCppTargets="%VCPKG_ROOT%\scripts\buildsystems\msbuild\vcpkg.targets" ^
  /v:minimal /nologo
endlocal
