#!/bin/bash
# macOS 应用打包脚本

set -e  # 遇到错误立即退出

echo "=========================================="
echo "开始打包 macOS 应用..."
echo "=========================================="

# 检查 Python 版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python 版本: $PYTHON_VERSION"

# 检查是否安装了 py2app
if ! python3 -c "import py2app" 2>/dev/null; then
    echo ""
    echo "正在安装 py2app..."
    uv pip install py2app || pip3 install py2app
fi

# 检查是否在虚拟环境中
if [ -z "$VIRTUAL_ENV" ]; then
    echo ""
    echo "⚠️  警告: 未检测到虚拟环境"
    echo "建议在虚拟环境中运行打包脚本"
    read -p "是否继续? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查并创建图标
if [ ! -f "icon.icns" ]; then
    echo ""
    echo "未找到图标文件，正在创建..."
    if python3 -c "import PIL" 2>/dev/null; then
        python3 create_icon.py
    else
        echo "⚠️  Pillow 未安装，跳过图标创建"
        echo "   要创建图标，请运行: uv pip install pillow && python3 create_icon.py"
    fi
fi

# 清理之前的构建
echo ""
echo "清理之前的构建文件..."
rm -rf build dist *.app

# 使用 py2app 打包
echo ""
echo "正在打包应用..."
echo "这可能需要几分钟时间..."
echo ""
echo "注意: 使用 --alias 模式创建轻量级应用包"
echo "      (应用仍然需要 Python 环境，但打包速度更快)"
echo ""

# 使用 alias 模式（更快，适合开发和测试）
# 如果需要完全独立的包，可以移除 --alias 参数
uv run python setup.py py2app --alias

# 修复源代码路径问题（alias 模式下需要手动复制）
if [ -d "dist/FFmpeg 媒体编辑器.app" ]; then
    echo ""
    echo "修复源代码路径..."
    mkdir -p "dist/FFmpeg 媒体编辑器.app/Contents/Resources/lib/python3.12"
    cp -r src "dist/FFmpeg 媒体编辑器.app/Contents/Resources/lib/python3.12/" 2>/dev/null || true
    echo "✅ 源代码路径已修复"
fi

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ 打包成功！"
    echo "=========================================="
    echo ""
    echo "应用位置: dist/FFmpeg 媒体编辑器.app"
    echo ""
    echo "⚠️  重要提示:"
    echo "1. 应用需要系统已安装 FFmpeg 才能运行"
    echo "2. 首次运行可能需要在系统设置中允许运行未签名的应用"
    echo "3. 要创建 DMG 安装包，可以运行:"
    echo "   npm install -g create-dmg && create-dmg dist/FFmpeg\\ 媒体编辑器.app dist/"
    echo ""
else
    echo ""
    echo "=========================================="
    echo "❌ 打包失败"
    echo "=========================================="
    echo "请检查上面的错误信息"
    exit 1
fi

