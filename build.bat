@echo off
REM Build script for PDFLocker on Windows
REM Produces a single-file executable in dist\PDFLocker.exe

echo Installing build requirements...
pip install -r requirements-build.txt
if errorlevel 1 goto error

echo.
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo Building PDFLocker.exe...
pyinstaller ^
  --onefile ^
  --windowed ^
  --name "PDFLocker" ^
  --icon "assets\icon.ico" ^
  --add-data "src;src" ^
  --collect-all customtkinter ^
  --noupx ^
  --clean ^
  src\main.py

if errorlevel 1 goto error

echo.
echo ============================================
echo Build complete: dist\PDFLocker.exe
echo ============================================
goto end

:error
echo.
echo BUILD FAILED
exit /b 1

:end
