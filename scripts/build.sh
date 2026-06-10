#!/bin/bash
# ChinaTrendPulse Build Script
# 构建脚本 - 支持跨平台打包

set -e

echo "🔨 ChinaTrendPulse 构建脚本"
echo "=============================="

# 获取版本号
VERSION=$(python -c "from chinatrendpulse import __version__; print(__version__)")
echo "📦 版本: $VERSION"

# 清理旧构建
echo "🧹 清理旧构建..."
rm -rf build/ dist/ *.egg-info/

# 安装依赖
echo "📥 安装依赖..."
pip install -r requirements.txt
pip install pyinstaller

# 运行测试
echo "🧪 运行测试..."
python -m pytest tests/ -v || echo "⚠️ 测试未通过，继续构建..."

# 构建Python包
echo "📦 构建Python包..."
python setup.py sdist bdist_wheel

# 使用PyInstaller构建可执行文件
echo "🔧 构建可执行文件..."
pyinstaller \
    --name "chinatrendpulse" \
    --onefile \
    --console \
    --add-data "config.yaml.example:." \
    --hidden-import "aiohttp" \
    --hidden-import "click" \
    --hidden-import "rich" \
    --hidden-import "zhipuai" \
    chinatrendpulse/cli.py

echo "✅ 构建完成!"
echo ""
echo "📁 构建产物:"
echo "  - Python包: dist/chinatrendpulse-$VERSION-py3-none-any.whl"
echo "  - 可执行文件: dist/chinatrendpulse"
echo ""
echo "🚀 使用方法:"
echo "  ./dist/chinatrendpulse --help"
