# FFmpeg 媒体编辑器

一个基于 FFmpeg 和 Python 的桌面媒体编辑工具，提供视频、音频和图片的格式转换、压缩等功能。

## 功能特性

### 视频处理
- 🎬 **视频格式转换**：支持 MP4、AVI、MOV、MKV、WebM 等常见格式
- 📦 **视频压缩**：提供低、中、高三种压缩质量选项
- 📊 **视频信息查看**：显示视频分辨率、时长、编码、帧率等信息
- 🎥 **视频预览**：支持视频播放预览

### 音频处理
- 🎵 **音频格式转换**：支持 MP3、WAV、AAC、FLAC、OGG 等格式
- 🔊 **音频压缩**：可调整音频质量和比特率
- 📈 **音频信息查看**：显示音频采样率、声道、比特率等信息

### 图片处理
- 🖼️ **图片格式转换**：支持 JPEG、PNG、WebP、BMP、TIFF 等格式
- 🎨 **图片压缩**：可调整图片质量和尺寸
- 📐 **图片信息查看**：显示图片尺寸、格式、文件大小等信息

### 界面特性
- 🖥️ **现代化界面**：使用 CustomTkinter 构建的美观桌面应用
- 🌓 **深色主题**：默认深色主题，护眼舒适
- 📱 **响应式布局**：适配不同窗口大小
- 🎯 **直观操作**：简洁明了的用户界面

## 系统要求

- **Python 3.12+**
- **FFmpeg**（需要系统安装）
- **macOS 10.13+**（用于打包的 macOS 应用）

### 安装 FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
从 [FFmpeg 官网](https://ffmpeg.org/download.html) 下载并安装，或使用 Chocolatey：
```bash
choco install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt install ffmpeg
```

## 安装

### 使用 uv（推荐）

1. 安装 uv（如果尚未安装）：
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. 克隆或下载项目后，安装依赖：
```bash
uv sync
```

### 使用 pip

```bash
pip install -r requirements.txt
```

## 运行

### 开发模式

使用 uv 运行：
```bash
uv run python main.py
```

或直接运行：
```bash
uv run main.py
```

### 使用打包的应用（macOS）

直接双击 `dist/FFmpeg 媒体编辑器.app` 或在终端运行：
```bash
open "dist/FFmpeg 媒体编辑器.app"
```

## 使用说明

1. **启动应用**：运行 `main.py` 或打开打包的应用
2. **选择文件**：点击"选择文件"按钮，选择要处理的视频、音频或图片文件
3. **查看信息**：应用会自动显示文件的基本信息（分辨率、时长、编码等）
4. **选择操作**：
   - **格式转换**：选择目标格式，点击"转换格式"
   - **压缩**：选择压缩质量，点击"压缩"
5. **保存文件**：选择保存位置并等待处理完成

## 项目结构

```
ffmpeg-video-editor/
├── main.py                 # 主入口文件
├── setup.py                # py2app 打包配置
├── build_mac_app.sh        # macOS 应用打包脚本
├── patch_py2app.py         # py2app 代码签名补丁
├── create_icon.py          # 应用图标生成脚本
├── pyproject.toml          # 项目配置和依赖
├── icon.icns              # 应用图标
│
├── src/                    # 源代码目录
│   ├── __init__.py
│   ├── core/               # 核心处理模块
│   │   ├── __init__.py
│   │   ├── video.py        # 视频处理
│   │   ├── audio.py        # 音频处理
│   │   └── image.py        # 图片处理
│   └── ui/                 # 用户界面模块
│       ├── __init__.py
│       ├── main_window.py  # 主窗口
│       └── components/     # UI 组件
│           ├── __init__.py
│           ├── navigation.py
│           ├── file_info.py
│           ├── video_panel.py
│           ├── audio_panel.py
│           ├── image_panel.py
│           ├── preview.py
│           ├── output_preview.py
│           └── video_player.py
│
├── build/                  # 构建临时文件
├── dist/                   # 打包输出目录
└── README.md              # 项目说明
```

## 技术栈

- **Python 3.12+** - 编程语言
- **uv** - 快速 Python 包管理器
- **CustomTkinter** - 现代化 Tkinter 界面库
- **ffmpeg-python** - FFmpeg Python 绑定
- **OpenCV** - 视频处理和预览
- **Pillow** - 图片处理
- **py2app** - macOS 应用打包工具

## 开发

### 添加新依赖

使用 uv：
```bash
uv add <package-name>
```

### 运行开发环境

```bash
# 同步依赖
uv sync

# 激活虚拟环境（可选）
source .venv/bin/activate  # macOS/Linux
# 或
.venv\Scripts\activate      # Windows

# 运行应用
python main.py
```

### 代码结构说明

- `src/core/` - 核心业务逻辑，包含视频、音频、图片处理类
- `src/ui/` - 用户界面，包含主窗口和各个功能面板
- `main.py` - 应用入口，处理打包后的模块导入问题

## 打包 macOS 应用

### 前提条件

1. 安装 py2app 和 Pillow：
```bash
uv pip install py2app pillow
```

2. 确保已安装所有依赖：
```bash
uv sync
```

3. （可选）创建应用图标：
```bash
python3 create_icon.py
```
这将生成 `icon.icns` 文件，打包时会自动使用。

### 打包步骤

#### 方法一：使用打包脚本（推荐）

```bash
chmod +x build_mac_app.sh
./build_mac_app.sh
```

#### 方法二：手动打包

使用 alias 模式（快速，适合开发测试）：
```bash
uv run python setup.py py2app --alias
```

使用完整模式（独立应用，体积较大）：
```bash
uv run python setup.py py2app
```

打包完成后，应用将位于 `dist/FFmpeg 媒体编辑器.app`

### 打包后的处理

打包脚本会自动：
1. 清理之前的构建文件
2. 复制源代码到应用包
3. 修复路径问题

如果手动打包，需要手动复制源代码：
```bash
mkdir -p "dist/FFmpeg 媒体编辑器.app/Contents/Resources/lib/python3.12"
cp -r src "dist/FFmpeg 媒体编辑器.app/Contents/Resources/lib/python3.12/"
```

### 注意事项

1. **FFmpeg 依赖**：打包的应用需要系统已安装 FFmpeg。用户在运行应用前需要先安装 FFmpeg：
   ```bash
   brew install ffmpeg
   ```

2. **首次运行**：macOS 可能会阻止运行未签名的应用。如果遇到此问题：
   - 右键点击应用，选择"打开"
   - 或者在"系统设置" > "隐私与安全性"中允许运行

3. **代码签名**（可选）：如果要发布到 App Store 或避免安全警告，需要进行代码签名：
   ```bash
   codesign --deep --force --verify --verbose --sign "Developer ID Application: Your Name" "dist/FFmpeg 媒体编辑器.app"
   ```

4. **创建 DMG**（可选）：可以使用 `create-dmg` 创建安装包：
   ```bash
   npm install -g create-dmg
   create-dmg "dist/FFmpeg 媒体编辑器.app" dist/
   ```

## 调试和故障排除

### 调试打包后的应用

如果打包后的应用无法启动，可以在终端直接运行以查看错误信息：

```bash
dist/FFmpeg\ 媒体编辑器.app/Contents/MacOS/FFmpeg\ 媒体编辑器
```

这将显示应用的 stdout 和 stderr 输出，帮助诊断问题。

### 常见问题

#### 1. 导入错误

如果遇到 `ModuleNotFoundError` 或 `FileNotFoundError`：
- 确保源代码已正确复制到应用包的 `Contents/Resources/lib/python3.12/` 目录
- 检查 `main.py` 中的路径修复逻辑是否正确

#### 2. FFmpeg 未找到

如果提示找不到 FFmpeg：
- 确保系统已安装 FFmpeg：`brew install ffmpeg`
- 检查 FFmpeg 是否在 PATH 中：`which ffmpeg`

#### 3. 应用无法启动

- 检查终端输出以查看具体错误
- 确保所有依赖都已正确打包
- 尝试重新打包应用

#### 4. 代码签名问题

如果遇到代码签名错误：
- 应用已配置为跳过签名错误（见 `patch_py2app.py`）
- 如需签名，请使用开发者证书进行签名

### 开发模式 vs 打包模式

- **开发模式**：直接运行 `main.py`，使用正常的 Python 导入机制
- **打包模式**：使用 py2app 打包，`main.py` 会自动检测并修复导入路径

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

---

**注意**：本项目使用 FFmpeg 进行媒体处理，请确保遵守相关格式的许可证要求。
