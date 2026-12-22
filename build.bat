@echo off
REM ==========================================================================
REM  CNCTD.KONTOR - Build-Skript
REM  Erzeugt den Programmordner dist\CNCTD.KONTOR, daraus die portable ZIP
REM  dist\CNCTD.KONTOR_portabel.zip und, falls Inno Setup 6 installiert ist,
REM  installer\Output\CNCTD.KONTOR_Setup.exe
REM  OHNE_PIP=1 ueberspringt die Paket-Installation (Bau ohne Netz).
REM ==========================================================================
setlocal
cd /d "%~dp0"

if exist "dist\CNCTD.KONTOR\data" (
    echo In dist\CNCTD.KONTOR\data liegen Geschaeftsdaten. Der Bau wuerde sie loeschen.
    echo Bitte zuerst an einen anderen Ort verschieben.
    goto :error
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/5] Erstelle virtuelle Umgebung ...
    py -3.11 -m venv .venv 2>nul || python -m venv .venv
    if errorlevel 1 goto :error
)
set PY=.venv\Scripts\python.exe

if defined OHNE_PIP goto :grafik
echo [2/5] Installiere Abhaengigkeiten ...
%PY% -m pip install --quiet --upgrade pip
%PY% -m pip install --quiet -r requirements.txt
if errorlevel 1 goto :error

:grafik
echo [3/5] Erzeuge Icon und UI-Grafiken ...
if not exist "assets\cnctd_stock.ico" goto :error
%PY% tools\make_ui_assets.py || goto :error

echo [4/5] Baue Programmordner, Lizenztexte, Selbsttest, ZIP ...
%PY% -m PyInstaller --noconfirm --clean CNCTD.KONTOR.spec
if errorlevel 1 goto :error
%PY% tools\lizenzen.py || goto :error
REM Eigener Datenordner, damit der Selbsttest nichts neben die exe schreibt.
set "CNCTD_STOCK_DATA_DIR=%CD%\build\selbsttest"
if exist "build\selbsttest.pdf" del "build\selbsttest.pdf"
start "" /wait "dist\CNCTD.KONTOR\CNCTD.KONTOR.exe" --selftest "%CD%\build\selbsttest.pdf"
if errorlevel 1 goto :error
if not exist "build\selbsttest.pdf" goto :error
set "CNCTD_STOCK_DATA_DIR="
if exist "dist\CNCTD.KONTOR\data" goto :error
%PY% -c "import shutil; shutil.make_archive('dist/CNCTD.KONTOR_portabel', 'zip', 'dist', 'CNCTD.KONTOR')" || goto :error

echo [5/5] Installer (optional) ...
set ISCC=
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
if defined ISCC (
    "%ISCC%" "installer\cnctd_stock.iss"
    if errorlevel 1 goto :error
) else (
    echo      Inno Setup 6 nicht gefunden - Installer wird uebersprungen.
    echo      Download: https://jrsoftware.org/isdl.php
)

echo.
echo Fertig!  Portabel: dist\CNCTD.KONTOR_portabel.zip
if defined ISCC echo          Installer:     installer\Output\CNCTD.KONTOR_Setup.exe
exit /b 0

:error
echo.
echo *** Build fehlgeschlagen ***
exit /b 1
