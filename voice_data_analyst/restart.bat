@echo off
echo ========================================
echo 强制重启语音数据分析师
echo ========================================
echo.

echo [1/3] 停止所有 Python 进程...
taskkill /F /IM python.exe 2>nul
timeout /t 2 >nul

echo.
echo [2/3] 清理缓存...
cd /d "%~dp0"
if exist __pycache__ rd /s /q __pycache__
if exist src\__pycache__ rd /s /q src\__pycache__
if exist src\agent\__pycache__ rd /s /q src\agent\__pycache__

echo.
echo [3/3] 启动应用...
echo ========================================
echo 表名已更新为: sales_data
echo 现在将启动应用...
echo ========================================
echo.

python app.py

pause
