#!/bin/bash
# 修复应用包的路径问题

APP_PATH="dist/FFmpeg 媒体编辑器.app"
RESOURCES="$APP_PATH/Contents/Resources"
LIB_DIR="$RESOURCES/lib/python3.12"

if [ -d "$APP_PATH" ]; then
    echo "修复应用路径..."
    
    # 确保目录存在
    mkdir -p "$LIB_DIR"
    
    # 复制源代码
    cp -r src "$LIB_DIR/"
    
    # 复制更新后的 main.py
    cp main.py "$RESOURCES/"
    
    echo "✅ 路径修复完成"
    echo "现在可以运行: open '$APP_PATH'"
else
    echo "❌ 应用包不存在: $APP_PATH"
    exit 1
fi

