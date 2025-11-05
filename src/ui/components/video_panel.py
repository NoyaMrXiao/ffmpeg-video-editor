"""
视频处理面板组件
"""
import customtkinter as ctk
import tkinter.filedialog as filedialog
import threading
from typing import Optional, Callable


class VideoPanel:
    """视频处理面板"""
    
    def __init__(self, parent, processor, input_file: Optional[str] = None, on_status_update: Optional[Callable] = None, on_output_ready: Optional[Callable] = None):
        """
        初始化视频处理面板
        
        Args:
            parent: 父容器
            processor: VideoProcessor 实例
            input_file: 输入文件路径
            on_status_update: 状态更新回调函数
            on_output_ready: 输出文件就绪回调函数
        """
        self.parent = parent
        self.processor = processor
        self.input_file = input_file
        self.on_status_update = on_status_update or (lambda msg: None)
        self.on_output_ready = on_output_ready or (lambda path: None)
        
        # 创建主框架
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 当前操作类型
        self.current_operation = None
        
        # 创建默认界面
        self.show_default()
    
    def show_default(self):
        """显示默认界面"""
        self.clear_panel()
        
        desc_label = ctk.CTkLabel(
            self.frame,
            text="请选择操作",
            font=ctk.CTkFont(size=16)
        )
        desc_label.pack(pady=10)
    
    def show_compress_ui(self):
        """显示视频压缩界面"""
        self.clear_panel()
        self.current_operation = "compress"
        
        # 质量选择
        quality_frame = ctk.CTkFrame(self.frame)
        quality_frame.pack(pady=5, fill="x", padx=5)
        
        ctk.CTkLabel(
            quality_frame,
            text="压缩质量:",
            font=ctk.CTkFont(size=12)
        ).pack(pady=3)
        
        self.quality_var = ctk.StringVar(value="medium")
        qualities = [("低质量（高压缩）", "low"), 
                     ("中等质量", "medium"),
                     ("高质量（低压缩）", "high")]
        
        for text, value in qualities:
            radio = ctk.CTkRadioButton(
                quality_frame,
                text=text,
                variable=self.quality_var,
                value=value,
                font=ctk.CTkFont(size=12)
            )
            radio.pack(pady=2)
        
        # 压缩按钮
        compress_btn = ctk.CTkButton(
            self.frame,
            text="开始压缩",
            command=self.compress_video,
            width=180,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color="blue",
            hover_color="darkblue"
        )
        compress_btn.pack(pady=10)
    
    def show_convert_ui(self):
        """显示视频格式转换界面"""
        self.clear_panel()
        self.current_operation = "convert"
        
        # 格式选择
        format_frame = ctk.CTkFrame(self.frame)
        format_frame.pack(pady=5, fill="x", padx=5)
        
        ctk.CTkLabel(
            format_frame,
            text="目标格式:",
            font=ctk.CTkFont(size=12)
        ).pack(pady=3)
        
        self.format_var = ctk.StringVar(value="mp4")
        formats = ["mp4", "avi", "mov", "mkv", "webm"]
        
        format_grid = ctk.CTkFrame(format_frame)
        format_grid.pack(pady=3)
        
        for i, fmt in enumerate(formats):
            radio = ctk.CTkRadioButton(
                format_grid,
                text=fmt.upper(),
                variable=self.format_var,
                value=fmt,
                font=ctk.CTkFont(size=11)
            )
            radio.grid(row=i // 3, column=i % 3, padx=8, pady=2)
        
        # 转换按钮
        convert_btn = ctk.CTkButton(
            self.frame,
            text="开始转换",
            command=self.convert_format,
            width=180,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color="blue",
            hover_color="darkblue"
        )
        convert_btn.pack(pady=10)
    
    def compress_video(self):
        """压缩视频"""
        if not self.processor:
            self.on_status_update("错误: 视频处理器未初始化")
            return
        
        if not self.input_file:
            self.on_status_update("错误: 未选择输入文件")
            return
        
        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            defaultextension=".mp4",
            filetypes=[("MP4 文件", "*.mp4")]
        )
        
        if not output_path:
            return
        
        # 在后台线程中执行压缩
        thread = threading.Thread(
            target=self._compress_video_thread,
            args=(self.input_file, output_path),
            daemon=True
        )
        thread.start()
    
    def _compress_video_thread(self, input_path: str, output_path: str):
        """视频压缩线程"""
        try:
            self.on_status_update("正在压缩视频...")
            
            success = self.processor.compress_video(
                input_path,
                output_path,
                self.quality_var.get()
            )
            
            if success:
                self.on_status_update(f"压缩完成！已保存到: {output_path}")
                # 通知输出就绪
                self.on_output_ready(output_path)
            else:
                raise Exception("压缩失败")
                
        except Exception as e:
            self.on_status_update(f"压缩失败: {str(e)}")
    
    def convert_format(self):
        """转换视频格式"""
        if not self.processor:
            self.on_status_update("错误: 视频处理器未初始化")
            return
        
        if not self.input_file:
            self.on_status_update("错误: 未选择输入文件")
            return
        
        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            defaultextension=f".{self.format_var.get()}",
            filetypes=[(f"{self.format_var.get().upper()} 文件", f"*.{self.format_var.get()}")]
        )
        
        if not output_path:
            return
        
        # 在后台线程中执行转换
        thread = threading.Thread(
            target=self._convert_format_thread,
            args=(self.input_file, output_path),
            daemon=True
        )
        thread.start()
    
    def _convert_format_thread(self, input_path: str, output_path: str):
        """格式转换线程"""
        try:
            self.on_status_update("正在转换格式...")
            
            success = self.processor.convert_format(
                input_path,
                output_path,
                self.format_var.get()
            )
            
            if success:
                self.on_status_update(f"转换完成！已保存到: {output_path}")
                # 通知输出就绪
                self.on_output_ready(output_path)
            else:
                raise Exception("转换失败")
                
        except Exception as e:
            self.on_status_update(f"转换失败: {str(e)}")
    
    def clear_panel(self):
        """清空面板"""
        try:
            # 获取所有子组件
            children = list(self.frame.winfo_children())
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
    
    def destroy(self):
        """销毁组件"""
        try:
            if hasattr(self, 'frame') and self.frame.winfo_exists():
                self.frame.destroy()
        except Exception:
            # 如果组件已经被销毁，忽略错误
            pass

