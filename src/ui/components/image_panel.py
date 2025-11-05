"""
图片处理面板组件
"""
import os
import customtkinter as ctk
import tkinter.filedialog as filedialog
import threading
from pathlib import Path
from typing import Optional, Callable


class ImagePanel:
    """图片处理面板"""
    
    def __init__(self, parent, processor, input_file: Optional[str] = None, on_status_update: Optional[Callable] = None, on_output_ready: Optional[Callable] = None):
        """
        初始化图片处理面板
        
        Args:
            parent: 父容器
            processor: ImageProcessor 实例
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
        """显示图片压缩界面"""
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
            command=self.compress_image,
            width=180,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color="blue",
            hover_color="darkblue"
        )
        compress_btn.pack(pady=10)
    
    def show_convert_ui(self):
        """显示图片格式转换界面"""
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
        
        self.format_var = ctk.StringVar(value="jpg")
        formats = ["jpg", "png", "webp"]
        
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
    
    def show_resize_ui(self):
        """显示图片大小调整界面"""
        self.clear_panel()
        self.current_operation = "resize"
        
        # 尺寸输入
        size_frame = ctk.CTkFrame(self.frame)
        size_frame.pack(pady=5, fill="x", padx=5)
        
        ctk.CTkLabel(
            size_frame,
            text="目标尺寸:",
            font=ctk.CTkFont(size=12)
        ).pack(pady=3)
        
        # 宽度
        width_frame = ctk.CTkFrame(size_frame)
        width_frame.pack(pady=2, fill="x", padx=3)
        ctk.CTkLabel(width_frame, text="宽度:", width=50, font=ctk.CTkFont(size=11)).pack(side="left", padx=3)
        self.width_var = ctk.StringVar(value="1920")
        width_entry = ctk.CTkEntry(width_frame, textvariable=self.width_var, width=120, font=ctk.CTkFont(size=11))
        width_entry.pack(side="left", padx=3)
        
        # 高度
        height_frame = ctk.CTkFrame(size_frame)
        height_frame.pack(pady=2, fill="x", padx=3)
        ctk.CTkLabel(height_frame, text="高度:", width=50, font=ctk.CTkFont(size=11)).pack(side="left", padx=3)
        self.height_var = ctk.StringVar(value="1080")
        height_entry = ctk.CTkEntry(height_frame, textvariable=self.height_var, width=120, font=ctk.CTkFont(size=11))
        height_entry.pack(side="left", padx=3)
        
        # 调整按钮
        resize_btn = ctk.CTkButton(
            self.frame,
            text="开始调整",
            command=self.resize_image,
            width=180,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color="blue",
            hover_color="darkblue"
        )
        resize_btn.pack(pady=10)
    
    def compress_image(self):
        """压缩图片"""
        if not self.processor:
            self.on_status_update("错误: 图片处理器未初始化")
            return
        
        if not self.input_file:
            self.on_status_update("错误: 未选择输入文件")
            return
        
        # 从输入文件获取默认文件名
        input_path = Path(self.input_file)
        default_name = input_path.stem + input_path.suffix  # 保持原文件名和扩展名
        
        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            initialfile=default_name,
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.webp")]
        )
        
        if not output_path:
            return
        
        # 检查输入和输出路径是否相同，如果相同则自动添加后缀
        if os.path.abspath(output_path) == os.path.abspath(self.input_file):
            input_path = Path(self.input_file)
            output_dir = input_path.parent
            output_name = input_path.stem + "_compressed" + input_path.suffix
            output_path = str(output_dir / output_name)
        
        # 在后台线程中执行压缩
        thread = threading.Thread(
            target=self._compress_image_thread,
            args=(self.input_file, output_path),
            daemon=True
        )
        thread.start()
    
    def _compress_image_thread(self, input_path: str, output_path: str):
        """图片压缩线程"""
        try:
            self.on_status_update("正在压缩图片...")
            
            success = self.processor.compress_image(
                input_path,
                output_path,
                self.quality_var.get()
            )
            
            if success:
                self.on_status_update(f"压缩完成！已保存到: {output_path}")
                self.on_output_ready(output_path)
            else:
                raise Exception("压缩失败")
                
        except Exception as e:
            self.on_status_update(f"压缩失败: {str(e)}")
    
    def convert_format(self):
        """转换图片格式"""
        if not self.processor:
            self.on_status_update("错误: 图片处理器未初始化")
            return
        
        if not self.input_file:
            self.on_status_update("错误: 未选择输入文件")
            return
        
        # 从输入文件获取默认文件名（改变扩展名为目标格式）
        input_path = Path(self.input_file)
        target_format = self.format_var.get()
        default_name = input_path.stem + f".{target_format}"
        
        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            initialfile=default_name,
            defaultextension=f".{target_format}",
            filetypes=[(f"{target_format.upper()} 文件", f"*.{target_format}")]
        )
        
        if not output_path:
            return
        
        # 检查输入和输出路径是否相同，如果相同则自动添加后缀
        if os.path.abspath(output_path) == os.path.abspath(self.input_file):
            input_path = Path(self.input_file)
            output_dir = input_path.parent
            output_name = input_path.stem + "_converted." + target_format
            output_path = str(output_dir / output_name)
        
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
            self.on_status_update("正在转换图片格式...")
            
            success = self.processor.convert_format(
                input_path,
                output_path,
                self.format_var.get()
            )
            
            if success:
                self.on_status_update(f"转换完成！已保存到: {output_path}")
                self.on_output_ready(output_path)
            else:
                raise Exception("转换失败")
                
        except Exception as e:
            self.on_status_update(f"转换失败: {str(e)}")
    
    def resize_image(self):
        """调整图片大小"""
        if not self.processor:
            self.on_status_update("错误: 图片处理器未初始化")
            return
        
        if not self.input_file:
            self.on_status_update("错误: 未选择输入文件")
            return
        
        try:
            width = int(self.width_var.get())
            height = int(self.height_var.get())
        except ValueError:
            self.on_status_update("错误: 请输入有效的尺寸数值")
            return
        
        # 从输入文件获取默认文件名
        input_path = Path(self.input_file)
        default_name = input_path.stem + input_path.suffix  # 保持原文件名和扩展名
        
        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            initialfile=default_name,
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.webp")]
        )
        
        if not output_path:
            return
        
        # 检查输入和输出路径是否相同，如果相同则自动添加后缀
        if os.path.abspath(output_path) == os.path.abspath(self.input_file):
            input_path = Path(self.input_file)
            output_dir = input_path.parent
            output_name = input_path.stem + "_resized" + input_path.suffix
            output_path = str(output_dir / output_name)
        
        # 在后台线程中执行调整
        thread = threading.Thread(
            target=self._resize_image_thread,
            args=(self.input_file, output_path, (width, height)),
            daemon=True
        )
        thread.start()
    
    def _resize_image_thread(self, input_path: str, output_path: str, size: tuple):
        """图片大小调整线程"""
        try:
            self.on_status_update("正在调整图片大小...")
            
            success = self.processor.resize_image(
                input_path,
                output_path,
                size
            )
            
            if success:
                self.on_status_update(f"调整完成！已保存到: {output_path}")
                self.on_output_ready(output_path)
            else:
                raise Exception("调整失败")
                
        except Exception as e:
            self.on_status_update(f"调整失败: {str(e)}")
    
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

