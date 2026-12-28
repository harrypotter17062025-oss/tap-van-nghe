@echo off
rem Chay: vr.cmd all ^| check ^| import ^| inspect ^| analyze ^| preview ^| open
where py >nul 2>nul || goto :nopy
py -3 "%~dp0scripts\vr.py" %*
exit /b %errorlevel%
:nopy
python "%~dp0scripts\vr.py" %*
exit /b %errorlevel%
