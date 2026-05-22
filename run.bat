@echo off
chcp 65001 >nul
echo ============================================
echo   Markdown 桌面编辑器 - 安装 ^& 启动
echo ============================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.8 或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] 正在安装依赖...
pip install PyQt5 PyQtWebEngine markdown Pygments --quiet --upgrade
if errorlevel 1 (
    echo [警告] 部分依赖安装失败，尝试继续...
)

echo [2/3] 依赖安装完成
echo [3/3] 启动程序...
echo.

python main.py %*
if errorlevel 1 (
    echo.
    echo [错误] 程序启动失败，请检查 Python 环境
    pause
)
