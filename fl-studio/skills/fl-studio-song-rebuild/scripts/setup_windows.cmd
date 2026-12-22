@echo off
rem Guided setup for Windows. Run: scripts\setup_windows.cmd
rem Installs into %LOCALAPPDATA%\FL-Codex. Needs no administrator rights.
setlocal
set "HERE=%~dp0"
set "STATE=%LOCALAPPDATA%\FL-Codex"
set "PY=%STATE%\env\Scripts\python.exe"
set "UV=%STATE%\bin\uv.exe"
set "VERSION=0.14.0"
set "SUM=4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f"
set "UV_PYTHON_INSTALL_DIR=%STATE%\python"
if "%~1"=="--check" goto run
if "%~1"=="--remove" goto run
if not exist "%STATE%\bin" mkdir "%STATE%\bin"
if exist "%UV%" goto env
echo Downloading uv %VERSION% (installs Python)...
"%SystemRoot%\System32\curl.exe" -fsSL -o "%STATE%\uv.zip" "https://github.com/astral-sh/uv/releases/download/%VERSION%/uv-x86_64-pc-windows-msvc.zip" || goto download_failed
"%SystemRoot%\System32\certutil.exe" -hashfile "%STATE%\uv.zip" SHA256 | "%SystemRoot%\System32\findstr.exe" /i "%SUM%" >nul || goto download_failed
"%SystemRoot%\System32\tar.exe" -xf "%STATE%\uv.zip" -C "%STATE%\bin" || goto download_failed
del "%STATE%\uv.zip"
if not exist "%UV%" goto download_failed
:env
if not exist "%PY%" "%UV%" venv --quiet --python 3.12 "%STATE%\env" || exit /b 1
echo Installing audio and MIDI tools...
"%UV%" pip install --quiet --python "%PY%" -r "%HERE%requirements.txt" -r "%HERE%setup-requirements.txt" || exit /b 1
:run
if not exist "%PY%" echo Run setup first: scripts\setup_windows.cmd& exit /b 1
"%PY%" -B "%HERE%guided_setup.py" %*
exit /b %errorlevel%
:download_failed
del "%STATE%\uv.zip" 2>nul
echo Download failed or did not match its checksum. Nothing was installed.
exit /b 1
