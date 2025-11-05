"""
输出预览组件
"""
import customtkinter as ctk
from pathlib import Path
from typing import Optional
import os
import subprocess
import platform


class OutputPreviewPanel:
    """输出预览面板"""
    
    def __init__(self, parent):
        """
        初始化输出预览面板
        
        Args:
            parent: 父容器
        """
        self.parent = parent
        self.output_file = None
        
        # 创建主框架
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=3, pady=3)
        
        # 标题
        title_label = ctk.CTkLabel(
            self.frame,
            text="处理后素材",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(pady=3)
        
        # 预览区域（自适应，但设置最小高度）
        self.preview_frame = ctk.CTkFrame(self.frame)
        self.preview_frame.pack(fill="both", expand=True, padx=3, pady=3)
        self.preview_frame.configure(height=300)  # 设置最小高度
        
        # 初始状态提示
        self.info_label = ctk.CTkLabel(
            self.preview_frame,
            text="处理完成后将在此显示预览",
            font=ctk.CTkFont(size=14),
            text_color="gray",
            wraplength=400
        )
        self.info_label.pack(pady=50)
        
        # 下载按钮（初始隐藏）
        self.download_btn = None
    
    def load_output(self, file_path: str):
        """加载输出文件"""
        self.output_file = file_path
        file_ext = Path(file_path).suffix.lower()
        
        # 清除旧内容
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        
        if file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv']:
            self.show_video_preview(file_path)
        elif file_ext in ['.mp3', '.wav', '.aac', '.flac', '.ogg']:
            self.show_audio_preview(file_path)
        elif file_ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp']:
            self.show_image_preview(file_path)
        else:
            self.info_label = ctk.CTkLabel(
                self.preview_frame,
                text=f"不支持预览的文件类型: {file_ext}",
                font=ctk.CTkFont(size=14)
            )
            self.info_label.pack(pady=20)
        
        # 显示下载按钮
        self.show_download_button(file_path)
    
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
            
            info_text = f"视频文件: {file_name}\n文件大小: {file_size:.2f} MB\n处理完成！"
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

处理完成！"""
            
            info_label = ctk.CTkLabel(
                self.preview_frame,
                text=preview_text,
                font=ctk.CTkFont(size=14),
                wraplength=400
            )
            info_label.pack(pady=20)
            
            # 预览按钮
            preview_btn = ctk.CTkButton(
                self.preview_frame,
                text="预览",
                command=lambda: self.open_in_system_player(file_path),
                width=150,
                height=35
            )
            preview_btn.pack(pady=10)
        except Exception as e:
            # 如果播放器初始化失败，显示错误信息
            error_text = f"视频预览失败: {str(e)}\n\n可以使用系统播放器打开文件"
            info_label = ctk.CTkLabel(
                self.preview_frame,
                text=error_text,
                font=ctk.CTkFont(size=12),
                wraplength=400
            )
            info_label.pack(pady=20)
            
            preview_btn = ctk.CTkButton(
                self.preview_frame,
                text="在系统播放器中打开",
                command=lambda: self.open_in_system_player(file_path),
                width=150,
                height=35
            )
            preview_btn.pack(pady=10)
    
    def show_audio_preview(self, file_path: str):
        """显示音频预览"""
        file_name = Path(file_path).name
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
        
        preview_text = f"""音频文件: {file_name}
文件大小: {file_size:.2f} MB

处理完成！"""
        
        info_label = ctk.CTkLabel(
            self.preview_frame,
            text=preview_text,
            font=ctk.CTkFont(size=14),
            wraplength=400
        )
        info_label.pack(pady=20)
        
        # 预览按钮
        preview_btn = ctk.CTkButton(
            self.preview_frame,
            text="预览",
            command=lambda: self.open_in_system_player(file_path),
            width=150,
            height=35
        )
        preview_btn.pack(pady=10)
    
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
            file_name = Path(file_path).name
            file_size = os.path.getsize(file_path) / (1024 * 1024)
            info_label = ctk.CTkLabel(
                self.preview_frame,
                text=f"图片文件: {file_name}\n文件大小: {file_size:.2f} MB",
                font=ctk.CTkFont(size=14)
            )
            info_label.pack(pady=20)
        except Exception as e:
            info_label = ctk.CTkLabel(
                self.preview_frame,
                text=f"预览失败: {str(e)}",
                font=ctk.CTkFont(size=14)
            )
            info_label.pack(pady=20)
    
    def show_download_button(self, file_path: str):
        """显示下载按钮"""
        # 如果已存在下载按钮，先销毁
        if self.download_btn:
            self.download_btn.destroy()
        
        self.download_btn = ctk.CTkButton(
            self.frame,
            text="下载文件",
            command=lambda: self.download_file(file_path),
            width=200,
            height=40,
            font=ctk.CTkFont(size=16),
            fg_color="green",
            hover_color="darkgreen"
        )
        self.download_btn.pack(pady=20)
    
    def download_file(self, file_path: str):
        """下载文件（打开文件所在目录）"""
        try:
            system = platform.system()
            if system == "Darwin":  # macOS
                subprocess.run(["open", "-R", file_path])
            elif system == "Windows":
                import os
                os.startfile(os.path.dirname(file_path))
            else:  # Linux
                subprocess.run(["xdg-open", os.path.dirname(file_path)])
        except Exception as e:
            print(f"无法打开文件目录: {str(e)}")
    
    def open_in_system_player(self, file_path: str):
        """在系统播放器中打开文件"""
        try:
            system = platform.system()
            if system == "Darwin":  # macOS
                subprocess.run(["open", file_path])
            elif system == "Windows":
                import os
                os.startfile(file_path)
            else:  # Linux
                subprocess.run(["xdg-open", file_path])
        except Exception as e:
            print(f"无法打开文件: {str(e)}")
    
    def clear(self):
        """清空预览"""
        for widget in self.preview_frame.winfo_children():
            widget.destroy()
        
        if self.download_btn:
            self.download_btn.destroy()
            self.download_btn = None
        
        self.info_label = ctk.CTkLabel(
            self.preview_frame,
            text="处理完成后将在此显示预览",
            font=ctk.CTkFont(size=14),
            text_color="gray",
            wraplength=400
        )
        self.info_label.pack(pady=50)
        self.output_file = None
    
    def destroy(self):
        """销毁组件"""
        self.frame.destroy()

