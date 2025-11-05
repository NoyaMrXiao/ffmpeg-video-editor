"""
主窗口
"""
import customtkinter as ctk
import tkinter as tk
import tkinter.filedialog as filedialog
from pathlib import Path
from typing import Optional

from ..core import VideoProcessor, AudioProcessor, ImageProcessor
from .components import NavigationBar, FileInfoPanel, VideoPanel, AudioPanel, ImagePanel, PreviewPanel, OutputPreviewPanel


class MainWindow(ctk.CTk):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        
        # 配置窗口
        self.title("FFmpeg 媒体编辑器")
        self.geometry("1200x800")
        self.minsize(1000, 600)  # 设置最小窗口大小
        
        # 设置主题
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # 初始化处理器
        self.video_processor = None
        self.audio_processor = None
        self.image_processor = None
        
        try:
            self.video_processor = VideoProcessor()
            self.audio_processor = AudioProcessor()
            self.image_processor = ImageProcessor()
        except RuntimeError as e:
            self.show_error(str(e))
        
        # 当前选择的文件
        self.current_file = None
        self.current_file_type = None  # 'video', 'audio', 'image'
        
        # 当前显示的面板
        self.current_panel = None
        self.input_preview = None
        self.output_preview = None
        self.operation_panel = None
        self.operation_tabview = None
        
        # 导航栏引用（用于动态启用/禁用菜单）
        self.navigation = None
        
        # 创建界面
        self.create_widgets()
    
    def create_widgets(self):
        """创建界面组件"""
        
        # 主标题栏
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        # 标题和选择素材按钮
        title_container = ctk.CTkFrame(header_frame)
        title_container.pack(fill="x", padx=20, pady=10)
        
        title_label = ctk.CTkLabel(
            title_container,
            text="FFmpeg 媒体编辑器",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left")
        
        # 选择素材按钮（始终显示在顶部）
        self.select_file_header_btn = ctk.CTkButton(
            title_container,
            text="选择素材",
            command=self.select_file,
            width=120,
            height=35,
            fg_color="blue",
            hover_color="darkblue"
        )
        self.select_file_header_btn.pack(side="right", padx=10)
        
        # 主内容区域（使用 PanedWindow 实现可调整大小的分割器）
        self.content_frame = tk.PanedWindow(
            self,
            orient=tk.HORIZONTAL,
            sashwidth=8,
            sashrelief=tk.RAISED,
            bg=ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1] if ctk.get_appearance_mode() == "Dark" else ctk.ThemeManager.theme["CTkFrame"]["fg_color"][0]
        )
        self.content_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 左侧：输入区域
        self.left_frame = ctk.CTkFrame(self.content_frame)
        self.content_frame.add(self.left_frame, width=600, minsize=300)
        
        # 右侧：输出区域
        self.right_frame = ctk.CTkFrame(self.content_frame)
        self.content_frame.add(self.right_frame, width=600, minsize=300)
        
        # 右侧标题
        right_title = ctk.CTkLabel(
            self.right_frame,
            text="处理后素材",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        right_title.pack(pady=5)
        
        # 创建输出预览面板
        self.output_preview = OutputPreviewPanel(self.right_frame)
        
        # 默认显示文件选择界面
        self.show_file_selection_screen()
        
        # 底部状态栏
        self.create_status_bar()
    
    def create_status_bar(self):
        """创建状态栏"""
        status_frame = ctk.CTkFrame(self)
        status_frame.pack(fill="x", padx=0, pady=0)
        
        # 使用 Textbox 以便可以选择和复制文本
        self.status_textbox = ctk.CTkTextbox(
            status_frame,
            height=30,
            font=ctk.CTkFont(size=12),
            wrap="none"
        )
        self.status_textbox.pack(side="left", fill="x", expand=True, padx=10, pady=5)
        self.status_textbox.insert("1.0", "就绪")
        self.status_textbox.configure(state="disabled")  # 禁用编辑，但允许选择和复制
        
        self.progress_bar = ctk.CTkProgressBar(status_frame, width=300)
        self.progress_bar.pack(side="right", padx=10, pady=5)
        self.progress_bar.set(0)
    
    def show_file_selection_screen(self):
        """显示文件选择界面"""
        self.clear_left_content()
        
        welcome_label = ctk.CTkLabel(
            self.left_frame,
            text="欢迎使用 FFmpeg 媒体编辑器",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        welcome_label.pack(pady=50)
        
        desc_label = ctk.CTkLabel(
            self.left_frame,
            text="请上传要处理的素材",
            font=ctk.CTkFont(size=18)
        )
        desc_label.pack(pady=20)
        
        # 文件选择按钮
        select_btn = ctk.CTkButton(
            self.left_frame,
            text="上传素材",
            command=self.select_file,
            width=200,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        select_btn.pack(pady=30)
        
        self.file_label = ctk.CTkLabel(
            self.left_frame,
            text="未选择文件",
            font=ctk.CTkFont(size=14)
        )
        self.file_label.pack(pady=10)
    
    def show_file_with_preview(self):
        """显示文件预览和操作选项"""
        self.clear_left_content()
        
        # 左侧标题
        left_title = ctk.CTkLabel(
            self.left_frame,
            text="原素材",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        left_title.pack(pady=3)
        
        # 原素材预览（自适应大小，但设置最小高度）
        preview_container = ctk.CTkFrame(self.left_frame)
        preview_container.pack(fill="x", padx=3, pady=3)
        preview_container.configure(height=350)  # 设置最小高度
        
        self.input_preview = PreviewPanel(preview_container, self.current_file)
        
        # 操作选项区域 - 使用选项卡视图
        self.create_operation_tabs()
        
        # 更换文件按钮（放在底部）
        change_file_btn = ctk.CTkButton(
            self.left_frame,
            text="更换素材",
            command=self.select_file,
            width=150,
            height=30,
            fg_color="gray",
            hover_color="darkgray",
            font=ctk.CTkFont(size=12)
        )
        change_file_btn.pack(side="bottom", pady=5)
    
    def create_operation_tabs(self):
        """创建操作选项卡"""
        if not self.current_file_type:
            return
        
        # 操作区域标题
        operations_label = ctk.CTkLabel(
            self.left_frame,
            text="编辑功能",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        operations_label.pack(pady=(5, 3))
        
        # 使用选项卡视图
        self.operation_tabview = ctk.CTkTabview(self.left_frame)
        self.operation_tabview.pack(fill="both", expand=True, padx=5, pady=3)
        
        if self.current_file_type == 'video':
            # 视频压缩选项卡
            compress_tab = self.operation_tabview.add("压缩")
            self._create_video_compress_panel(compress_tab)
            
            # 转格式选项卡
            convert_tab = self.operation_tabview.add("转格式")
            self._create_video_convert_panel(convert_tab)
            
        elif self.current_file_type == 'audio':
            # 音频压缩选项卡
            compress_tab = self.operation_tabview.add("压缩")
            self._create_audio_compress_panel(compress_tab)
            
            # 转格式选项卡
            convert_tab = self.operation_tabview.add("转格式")
            self._create_audio_convert_panel(convert_tab)
            
        elif self.current_file_type == 'image':
            # 图片压缩选项卡
            compress_tab = self.operation_tabview.add("压缩")
            self._create_image_compress_panel(compress_tab)
            
            # 转格式选项卡
            convert_tab = self.operation_tabview.add("转格式")
            self._create_image_convert_panel(convert_tab)
            
            # 调整大小选项卡
            resize_tab = self.operation_tabview.add("调整大小")
            self._create_image_resize_panel(resize_tab)
    
    def _create_video_compress_panel(self, parent):
        """创建视频压缩面板"""
        if not self.video_processor:
            ctk.CTkLabel(parent, text="视频处理器未初始化").pack(pady=20)
            return
        
        panel = VideoPanel(
            parent,
            self.video_processor,
            input_file=self.current_file,
            on_status_update=self.update_status,
            on_output_ready=self.on_output_ready
        )
        panel.show_compress_ui()
    
    def _create_video_convert_panel(self, parent):
        """创建视频转格式面板"""
        if not self.video_processor:
            ctk.CTkLabel(parent, text="视频处理器未初始化").pack(pady=20)
            return
        
        panel = VideoPanel(
            parent,
            self.video_processor,
            input_file=self.current_file,
            on_status_update=self.update_status,
            on_output_ready=self.on_output_ready
        )
        panel.show_convert_ui()
    
    def _create_audio_compress_panel(self, parent):
        """创建音频压缩面板"""
        if not self.audio_processor:
            ctk.CTkLabel(parent, text="音频处理器未初始化").pack(pady=20)
            return
        
        panel = AudioPanel(
            parent,
            self.audio_processor,
            input_file=self.current_file,
            on_status_update=self.update_status,
            on_output_ready=self.on_output_ready
        )
        panel.show_compress_ui()
    
    def _create_audio_convert_panel(self, parent):
        """创建音频转格式面板"""
        if not self.audio_processor:
            ctk.CTkLabel(parent, text="音频处理器未初始化").pack(pady=20)
            return
        
        panel = AudioPanel(
            parent,
            self.audio_processor,
            input_file=self.current_file,
            on_status_update=self.update_status,
            on_output_ready=self.on_output_ready
        )
        panel.show_convert_ui()
    
    def _create_image_compress_panel(self, parent):
        """创建图片压缩面板"""
        if not self.image_processor:
            ctk.CTkLabel(parent, text="图片处理器未初始化").pack(pady=20)
            return
        
        panel = ImagePanel(
            parent,
            self.image_processor,
            input_file=self.current_file,
            on_status_update=self.update_status,
            on_output_ready=self.on_output_ready
        )
        panel.show_compress_ui()
    
    def _create_image_convert_panel(self, parent):
        """创建图片转格式面板"""
        if not self.image_processor:
            ctk.CTkLabel(parent, text="图片处理器未初始化").pack(pady=20)
            return
        
        panel = ImagePanel(
            parent,
            self.image_processor,
            input_file=self.current_file,
            on_status_update=self.update_status,
            on_output_ready=self.on_output_ready
        )
        panel.show_convert_ui()
    
    def _create_image_resize_panel(self, parent):
        """创建图片调整大小面板"""
        if not self.image_processor:
            ctk.CTkLabel(parent, text="图片处理器未初始化").pack(pady=20)
            return
        
        panel = ImagePanel(
            parent,
            self.image_processor,
            input_file=self.current_file,
            on_status_update=self.update_status,
            on_output_ready=self.on_output_ready
        )
        panel.show_resize_ui()
    
    
    def on_output_ready(self, output_path: str):
        """输出文件就绪回调"""
        # 在右侧显示输出预览
        if self.output_preview:
            self.output_preview.load_output(output_path)
    
    def clear_left_content(self):
        """清空左侧内容"""
        try:
            # 获取所有子组件
            children = list(self.left_frame.winfo_children())
            for widget in children:
                try:
                    # 检查组件是否仍然有效
                    if widget.winfo_exists():
                        widget.destroy()
                except Exception:
                    # 如果组件已经被销毁或无效，忽略错误
                    pass
        except Exception:
            # 如果获取子组件失败，忽略错误
            pass
        
        if self.input_preview:
            try:
                if hasattr(self.input_preview, 'destroy'):
                    self.input_preview.destroy()
            except Exception:
                pass
            self.input_preview = None
        
        if self.operation_panel:
            try:
                if hasattr(self.operation_panel, 'destroy'):
                    self.operation_panel.destroy()
            except Exception:
                pass
            self.operation_panel = None
        
        self.operation_tabview = None
    
    def clear_content(self):
        """清空内容区域（兼容旧方法）"""
        self.clear_left_content()
    
    def show_error_screen(self, message: str):
        """显示错误提示界面"""
        error_label = ctk.CTkLabel(
            self.left_frame,
            text=message,
            font=ctk.CTkFont(size=18),
            text_color="red"
        )
        error_label.pack(pady=50)
        
        select_btn = ctk.CTkButton(
            self.left_frame,
            text="选择文件",
            command=self.select_file,
            width=200,
            height=40
        )
        select_btn.pack(pady=20)
    
    def select_file(self):
        """选择文件"""
        file_path = filedialog.askopenfilename(
            title="选择文件",
            filetypes=[
                ("视频文件", "*.mp4 *.avi *.mov *.mkv *.webm *.flv"),
                ("音频文件", "*.mp3 *.wav *.aac *.flac *.ogg"),
                ("图片文件", "*.jpg *.jpeg *.png *.webp *.bmp"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            self.current_file = file_path
            file_name = Path(file_path).name
            file_ext = Path(file_path).suffix.lower()
            
            # 确定文件类型
            if file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv']:
                self.current_file_type = 'video'
            elif file_ext in ['.mp3', '.wav', '.aac', '.flac', '.ogg']:
                self.current_file_type = 'audio'
            elif file_ext in ['.jpg', '.jpeg', '.png', '.webp', '.bmp']:
                self.current_file_type = 'image'
            else:
                self.current_file_type = None
            
            # 清空右侧输出预览
            if self.output_preview:
                self.output_preview.clear()
            
            # 显示文件预览和操作选项
            self.show_file_with_preview()
            self.update_status(f"已选择文件: {file_name}")
    
    def update_status(self, message: str):
        """更新状态栏"""
        self.status_textbox.configure(state="normal")
        self.status_textbox.delete("1.0", "end")
        self.status_textbox.insert("1.0", message)
        self.status_textbox.configure(state="disabled")
    
    def show_error(self, message: str):
        """显示错误消息"""
        self.update_status(f"错误: {message}")
        print(f"错误: {message}")


def main():
    """主函数"""
    app = MainWindow()
    app.mainloop()

