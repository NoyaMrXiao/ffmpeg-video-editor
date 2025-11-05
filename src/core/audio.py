"""
音频处理核心模块
提供音频格式转换、压缩等功能
"""
import os
import subprocess
from typing import Optional


class AudioProcessor:
    """音频处理器类"""
    
    def __init__(self):
        """初始化音频处理器"""
        self.check_ffmpeg()
    
    @staticmethod
    def check_ffmpeg() -> bool:
        """检查系统是否安装了 ffmpeg"""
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
        output_format: str = "mp3",
        bitrate: str = "192k",
        callback: Optional[callable] = None
    ) -> bool:
        """
        转换音频格式
        
        Args:
            input_path: 输入音频/视频路径
            output_path: 输出音频路径
            output_format: 输出格式 (mp3, wav, aac, flac等)
            bitrate: 音频比特率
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
        
        # 构建 ffmpeg 命令
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-vn',  # 不包含视频
            '-acodec', self._get_audio_codec(output_format),
            '-ab', bitrate,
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
                raise RuntimeError(f"FFmpeg 执行失败: {stderr}")
                
        except Exception as e:
            raise RuntimeError(f"音频转换失败: {str(e)}")
    
    def compress_audio(
        self,
        input_path: str,
        output_path: str,
        quality: str = "medium",
        callback: Optional[callable] = None
    ) -> bool:
        """
        压缩音频
        
        Args:
            input_path: 输入音频路径
            output_path: 输出音频路径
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
        
        # 根据质量设置比特率
        quality_map = {
            "low": "96k",      # 高压缩，低质量
            "medium": "128k",  # 中等质量
            "high": "192k"     # 高质量
        }
        
        bitrate = quality_map.get(quality, "128k")
        
        # 构建 ffmpeg 命令
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-vn',
            '-acodec', 'libmp3lame',  # MP3 编码器
            '-ab', bitrate,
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
                raise RuntimeError(f"FFmpeg 执行失败: {stderr}")
                
        except Exception as e:
            raise RuntimeError(f"音频压缩失败: {str(e)}")
    
    @staticmethod
    def _get_audio_codec(format_name: str) -> str:
        """根据格式获取音频编码器"""
        codec_map = {
            "mp3": "libmp3lame",
            "wav": "pcm_s16le",
            "aac": "aac",
            "flac": "flac",
            "ogg": "libvorbis"
        }
        return codec_map.get(format_name.lower(), "libmp3lame")

