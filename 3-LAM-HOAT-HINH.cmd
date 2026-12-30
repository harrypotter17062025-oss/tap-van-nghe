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
if "%~1"=="" (
  uv run --group hoat-hinh python -m hoat_hinh tat-ca
) else (
  uv run --group hoat-hinh python -m hoat_hinh %*
)
if errorlevel 1 (
  pause
  exit /b 1
)
if not defined KHONG_MO start "" "%~dp003_PREVIEW\02_CAPTURE\BAN_NHAP"
