@echo off
setlocal EnableExtensions
cd /d "%~dp0.."

if /I "%~1"=="-h" goto usage
if /I "%~1"=="--help" goto usage

python scripts\pdf_opruimen.py %*
exit /b %ERRORLEVEL%

:usage
echo.
echo Gebruik: scripts\pdf-opruimen.cmd [--apply] [pad\naar\index.md^|map]
echo.
echo Toont blad-PDF's die de bouw niet meer maakt, bijvoorbeeld
echo index.md.translit-ksl.pdf. Zonder --apply gebeurt er niets; met --apply
echo worden ze verwijderd. Een PDF die in git staat blijft altijd staan.
echo.
endlocal
exit /b %ERRORLEVEL%
