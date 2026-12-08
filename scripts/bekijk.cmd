@echo off
setlocal
cd /d "%~dp0.."

if /I "%~1"=="-h" goto run
if /I "%~1"=="--help" goto run

call scripts\_ensure.cmd --hugo --vsa-tool
if errorlevel 1 exit /b 1

:run
python scripts\bekijk.py %*
exit /b %ERRORLEVEL%
