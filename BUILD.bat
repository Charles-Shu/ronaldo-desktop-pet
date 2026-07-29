@echo off
title Ronaldo Desktop Pet - Build Tool
color 0A
cls
echo ============================================================
echo         Ronaldo Desktop Pet  -  Build EXE
echo ============================================================
echo.

REM ---- go to the folder where this script lives ----
cd /d "%~dp0"
echo Current folder: %cd%
echo.

REM ---- 0. detect non-ASCII (e.g. Chinese) characters in the path ----
REM  PyInstaller + PyQt5 fail when the path contains non-English chars.
REM  We test by scanning for bytes above 0x7F using a PowerShell one-liner.
for /f "delims=" %%R in ('powershell -NoProfile -Command "if ((Get-Location).Path.ToCharArray() ^| Where-Object {[int][char]$_ -gt 127}){'BAD'}else{'OK'}" 2^>nul') do set "PATHCHECK=%%R"
if "%PATHCHECK%"=="BAD" (
    color 0C
    echo ############################################################
    echo   ERROR: This folder path contains NON-ENGLISH characters
    echo   for example Chinese folder names.
    echo.
    echo   PyInstaller + PyQt5 CANNOT build under such a path.
    echo.
    echo   Your current path is:
    echo       %cd%
    echo.
    echo   HOW TO FIX:
    echo     1. Create an English folder, e.g.   D:\RonaldoPet
    echo     2. Move this whole "ronaldo_pet" folder into it
    echo        so it becomes  D:\RonaldoPet\ronaldo_pet
    echo     3. DELETE the old .venv / build / dist folders inside
    echo     4. Double-click BUILD.bat again
    echo ############################################################
    echo.
    goto :end
)

REM ---- 1. check Python ----
echo [1/4] Checking Python...
python --version
if errorlevel 1 (
    color 0C
    echo.
    echo   ERROR: Python not found.
    echo   Install it from https://www.python.org/downloads/
    echo   and tick "Add python.exe to PATH" during setup.
    echo.
    goto :end
)
echo.

REM ---- 2. create venv + install deps ----
echo [2/4] Preparing environment (first time may take a while)...
if not exist ".venv\" (
    python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller pillow
if errorlevel 1 (
    color 0C
    echo   ERROR: failed to install dependencies. Check your internet.
    goto :end
)
echo   OK - environment ready.
echo.

REM ---- 3. build ----
echo [3/4] Building EXE with PyInstaller (1-3 minutes)...
pyinstaller --noconfirm RonaldoPet.spec
if errorlevel 1 (
    color 0C
    echo   ERROR: build failed. Screenshot the red text above and send it.
    goto :end
)
echo   OK - build finished.
echo.

REM ---- 4. done, open the dist folder ----
echo [4/4] All done!
echo.
echo ============================================================
echo   Your program is here:
echo       %cd%\dist\RonaldoPet.exe
echo   Opening the folder now - double-click RonaldoPet.exe to run.
echo ============================================================
echo.
timeout /t 2 >nul
explorer "%cd%\dist"

:end
echo.
echo (This window will stay open. Close it when you are done.)
pause
