@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 app.py --serve
  exit /b %errorlevel%
)
where python >nul 2>nul
if %errorlevel%==0 (
  python app.py --serve
  exit /b %errorlevel%
)
echo 未找到 Python 3。请安装 Python 3.10 或更高版本后重试。
pause
