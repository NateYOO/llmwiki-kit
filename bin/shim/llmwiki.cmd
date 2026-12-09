@echo off
rem llmwiki shared launcher (Windows). "llmwiki setup" copies this to %USERPROFILE%\.llmwiki\bin\.
rem Finds the installed llmwiki plugin (Claude or Codex) and runs its bin\llmwiki.cmd. Override: LLMWIKI_PLUGIN_ROOT.
setlocal
set "ROOT=%LLMWIKI_PLUGIN_ROOT%"
if defined ROOT if exist "%ROOT%\bin\llmwiki.cmd" goto :run
set "ROOT="
for /d %%M in ("%USERPROFILE%\.claude\plugins\cache\*") do for /d %%V in ("%%M\llmwiki\*") do if exist "%%V\bin\llmwiki.cmd" set "ROOT=%%V"
for /d %%M in ("%USERPROFILE%\.codex\plugins\cache\*") do for /d %%V in ("%%M\llmwiki\*") do if exist "%%V\bin\llmwiki.cmd" set "ROOT=%%V"
if not defined ROOT (
  echo [llmwiki] installed llmwiki plugin not found. 1>&2
  echo   Fix: reinstall the plugin, then run the wiki-setup skill in your wiki folder. 1>&2
  exit /b 3
)
:run
call "%ROOT%\bin\llmwiki.cmd" %*
exit /b %ERRORLEVEL%
