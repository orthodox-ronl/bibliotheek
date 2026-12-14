@echo off
setlocal
cd /d "%~dp0.."

if /I "%~1"=="-h" goto usage
if /I "%~1"=="--help" goto usage

REM Blad-PDF-bron: production/ (standaard) of development/ op R2.
set "R2ENV=production"
if /I "%~1"=="--r2" (
  if /I "%~2"=="production" set "R2ENV=production"
  if /I "%~2"=="development" set "R2ENV=development"
  if /I not "%~2"=="production" if /I not "%~2"=="development" (
    echo ERROR: --r2 verwacht production of development.
    exit /b 2
  )
)

call scripts\_ensure.cmd --hugo --vsa-tool
if errorlevel 1 exit /b 1
python scripts\onderdelen.py
if errorlevel 1 exit /b 1
python scripts\update_werkvoorraad.py
if errorlevel 1 exit /b 1
python scripts\fingerprint_coria_mxl.py
if errorlevel 1 exit /b 1
python scripts\probe_coria_fetch.py --warn-only
if errorlevel 1 exit /b 1
python scripts\sync_oefenhoek_index.py --svg
if errorlevel 1 exit /b 1
python scripts\sync_inline_vsa.py --oefenen
if errorlevel 1 exit /b 1
python scripts\vsa_op_verzoek.py
if errorlevel 1 exit /b 1
python scripts\write_build_stamp.py
if errorlevel 1 exit /b 1
python scripts\build_inzet_melodie.py
python scripts\build_scherm_svg.py
if errorlevel 1 exit /b 1

REM Hugo-config: production = geen development-overrides; development = lijst
REM van wat op R2 development/ staat (data\pdf-r2-development.json, niet in git).
set "HUGO_CFG=hugo.toml,hugo.pdf-assets.local-production.toml"
if /I "%R2ENV%"=="development" (
  call scripts\r2-pdf-upload.cmd --write-manifest-from-r2
  if errorlevel 1 (
    echo ERROR: R2 development/ niet bereikbaar. Controleer scripts\r2-env.cmd, of serve zonder --r2 development.
    exit /b 1
  )
  set "HUGO_CFG=hugo.toml"
)
echo Blad-PDF's: R2 %R2ENV%/ ^(lokale PDF's winnen^)
REM scripts\bekijk.cmd zet BIEB_PROEF=1: dan liggen de proefproducten uit
REM generated\proef\content\ over content-source heen. Gewoon serve doet dat niet.
if "%BIEB_PROEF%"=="1" set "HUGO_CFG=%HUGO_CFG%,hugo.proef.toml"

REM Poort 18732: niet 1313 (lokaal gereserveerd), niet 18731 (VSA-demo).
set "HERSTART=0"
:server
hugo server ^
  --disableFastRender ^
  --cleanDestinationDir ^
  --bind 127.0.0.1 ^
  --port 18732 ^
  --config %HUGO_CFG%
set "RC=%ERRORLEVEL%"
REM Code 2 = Hugo is zelf gecrasht ("panic", gezien als er veel bestanden
REM tegelijk veranderen). Ctrl+C of een fout in de inhoud geeft een andere code.
if not "%RC%"=="2" exit /b %RC%
set /a HERSTART+=1
if %HERSTART% GTR 3 (
  echo.
  echo Hugo is vier keer gecrasht; de site start niet meer vanzelf. Draai het commando opnieuw.
  exit /b %RC%
)
echo.
echo Hugo is gecrasht. De site start vanzelf opnieuw ^(poging %HERSTART% van 3^).
goto server

:usage
echo.
echo Gebruik: scripts\serve.cmd [--r2 production^|development]
echo.
echo   --r2 production   ^(standaard^) ontbrekende blad-PDF's komen van R2 production/.
echo   --r2 development  PDF's die op R2 development/ staan komen daarvandaan, de
echo                     rest van production/. Vraagt scripts\r2-env.cmd.
echo.
echo   Lokale Hugo-preview op http://127.0.0.1:18732/
echo   ^(niet poort 1313, niet 18731^).
echo.
echo Handleiding: content-source\handleiding\scripts\serve.md
echo.
endlocal
exit /b 0
