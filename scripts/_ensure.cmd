@echo off
REM Shared PATH/version check. Call from repo-root scripts after cd.
setlocal EnableExtensions
cd /d "%~dp0.."

echo %PATH% | find /I ".\scripts" >nul
if errorlevel 1 (
  echo VSA-TOOL-OMGEVING: de map .\scripts staat niet in je PATH, daardoor werken de korte namen ^(check, serve, fix^) niet.
  echo Oplossing: voeg .\scripts toe aan je PATH ^(Windows: Omgevingsvariabelen^), of draai het volledige commando, bijvoorbeeld scripts\serve.cmd
  exit /b 1
)

where python >nul 2>&1
if errorlevel 1 (
  echo VSA-TOOL-OMGEVING: Python is niet gevonden.
  echo Oplossing: installeer Python 3.14 en zet C:\Python314\ en C:\Python314\Scripts\ in je PATH.
  exit /b 1
)

python -c "import sys; raise SystemExit(0 if sys.version_info[:2]==(3,14) else 1)" >nul 2>&1
if errorlevel 1 (
  echo VSA-TOOL-OMGEVING: Python heeft niet versie 3.14, maar:
  python --version
  echo Oplossing: gebruik Python 3.14.x ^(bijvoorbeeld C:\Python314\python.exe^) vooraan in je PATH.
  exit /b 1
)

python scripts\_ensure.py %*
exit /b %ERRORLEVEL%
