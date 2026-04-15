@echo off
chcp 65001 >nul
title AI教学助手
echo ========================================
echo   正在启动 AI 教学助手...
echo ========================================

cd /d "%~dp0"

echo [INFO] 当前目录: %cd%
echo [INFO] 检查文件...

if not exist "dc.py" (
    echo [ERROR] 找不到 dc.py 文件！
    pause
    exit /b
)

echo [INFO] 正在启动 Streamlit...
echo [INFO] 浏览器将自动打开

start /b streamlit run dc.py --server.headless true

timeout /t 5 /nobreak >nul

start http://localhost:8501

echo ========================================
echo [INFO] 启动完成！
echo [INFO] 关闭此窗口不会关闭程序
echo [INFO] 要退出请关闭命令行窗口
echo ========================================
pause