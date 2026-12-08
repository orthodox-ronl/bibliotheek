@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0.."

REM Overzicht van gebruikerscommando's, of doorverwijzen naar <cmd> -h.
REM   scripts\h.cmd
REM   scripts\h.cmd check
REM   scripts\h.cmd bieb hernoem
REM
REM Echo: alleen eenvoudige ASCII (cmd-codepage).
REM Geen "call :row" met beschrijvingen die haakjes bevatten: dat breekt
REM de cmd-parser en kan oneindige recursie geven (BATCH RECURSION).

if /I "%~1"=="-h" goto usage_h
if /I "%~1"=="--help" goto usage_h
if "%~1"=="" goto catalog

REM Normaliseer: scripts\foo.cmd -> foo
set "CMD=%~1"
set "CMD=!CMD:scripts\=!"
set "CMD=!CMD:.cmd=!"

if /I "!CMD!"=="h" goto usage_h
if /I "!CMD!"=="help" goto usage_h

if /I "!CMD!"=="bieb" goto run_bieb_help
if not exist "scripts\!CMD!.cmd" goto unknown

REM Zelfde als: <command> -h
call "scripts\!CMD!.cmd" -h
exit /b %ERRORLEVEL%

:run_bieb_help
REM h bieb           -> bieb -h
REM h bieb hernoem   -> bieb hernoem -h
REM (Gebruik geen %%* na shift: %%* verandert niet op Windows-cmd.)
if "%~2"=="" (
  call scripts\bieb.cmd -h
) else (
  call scripts\bieb.cmd %~2 %~3 %~4 %~5 %~6 %~7 %~8 %~9 -h
)
exit /b %ERRORLEVEL%

:catalog
echo.
echo === bibliotheek-commando's ===
echo Meer hulp: h ^<naam^>   ^(zelfde als ^<naam^> -h^)
echo Voorbeelden: h check   ^|   h bieb   ^|   h bieb hernoem
echo.
echo   h
echo     overzicht of hulp per commando
echo   validate
echo     vsa/mvsa validate op de catalogus
echo   check
echo     preflight / CI-spiegel ^(validate, producten, Hugo^); schrijft fixlist
echo   fix
echo     auto-fixbare check-problemen afwerken ^(--check / --dry-run^)
echo   build
echo     site bouwen naar generated\site
echo   serve
echo     lokale preview http://127.0.0.1:18732/
echo   bekijk
echo     preview met proefversies van je gewijzigde .mvsa
echo   products
echo     afgeleide producten ^(MXL/SVG/mp3/...^); --kinds vsa^|mvsa^|mscz^|audio^|lyrics^|...
echo   products-changed
echo     alleen producten/pdf voor git-gewijzigde bronnen ^(missing+stale^)
echo   commit
echo     commit alleen gewijzigde bronnen ^(catalogus/koormappen; geen afgeleiden^)
echo   stage
echo     stage alleen gewijzigde bronnen ^(zelfde selectie als commit; geen -m^)
echo   taal
echo   import-mvsa
echo     bewerkvorm .mscz.mvsa naast basis-.mscz
echo   layout
echo     basispartituur-layout op .mscz/.mxl
echo   ensure-bibliotheek-id
echo     colofon Bibliotheek-id: op .mscz
echo   bump-vsa-tooling-pin
echo     productie-pin vsa-tooling.pin bijwerken
echo   opkuisen
echo     herkomstanalyse + inhoudsopkuis
echo   cleanup-chained-products
echo     ketting-afgeleiden + verkeerde score-ir/from-ir wissen ^(dry-run zonder --apply^)
echo   wis-producten
echo     alle gegenereerde bestanden wissen ^(dry-run zonder --apply^)
echo   seed-repo
echo     kale kopie naar externe map ^(optioneel configure / git / ensure^)
echo   bieb
echo     multi-command: accepteer^|hernoem^|verwijder^|kopieer ^(EN: accept^|rename^|delete^|copy^)
echo   update-werkvoorraad
echo     tabel input\werkvoorraad.md bijwerken
echo   werkbank-status
echo     open werkbank-cases
echo   lifecycle-grenzen
echo     grenzen werkbank vs catalogus
echo   pdf
echo     PDF van een koormap- of catalogusblad ^(index.md.pdf^)
echo   r2-pdf-upload
echo     noodmiddel: blad-PDF's naar Cloudflare R2 ^(GitHub doet dit zelf^)
echo   r2-pdf-promote
echo     noodmiddel: R2 development/ naar production/
echo   r2-pdf-opschonen
echo     wis lokale PDF's die gelijk zijn aan R2
echo.
echo Uitgebreide man-pages: content-source\handleiding\scripts\
echo Repo-lijst: scripts\README.md
echo.
goto end_ok

:unknown
echo Onbekend commando: %CMD%
echo Typ "h" voor de lijst, of "h -h" voor uitleg.
exit /b 1

:usage_h
echo.
echo Gebruik:
echo   scripts\h.cmd                 korte catalogus
echo   scripts\h.cmd ^<naam^>          zelfde als ^<naam^> -h
echo   scripts\h.cmd bieb hernoem     zelfde als bieb hernoem -h
echo   scripts\h.cmd -h              deze uitleg
echo.
echo Met .\scripts op PATH: h   of   h check
echo.
goto end_ok

:end_ok
endlocal
exit /b 0
