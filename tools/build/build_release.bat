@echo off
rem Release build for the package (branch crusader-zh-tw-dev)
call "C:\Program Files\Microsoft Visual Studio\18\Community\Common7\Tools\VsDevCmd.bat" -arch=x64 -host_arch=x64 >nul || exit /b 1
set SRC=D:\git\Crusader for zh\scummvm-src
set CREATE_PROJ=%SRC%\devtools\create_project\cmake\Debug\create_project.exe
if not exist "%CREATE_PROJ%" set CREATE_PROJ=D:\git\Ultima 8 for ZH\scummvm-src\devtools\create_project\cmake\Debug\create_project.exe
if not exist "%CREATE_PROJ%" (
  echo [ERROR] create_project.exe not found!
  exit /b 1
)
if not exist "%SRC%\build-dev" mkdir "%SRC%\build-dev"
cd /d "%SRC%\build-dev" || exit /b 1
"%CREATE_PROJ%" .. --msvc --vcpkg --disable-all-engines --enable-engine=ultima,ultima8 >nul || exit /b 1

msbuild scummvm.sln /m /p:Configuration=Release /p:Platform=x64 /p:PreferredToolArchitecture=x64 /p:BuildInParallel=true ^
  /p:VcpkgRoot=D:\vcpkg\ /p:VcpkgEnableManifest=true /p:VcpkgManifestInstall=false ^
  /p:VcpkgInstalledDir=D:\vcpkg\installed_scummvm\ ^
  /p:ForceImportAfterCppTargets=D:\vcpkg\scripts\buildsystems\msbuild\vcpkg.targets ^
  /v:minimal /nologo
