@echo off
setlocal
cd /d "%~dp0he-thong"
where uv >nul 2>nul
if errorlevel 1 (
  echo Chua co uv. Hay cai bang lenh: winget install astral-sh.uv
  pause
  exit /b 1
)
chcp 65001 >nul
uv run python -m tap_van_nghe lam-video %*
if errorlevel 1 (
  pause
  exit /b 1
)
if not defined KHONG_MO start "" "%~dp003_PREVIEW\02_CAPTURE\BAN_NHAP"
