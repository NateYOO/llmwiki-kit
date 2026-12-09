@echo off
rem llmwiki plugin launcher (Windows cmd/PowerShell). Program = this plugin folder, venv = %USERPROFILE%\.llmwiki\venv,
rem wiki data = the folder you opened (wiki\ + llmwiki.yaml).   "<plugin>\bin\llmwiki.cmd" setup | <command> ...
setlocal
set "DIR=%~dp0.."
for %%I in ("%DIR%") do set "DIR=%%~fI"
if defined LLMWIKI_VENV (set "VENV=%LLMWIKI_VENV%") else (set "VENV=%USERPROFILE%\.llmwiki\venv")
set "PY=%VENV%\Scripts\python.exe"
set "REQ=%DIR%\setup\requirements.txt"
set "_LLMWIKI_CP="
for /f "tokens=2 delims=:." %%a in ('chcp') do set "_LLMWIKI_CP=%%a"
chcp 65001 >nul 2>&1
if /i "%~1"=="setup" goto :setup
if not exist "%PY%" (
  echo [llmwiki] venv not found: %VENV% 1>&2
  echo   Fix: /llmwiki:wiki-setup  or  "%DIR%\bin\llmwiki.cmd" setup 1>&2
  set "_RC=3"
  goto :end
)
set "PYTHONPATH=%DIR%\tools"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "LLMWIKI_PLUGIN=1"
set "LLMWIKI_ROOT="
"%PY%" -m llmwiki %*
set "_RC=%ERRORLEVEL%"
goto :end

:setup
echo [llmwiki] preparing venv: %VENV% (1-3 min)
if not exist "%USERPROFILE%\.llmwiki" mkdir "%USERPROFILE%\.llmwiki"
where uv >nul 2>&1
if not errorlevel 1 (
  if not exist "%PY%" uv venv "%VENV%" --python 3.12
  if not exist "%PY%" ( echo [llmwiki] uv venv failed 1>&2 & set "_RC=4" & goto :end )
  uv pip install --python "%PY%" -r "%REQ%"
  if errorlevel 1 uv pip install --python "%PY%" -r "%REQ%"
  if errorlevel 1 ( echo [llmwiki] package install failed - check internet 1>&2 & set "_RC=6" & goto :end )
  goto :setup_ok
)
set "BASE="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "BASE=py -3"
if not defined BASE python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "BASE=python"
if not defined BASE (
  echo [llmwiki] Neither Python 3.10+ nor uv found. 1>&2
  echo   Fix: install uv in PowerShell:  irm https://astral.sh/uv/install.ps1 ^| iex   then run setup again 1>&2
  set "_RC=3"
  goto :end
)
if not exist "%PY%" %BASE% -m venv "%VENV%"
if not exist "%PY%" ( echo [llmwiki] venv creation failed 1>&2 & set "_RC=4" & goto :end )
"%PY%" -m pip install --disable-pip-version-check -q -r "%REQ%"
if errorlevel 1 ( echo [llmwiki] package install failed - check internet 1>&2 & set "_RC=6" & goto :end )
:setup_ok
echo [llmwiki] ready: %PY%
echo RESULT: OK
set "_RC=0"

:end
if defined _LLMWIKI_CP chcp %_LLMWIKI_CP% >nul 2>&1
exit /b %_RC%
