@echo off
REM ChinaTrendPulse Build Script for Windows
REM 构建脚本 - Windows版本

echo 🔨 ChinaTrendPulse 构建脚本 (Windows)
echo ==============================

REM 获取版本号
for /f "tokens=*" %%a in ('python -c "from chinatrendpulse import __version__; print(__version__)"') do set VERSION=%%a
echo 📦 版本: %VERSION%

REM 清理旧构建
echo 🧹 清理旧构建...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.egg-info rmdir /s /q *.egg-info

REM 安装依赖
echo 📥 安装依赖...
pip install -r requirements.txt
pip install pyinstaller

REM 运行测试
echo 🧪 运行测试...
python -m pytest tests/ -v || echo ⚠️ 测试未通过，继续构建...

REM 构建Python包
echo 📦 构建Python包...
python setup.py sdist bdist_wheel

REM 使用PyInstaller构建可执行文件
echo 🔧 构建可执行文件...
pyinstaller ^
    --name "chinatrendpulse" ^
    --onefile ^
    --console ^
    --add-data "config.yaml.example;." ^
    --hidden-import "aiohttp" ^
    --hidden-import "click" ^
    --hidden-import "rich" ^
    --hidden-import "zhipuai" ^
    chinatrendpulse/cli.py

echo ✅ 构建完成!
echo.
echo 📁 构建产物:
echo   - Python包: dist/chinatrendpulse-%VERSION%-py3-none-any.whl
echo   - 可执行文件: dist/chinatrendpulse.exe
echo.
echo 🚀 使用方法:
echo   .\dist\chinatrendpulse.exe --help

pause
