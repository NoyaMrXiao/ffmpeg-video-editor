"""
预览组件
"""
import customtkinter as ctk
from pathlib import Path
from typing import Optional
import os


class PreviewPanel:
    """预览面板"""
    
    def __init__(self, parent, file_path: Optional[str] = None):
        """
        初始化预览面板
        
        Args:
            parent: 父容器
            file_path: 文件路径
        """
        self.parent = parent
        self.file_path = file_path
        
        # 创建主框架
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=3, pady=3)
        
        # 标题
        title_label = ctk.CTkLabel(
            self.frame,
            text="文件预览",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(pady=3)
        
        # 预览区域（自适应，但设置最小高度）
        self.preview_frame = ctk.CTkFrame(self.frame)
        self.preview_frame.pack(fill="both", expand=True, padx=3, pady=3)
        self.preview_frame.configure(height=300)  # 设置最小高度
        
        # 文件信息标签
        self.info_label = ctk.CTkLabel(
            self.preview_frame,
            text="暂无预览",
            font=ctk.CTkFont(size=14),
            wraplength=400
        )
        self.info_label.pack(pady=20)
        
        if file_path:
            self.load_preview(file_path)
    
    def load_preview(self, file_path: str):
        """加载预览"""
        self.file_path = file_path
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv']:
            self.show_video_preview(file_path)
        elif file_ext in ['.mp3', '.wav', '.aac', '.flac', '.ogg']:
            self.show_audio_preview(file_path)
        elif file_ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp']:
            self.show_image_preview(file_path)
        else:
            self.info_label.configure(text=f"不支持预览的文件类型: {file_ext}")
    
    def show_video_preview(self, file_path: str):
        """显示视频预览"""
        # 清除旧内容
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        
        # 尝试使用应用内视频播放器
        try:
            from .video_player import VideoPlayer
            
            # 显示文件信息
            file_name = Path(file_path).name
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
            
            info_text = f"视频文件: {file_name}\n文件大小: {file_size:.2f} MB"
            info_label = ctk.CTkLabel(
                self.preview_frame,
                text=info_text,
                font=ctk.CTkFont(size=12)
            )
            info_label.pack(pady=5)
            
            # 创建视频播放器（根据容器大小自适应）
            player_container = ctk.CTkFrame(self.preview_frame)
            player_container.pack(fill="both", expand=True, padx=3, pady=3)
            
            # 动态计算大小，但限制最大尺寸，设置最小高度
            self.video_player = VideoPlayer(player_container, file_path, max_width=350, max_height=280, min_height=250)
            
        except ImportError:
            # 如果没有 opencv-python，回退到系统播放器
            file_name = Path(file_path).name
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
            
            preview_text = f"""视频文件: {file_name}
文件大小: {file_size:.2f} MB

提示: 需要安装 opencv-python 库以启用应用内视频预览
您可以使用系统播放器打开文件进行预览"""
            
            self.info_label = ctk.CTkLabel(
                self.preview_frame,
                text=preview_text,
                font=ctk.CTkFont(size=14),
                wraplength=400
            )
            self.info_label.pack(pady=20)
            
            # 添加打开预览按钮
            self.preview_btn = ctk.CTkButton(
                self.preview_frame,
                text="在系统播放器中打开预览",
                command=lambda: self.open_in_system_player(file_path),
                width=200,
                height=35
            )
            self.preview_btn.pack(pady=10)
        except Exception as e:
            # 如果播放器初始化失败，显示错误信息
            error_text = f"视频预览失败: {str(e)}\n\n可以使用系统播放器打开文件"
            self.info_label = ctk.CTkLabel(
                self.preview_frame,
                text=error_text,
                font=ctk.CTkFont(size=14),
                wraplength=400
            )
            self.info_label.pack(pady=20)
            
            self.preview_btn = ctk.CTkButton(
                self.preview_frame,
                text="在系统播放器中打开预览",
                command=lambda: self.open_in_system_player(file_path),
                width=200,
                height=35
            )
            self.preview_btn.pack(pady=10)
    
    def show_audio_preview(self, file_path: str):
        """显示音频预览"""
        file_name = Path(file_path).name
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
        
        preview_text = f"""音频文件: {file_name}
文件大小: {file_size:.2f} MB

提示: 音频预览功能需要系统播放器支持
您可以使用系统播放器打开文件进行预览"""
        
        self.info_label.configure(text=preview_text)
        
        # 添加打开预览按钮
        if hasattr(self, 'preview_btn'):
            self.preview_btn.destroy()
        
        self.preview_btn = ctk.CTkButton(
            self.preview_frame,
            text="在系统播放器中打开预览",
            command=lambda: self.open_in_system_player(file_path),
            width=200,
            height=35
        )
        self.preview_btn.pack(pady=10)
    
    def show_image_preview(self, file_path: str):
        """显示图片预览"""
        try:
            from PIL import Image, ImageTk
            import tkinter as tk
            
            file_name = Path(file_path).name
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
            
            # 加载图片
            img = Image.open(file_path)
            
            # 调整图片大小以适应预览区域（自适应，设置最小高度）
            max_width = 350
            max_height = 280
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # 转换为 PhotoImage
            photo = ImageTk.PhotoImage(img)
            
            # 清除旧内容
            for widget in self.preview_frame.winfo_children():
                widget.destroy()
            
            # 显示图片
            image_label = tk.Label(
                self.preview_frame,
                image=photo,
                bg=self.frame._apply_appearance_mode(ctk.ThemeManager.theme["CTkFrame"]["fg_color"])
            )
            image_label.image = photo  # 保持引用
            image_label.pack(pady=10)
            
            # 显示文件信息
            info_text = f"{file_name}\n文件大小: {file_size:.2f} MB\n尺寸: {img.width} x {img.height}"
            info_label = ctk.CTkLabel(
                self.preview_frame,
                text=info_text,
                font=ctk.CTkFont(size=12)
            )
            info_label.pack(pady=5)
            
        except ImportError:
            # 如果没有PIL，显示基本信息
            file_name = Path(file_path).name
            file_size = os.path.getsize(file_path) / (1024 * 1024)
            self.info_label.configure(text=f"图片文件: {file_name}\n文件大小: {file_size:.2f} MB\n\n提示: 安装 Pillow 库以启用图片预览")
        except Exception as e:
            self.info_label.configure(text=f"预览失败: {str(e)}")
    
    def open_in_system_player(self, file_path: str):
        """在系统播放器中打开文件"""
        import subprocess
        import platform
        
        try:
            system = platform.system()
            if system == "Darwin":  # macOS
                subprocess.run(["open", file_path])
            elif system == "Windows":
                os.startfile(file_path)
            else:  # Linux
                subprocess.run(["xdg-open", file_path])
        except Exception as e:
            print(f"无法打开文件: {str(e)}")
    
    def destroy(self):
        """销毁组件"""
        self.frame.destroy()

