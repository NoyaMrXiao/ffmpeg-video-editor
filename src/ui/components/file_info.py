"""
文件信息面板组件
"""
import customtkinter as ctk
from pathlib import Path
from typing import Optional


class FileInfoPanel:
    """文件信息面板"""
    
    def __init__(self, parent, processor, file_path: Optional[str] = None):
        """
        初始化文件信息面板
        
        Args:
            parent: 父容器
            processor: 处理器对象（VideoProcessor或其他）
            file_path: 文件路径
        """
        self.parent = parent
        self.processor = processor
        self.file_path = file_path
        
        # 创建主框架
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 标题
        title_label = ctk.CTkLabel(
            self.frame,
            text="文件信息",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)
        
        # 信息文本框
        self.info_text = ctk.CTkTextbox(
            self.frame,
            height=400,
            font=ctk.CTkFont(size=14)
        )
        self.info_text.pack(pady=20, padx=20, fill="both", expand=True)
        
        # 如果有文件路径，加载信息
        if file_path:
            self.load_info(file_path)
    
    def load_info(self, file_path: str):
        """加载并显示文件信息"""
        self.file_path = file_path
        
        if not self.processor:
            self.info_text.delete("1.0", "end")
            self.info_text.insert("1.0", "处理器未初始化")
            return
        
        try:
            # 根据文件类型选择不同的处理器
            if hasattr(self.processor, 'get_video_info'):
                info = self.processor.get_video_info(file_path)
                self._display_video_info(info, file_path)
            else:
                # 显示基本文件信息
                self._display_basic_info(file_path)
        except Exception as e:
            self.info_text.delete("1.0", "end")
            self.info_text.insert("1.0", f"获取文件信息失败: {str(e)}")
    
    def _display_video_info(self, info: dict, file_path: str):
        """显示视频信息"""
        info_text = f"""文件: {Path(file_path).name}
分辨率: {info['width']} x {info['height']}
时长: {info['duration']:.2f} 秒
编码: {info['codec']}
帧率: {info['fps']:.2f} fps
文件大小: {info['size'] / (1024*1024):.2f} MB
比特率: {info['bitrate'] / 1000:.0f} kbps
格式: {info['format']}
"""
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", info_text)
    
    def _display_basic_info(self, file_path: str):
        """显示基本文件信息"""
        import os
        file_stat = os.stat(file_path)
        file_size = file_stat.st_size / (1024 * 1024)  # MB
        
        info_text = f"""文件: {Path(file_path).name}
文件大小: {file_size:.2f} MB
文件路径: {file_path}
"""
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", info_text)
    
    def destroy(self):
        """销毁组件"""
        self.frame.destroy()

