"""
视频处理核心模块
提供视频格式转换、压缩等功能
"""
import os
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any


class VideoProcessor:
    """视频处理器类"""
    
    def __init__(self):
        """初始化视频处理器"""
        self.check_ffmpeg()
    
    def check_ffmpeg(self) -> bool:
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
        output_format: str = "mp4",
        codec: str = "libx264",
        callback: Optional[callable] = None
    ) -> bool:
        """
        转换视频格式
        
        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
            output_format: 输出格式 (mp4, avi, mov, mkv等)
            codec: 视频编码器 (libx264, libx265等)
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
            '-c:v', codec,
            '-c:a', 'aac',  # 音频编码
            '-y',  # 覆盖输出文件
            output_path
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # 如果需要回调，可以在这里处理进度
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                return True
            else:
                raise RuntimeError(f"FFmpeg 执行失败: {stderr}")
                
        except Exception as e:
            raise RuntimeError(f"转换失败: {str(e)}")
    
    def compress_video(
        self,
        input_path: str,
        output_path: str,
        quality: str = "medium",
        callback: Optional[callable] = None
    ) -> bool:
        """
        压缩视频
        
        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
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
        
        # 根据质量设置 CRF 值（Constant Rate Factor）
        # CRF 值越低，质量越高，文件越大
        quality_map = {
            "low": "28",      # 高压缩，低质量
            "medium": "23",   # 中等压缩
            "high": "18"      # 低压缩，高质量
        }
        
        crf = quality_map.get(quality, "23")
        
        # 构建 ffmpeg 命令
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-c:v', 'libx264',
            '-crf', crf,
            '-preset', 'medium',  # 编码速度预设
            '-c:a', 'aac',
            '-b:a', '128k',  # 音频比特率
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
            raise RuntimeError(f"压缩失败: {str(e)}")
    
    @staticmethod
    def _parse_fps(fps_str: str) -> float:
        """解析帧率字符串（如 '30/1'）为浮点数"""
        try:
            if '/' in fps_str:
                numerator, denominator = map(int, fps_str.split('/'))
                return numerator / denominator if denominator != 0 else 0.0
            else:
                return float(fps_str)
        except (ValueError, ZeroDivisionError):
            return 0.0
    
    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """
        获取视频信息
        
        Args:
            video_path: 视频路径
            
        Returns:
            dict: 包含视频信息的字典
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"视频文件不存在: {video_path}")
        
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            video_path
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            import json
            info = json.loads(result.stdout)
            
            # 提取关键信息
            video_stream = next(
                (s for s in info['streams'] if s['codec_type'] == 'video'),
                None
            )
            
            if not video_stream:
                raise ValueError("无法找到视频流")
            
            format_info = info.get('format', {})
            
            return {
                'duration': float(format_info.get('duration', 0)),
                'size': int(format_info.get('size', 0)),
                'bitrate': int(format_info.get('bit_rate', 0)),
                'width': int(video_stream.get('width', 0)),
                'height': int(video_stream.get('height', 0)),
                'codec': video_stream.get('codec_name', 'unknown'),
                'fps': self._parse_fps(video_stream.get('r_frame_rate', '0/1')),
                'format': format_info.get('format_name', 'unknown')
            }
            
        except Exception as e:
            raise RuntimeError(f"获取视频信息失败: {str(e)}")
    
    def convert_audio_format(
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

