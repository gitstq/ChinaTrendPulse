#!/bin/bash
# ChinaTrendPulse Installation Script
# 安装脚本

set -e

echo "🚀 ChinaTrendPulse 安装脚本"
echo "=============================="

# 检查Python版本
echo "🔍 检查Python版本..."
python_version=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
required_version="3.10"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python版本过低，需要 3.10+"
    exit 1
fi

echo "✅ Python版本: $python_version"

# 检查pip
echo "🔍 检查pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 未安装"
    exit 1
fi

echo "✅ pip已安装"

# 安装依赖
echo "📥 安装依赖..."
pip3 install -r requirements.txt

# 安装包
echo "📦 安装ChinaTrendPulse..."
pip3 install -e .

# 创建配置目录
echo "📁 创建配置目录..."
mkdir -p ~/.config/chinatrendpulse

# 复制示例配置（如果不存在）
if [ ! -f ~/.config/chinatrendpulse/config.yaml ]; then
    cp config.yaml.example ~/.config/chinatrendpulse/config.yaml
    echo "✅ 示例配置已复制到 ~/.config/chinatrendpulse/config.yaml"
fi

# 创建输出目录
mkdir -p ~/chinatrendpulse-output

echo ""
echo "✅ 安装完成!"
echo ""
echo "📝 下一步:"
echo "  1. 编辑配置文件: ~/.config/chinatrendpulse/config.yaml"
echo "  2. 设置API密钥: export CTP_AI_API_KEY='your_key'"
echo "  3. 运行: ctp run"
echo ""
echo "📖 查看帮助: ctp --help"
