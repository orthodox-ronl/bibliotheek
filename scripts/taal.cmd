@echo off
setlocal EnableExtensions
cd /d "%~dp0.."

if /I "%~1"=="-h" goto usage
if /I "%~1"=="--help" goto usage
call scripts\_ensure.cmd --vsa-tool
if errorlevel 1 exit /b 1
python scripts\check_taal.py --invullen %*
exit /b %ERRORLEVEL%

:usage
echo.
echo Gebruik: scripts\taal.cmd [pad] [--dry-run]
echo.
echo   Vult een ontbrekende taal in de kop van .vsa / .mvsa in.
echo Handleiding: content-source\handleiding\scripts\taal.md
echo.
endlocal
exit /b 0
