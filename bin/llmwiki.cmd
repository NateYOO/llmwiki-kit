@echo off
rem llmwiki plugin launcher (Windows cmd/PowerShell, Claude and Codex plugin mode).
rem Program = this plugin folder, venv = %USERPROFILE%\.llmwiki\venv, wiki data = the folder you opened (wiki\ + llmwiki.yaml).
rem   "<plugin>\bin\llmwiki.cmd" setup        create/repair venv + install shared launcher %USERPROFILE%\.llmwiki\bin\llmwiki.cmd
rem   "<plugin>\bin\llmwiki.cmd" <command> ... llmwiki CLI
setlocal
set "DIR=%~dp0.."
for %%I in ("%DIR%") do set "DIR=%%~fI"
set "HOMEDIR=%USERPROFILE%\.llmwiki"
if defined LLMWIKI_VENV (set "VENV=%LLMWIKI_VENV%") else (set "VENV=%HOMEDIR%\venv")
set "PY=%VENV%\Scripts\python.exe"
set "REQ=%DIR%\setup\requirements.txt"
set "_LLMWIKI_CP="
for /f "tokens=2 delims=:." %%a in ('chcp') do set "_LLMWIKI_CP=%%a"
chcp 65001 >nul 2>&1
if /i "%~1"=="setup" goto :setup
if not exist "%PY%" (
  echo [llmwiki] venv not found: %VENV% 1>&2
  echo   Fix: run the wiki-setup skill in your wiki folder ^(Claude /llmwiki:wiki-setup, Codex $llmwiki:wiki-setup^) or "%DIR%\bin\llmwiki.cmd" setup 1>&2
  set "_RC=3"
  goto :end
)
set "PYTHONPATH=%DIR%\tools"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "PYTHONDONTWRITEBYTECODE=1"
set "LLMWIKI_PLUGIN=1"
set "LLMWIKI_ROOT="
"%PY%" -m llmwiki %*
set "_RC=%ERRORLEVEL%"
goto :end

:setup
echo [llmwiki] preparing venv: %VENV% (first time 1-3 min)
if not exist "%HOMEDIR%" mkdir "%HOMEDIR%"
set "UV="
where uv >nul 2>&1 && set "UV=uv"
if not defined UV if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV=%USERPROFILE%\.local\bin\uv.exe"
if not defined UV if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "UV=%USERPROFILE%\.cargo\bin\uv.exe"
if defined UV (
  if not exist "%PY%" "%UV%" venv "%VENV%" --python 3.12
  if not exist "%PY%" ( echo [llmwiki] uv venv failed 1>&2 & set "_RC=4" & goto :end )
  "%UV%" pip install --python "%PY%" -r "%REQ%"
  if errorlevel 1 "%UV%" pip install --python "%PY%" -r "%REQ%"
  if errorlevel 1 ( echo [llmwiki] package install failed - check internet 1>&2 & set "_RC=6" & goto :end )
  goto :setup_shim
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
:setup_shim
if not exist "%HOMEDIR%\bin" mkdir "%HOMEDIR%\bin"
copy /y "%DIR%\bin\shim\llmwiki.cmd" "%HOMEDIR%\bin\llmwiki.cmd" >nul
if errorlevel 1 ( echo [llmwiki] could not copy shared launcher to %HOMEDIR%\bin 1>&2 & set "_RC=4" & goto :end )
copy /y "%DIR%\bin\shim\llmwiki" "%HOMEDIR%\bin\llmwiki" >nul
echo [llmwiki] shared launcher: %HOMEDIR%\bin\llmwiki.cmd
echo [llmwiki] ready: %PY%
echo RESULT: OK
set "_RC=0"

:end
if defined _LLMWIKI_CP chcp %_LLMWIKI_CP% >nul 2>&1
exit /b %_RC%
