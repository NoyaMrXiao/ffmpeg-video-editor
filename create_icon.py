"""
创建应用图标
生成多尺寸的图标文件并转换为 macOS .icns 格式
"""
import os
import sys

def create_icon_image(size=1024):
    """创建图标图像"""
    from PIL import Image, ImageDraw
    
    # 创建新图像，使用透明背景
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 绘制背景圆形（渐变蓝色）
    center = size // 2
    radius = int(size * 0.45)
    
    # 绘制外圈（深蓝色）
    draw.ellipse(
        [center - radius, center - radius, center + radius, center + radius],
        fill=(0, 102, 204, 255),  # 蓝色
        outline=(0, 51, 102, 255),
        width=max(2, size // 128)
    )
    
    # 绘制内圈（浅蓝色）
    inner_radius = int(radius * 0.8)
    draw.ellipse(
        [center - inner_radius, center - inner_radius, 
         center + inner_radius, center + inner_radius],
        fill=(51, 153, 255, 255)  # 浅蓝色
    )
    
    # 绘制播放/编辑符号（简化的视频图标）
    # 绘制一个三角形（播放按钮）
    triangle_size = int(size * 0.25)
    triangle_points = [
        (center - triangle_size // 2, center - triangle_size),
        (center - triangle_size // 2, center + triangle_size),
        (center + triangle_size, center)
    ]
    draw.polygon(triangle_points, fill=(255, 255, 255, 255))
    
    # 绘制底部的小矩形（表示媒体文件）
    rect_width = int(size * 0.15)
    rect_height = int(size * 0.08)
    rect_x = center - rect_width // 2
    rect_y = center + int(radius * 0.6)
    draw.rectangle(
        [rect_x, rect_y, rect_x + rect_width, rect_y + rect_height],
        fill=(255, 255, 255, 255)
    )
    
    return img

def create_iconset():
    """创建图标集并转换为 .icns 格式"""
    print("正在创建应用图标...")
    
    # 创建 iconset 目录
    iconset_dir = "icon.iconset"
    if os.path.exists(iconset_dir):
        import shutil
        shutil.rmtree(iconset_dir)
    os.makedirs(iconset_dir)
    
    # macOS 需要的图标尺寸
    icon_sizes = [
        (16, "icon_16x16.png"),
        (32, "icon_16x16@2x.png"),
        (32, "icon_32x32.png"),
        (64, "icon_32x32@2x.png"),
        (128, "icon_128x128.png"),
        (256, "icon_128x128@2x.png"),
        (256, "icon_256x256.png"),
        (512, "icon_256x256@2x.png"),
        (512, "icon_512x512.png"),
        (1024, "icon_512x512@2x.png"),
    ]
    
    print(f"生成 {len(icon_sizes)} 个不同尺寸的图标...")
    
    # 生成所有尺寸的图标
    for size, filename in icon_sizes:
        icon = create_icon_image(size)
        filepath = os.path.join(iconset_dir, filename)
        icon.save(filepath, "PNG")
        print(f"  ✓ 已创建 {filename} ({size}x{size})")
    
    # 转换为 .icns 格式
    print("\n正在转换为 .icns 格式...")
    icns_path = "icon.icns"
    
    # 使用 iconutil 命令（macOS 自带工具）
    import subprocess
    try:
        subprocess.run(
            ['iconutil', '-c', 'icns', iconset_dir, '-o', icns_path],
            check=True,
            capture_output=True
        )
        print(f"✅ 图标创建成功: {icns_path}")
        
        # 清理 iconset 目录
        import shutil
        shutil.rmtree(iconset_dir)
        print("✅ 已清理临时文件")
        
        return icns_path
    except subprocess.CalledProcessError as e:
        print(f"❌ 转换失败: {e.stderr.decode() if e.stderr else str(e)}")
        print("\n提示: 请确保在 macOS 系统上运行此脚本")
        return None
    except FileNotFoundError:
        print("❌ 未找到 iconutil 命令")
        print("提示: 请确保在 macOS 系统上运行此脚本")
        return None

if __name__ == "__main__":
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("❌ 错误: 需要安装 Pillow 库")
        print("\n请运行以下命令安装:")
        print("  uv pip install pillow")
        print("或:")
        print("  pip3 install pillow")
        print("\n然后重新运行此脚本:")
        print("  python3 create_icon.py")
        sys.exit(1)
    
    result = create_iconset()
    if result:
        print(f"\n🎉 图标文件已创建: {result}")
        print("✅ 现在可以在打包时使用此图标文件了")
        print("   运行 ./build_mac_app.sh 或 python3 setup.py py2app")
    else:
        print("\n⚠️  图标创建失败，但 iconset 文件已生成")
        iconset_path = os.path.join(os.getcwd(), 'icon.iconset')
        if os.path.exists(iconset_path):
            print(f"可以手动运行:")
            print(f"  iconutil -c icns {iconset_path} -o icon.icns")

