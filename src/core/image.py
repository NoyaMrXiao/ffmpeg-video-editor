"""
图片处理核心模块
提供图片格式转换、压缩、调整大小等功能
"""
import os
import subprocess
from typing import Optional, Tuple


class ImageProcessor:
    """图片处理器类"""
    
    def __init__(self):
        """初始化图片处理器"""
        self.check_ffmpeg()
    
    @staticmethod
    def check_ffmpeg() -> bool:
        """检查系统是否安装了 ffmpeg（ffmpeg 也支持图片处理）"""
        try:
            subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                check=True
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError(
                "FFmpeg 未安装或不在 PATH 中。请先安装 FFmpeg：\n"
                "macOS: brew install ffmpeg\n"
                "Windows: 下载 https://ffmpeg.org/download.html\n"
                "Linux: sudo apt install ffmpeg"
            )
    
    def convert_format(
        self,
        input_path: str,
        output_path: str,
        output_format: str = "jpg",
        quality: int = 90,
        callback: Optional[callable] = None
    ) -> bool:
        """
        转换图片格式
        
        Args:
            input_path: 输入图片路径
            output_path: 输出图片路径
            output_format: 输出格式 (jpg, png, webp等)
            quality: 图片质量 (1-100，仅对jpg/webp有效)
            callback: 进度回调函数
            
        Returns:
            bool: 是否成功
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"输入文件不存在: {input_path}")
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 检查输入文件是否为视频文件（通过扩展名）
        input_ext = os.path.splitext(input_path)[1].lower()
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.m4v', '.3gp']
        is_video = input_ext in video_extensions
        
        # 构建 ffmpeg 命令
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-y'
        ]
        
        # 如果是视频文件，提取第一帧
        if is_video:
            cmd.extend(['-frames:v', '1'])
        
        # 根据格式设置质量参数
        if output_format.lower() in ['jpg', 'jpeg']:
            cmd.extend(['-q:v', str(2 + (100 - quality) // 10)])  # q:v 2-31，质量越高值越小
        elif output_format.lower() == 'webp':
            cmd.extend(['-quality', str(quality)])
        
        cmd.append(output_path)
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                return True
            else:
                # 从stderr中提取真正的错误信息（跳过版本信息等）
                error_lines = []
                for line in stderr.split('\n'):
                    line = line.strip()
                    # 跳过版本信息和配置信息
                    if any(keyword in line.lower() for keyword in [
                        'ffmpeg version', 'built with', 'configuration:', 
                        'libav', 'input #', 'output #', 'stream #', 
                        'metadata:', 'duration:', 'bitrate:'
                    ]):
                        continue
                    # 提取错误信息
                    if line and ('error' in line.lower() or 'failed' in line.lower() or 'invalid' in line.lower()):
                        error_lines.append(line)
                
                error_msg = '\n'.join(error_lines) if error_lines else stderr[-500:]  # 如果没找到错误行，取最后500字符
                raise RuntimeError(f"FFmpeg 执行失败: {error_msg}")
                
        except Exception as e:
            raise RuntimeError(f"图片转换失败: {str(e)}")
    
    def compress_image(
        self,
        input_path: str,
        output_path: str,
        quality: str = "medium",
        callback: Optional[callable] = None
    ) -> bool:
        """
        压缩图片
        
        Args:
            input_path: 输入图片路径
            output_path: 输出图片路径
            quality: 压缩质量 (low, medium, high)
            callback: 进度回调函数
            
        Returns:
            bool: 是否成功
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"输入文件不存在: {input_path}")
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 根据质量设置参数
        quality_map = {
            "low": 60,      # 高压缩，低质量
            "medium": 80,   # 中等质量
            "high": 95      # 高质量
        }
        
        quality_value = quality_map.get(quality, 80)
        
        # 获取文件扩展名
        ext = os.path.splitext(output_path)[1].lower()
        
        # 构建 ffmpeg 命令
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-y',
            output_path
        ]
        
        if ext in ['.jpg', '.jpeg']:
            # JPEG 质量设置
            q_value = 2 + (100 - quality_value) // 10
            cmd.extend(['-q:v', str(q_value)])
        elif ext == '.webp':
            cmd.extend(['-quality', str(quality_value)])
        elif ext == '.png':
            # PNG 压缩级别
            if quality == "low":
                cmd.extend(['-compression_level', '9'])
            elif quality == "medium":
                cmd.extend(['-compression_level', '6'])
            else:
                cmd.extend(['-compression_level', '3'])
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                return True
            else:
                # 从stderr中提取真正的错误信息（跳过版本信息等）
                error_lines = []
                for line in stderr.split('\n'):
                    line = line.strip()
                    # 跳过版本信息和配置信息
                    if any(keyword in line.lower() for keyword in [
                        'ffmpeg version', 'built with', 'configuration:', 
                        'libav', 'input #', 'output #', 'stream #', 
                        'metadata:', 'duration:', 'bitrate:'
                    ]):
                        continue
                    # 提取错误信息
                    if line and ('error' in line.lower() or 'failed' in line.lower() or 'invalid' in line.lower()):
                        error_lines.append(line)
                
                error_msg = '\n'.join(error_lines) if error_lines else stderr[-500:]  # 如果没找到错误行，取最后500字符
                raise RuntimeError(f"FFmpeg 执行失败: {error_msg}")
                
        except Exception as e:
            raise RuntimeError(f"图片压缩失败: {str(e)}")
    
    def resize_image(
        self,
        input_path: str,
        output_path: str,
        size: Tuple[int, int],
        callback: Optional[callable] = None
    ) -> bool:
        """
        调整图片大小
        
        Args:
            input_path: 输入图片路径
            output_path: 输出图片路径
            size: 目标尺寸 (width, height)
            callback: 进度回调函数
            
        Returns:
            bool: 是否成功
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"输入文件不存在: {input_path}")
        
        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        width, height = size
        
        # 构建 ffmpeg 命令
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-vf', f'scale={width}:{height}',
            '-y',
            output_path
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                return True
            else:
                # 从stderr中提取真正的错误信息（跳过版本信息等）
                error_lines = []
                for line in stderr.split('\n'):
                    line = line.strip()
                    # 跳过版本信息和配置信息
                    if any(keyword in line.lower() for keyword in [
                        'ffmpeg version', 'built with', 'configuration:', 
                        'libav', 'input #', 'output #', 'stream #', 
                        'metadata:', 'duration:', 'bitrate:'
                    ]):
                        continue
                    # 提取错误信息
                    if line and ('error' in line.lower() or 'failed' in line.lower() or 'invalid' in line.lower()):
                        error_lines.append(line)
                
                error_msg = '\n'.join(error_lines) if error_lines else stderr[-500:]  # 如果没找到错误行，取最后500字符
                raise RuntimeError(f"FFmpeg 执行失败: {error_msg}")
                
        except Exception as e:
            raise RuntimeError(f"图片大小调整失败: {str(e)}")

