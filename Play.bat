@echo off
rem Starts Crownrot. Needs Godot 4.8 (standard build). Set GODOT to its full path if it is not found automatically.
setlocal
cd /d "%~dp0"
if not defined GODOT for /f "delims=" %%G in ('where godot 2^>nul') do if not defined GODOT set "GODOT=%%G"
if not defined GODOT for /d %%D in ("%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*") do for %%F in ("%%D\Godot_v4*_win64.exe") do set "GODOT=%%F"
if not defined GODOT (
  echo Godot 4.8 was not found. Install it, or set the GODOT variable to its full path.
  pause
  exit /b 1
)
if not exist ".godot\imported" "%GODOT%" --headless --path . --import
start "" "%GODOT%" --path . %*
