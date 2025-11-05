"""
macOS 应用打包配置
使用 py2app 打包为 macOS 应用
"""
# 应用代码签名补丁（跳过签名错误）
try:
    import patch_py2app
except ImportError:
    pass

# 跳过 tkinter 补丁（暂时禁用）
# try:
#     import py2app_setup
# except ImportError:
#     pass

from setuptools import setup
import sys
import os

# 确保使用 Python 3
if sys.version_info < (3, 8):
    print("错误: 需要 Python 3.8 或更高版本")
    sys.exit(1)

APP = ['main.py']
DATA_FILES = []

# 设置 Tcl/Tk 路径（macOS）
# 注意：py2app 会自动处理 Tcl/Tk，通常不需要手动设置

OPTIONS = {
    'argv_emulation': False,
    'packages': [
        'customtkinter',
        'PIL',
        'PIL._tkinter_finder',
        'cv2',
        'ffmpeg',
        'src',
        'src.core',
        'src.ui',
        'src.ui.components',
    ],
    'resources': [
        # 确保源代码目录被包含
        'src',
    ],
    'includes': [
        'customtkinter',
        'PIL',
        'PIL.Image',
        'PIL.ImageTk',
        'cv2',
        'tkinter',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'threading',
        'subprocess',
        'json',
        'os',
        'pathlib',
        'typing',
    ],
    'excludes': [
        'matplotlib',
        'numpy.tests',
        'scipy',
        'pandas',
        'pytest',
        'unittest',
        'setuptools',
        'distutils',
    ],
    'iconfile': 'icon.icns' if os.path.exists('icon.icns') else None,  # 图标文件路径
    'plist': {
        'CFBundleName': 'FFmpeg 媒体编辑器',
        'CFBundleDisplayName': 'FFmpeg 媒体编辑器',
        'CFBundleGetInfoString': '一个基于 FFmpeg 的桌面媒体编辑工具',
        'CFBundleIdentifier': 'com.ffmpeg.videoeditor',
        'CFBundleVersion': '0.1.0',
        'CFBundleShortVersionString': '0.1.0',
        'NSHumanReadableCopyright': 'Copyright © 2025',
        'NSHighResolutionCapable': True,
        'NSRequiresAquaSystemAppearance': False,
        'LSMinimumSystemVersion': '10.13.0',  # macOS High Sierra
        'NSPrincipalClass': 'NSApplication',
    },
    'optimize': 0,  # 禁用优化，确保使用 .py 文件而不是 .pyc
    'compressed': True,
    'semi_standalone': False,
    'site_packages': True,
}

setup(
    name='FFmpeg 媒体编辑器',
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)

