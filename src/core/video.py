"""
视频处理核心模块
提供视频格式转换、压缩等功能
"""
import os
import subprocess
import json
from typing import Optional, Dict, Any


class VideoProcessor:
    """视频处理器类"""
    
    def __init__(self):
        """初始化视频处理器"""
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
        output_format: str = "mp4",
        codec: str = "libx264",
        callback: Optional[callable] = None
    ) -> bool:
        """
        转换视频格式
        
        Args:
            input_path: 输入视频路径
            output_path: 输出视频路径
            output_format: 输出格式 (mp4, avi, mov, mkv, webm等)
            codec: 视频编码器 (libx264, libx265等，如果为None则根据格式自动选择)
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
        
        # 如果输出格式未指定，尝试从文件路径提取
        if not output_format or output_format == "":
            output_ext = os.path.splitext(output_path)[1].lower().lstrip('.')
            if output_ext:
                output_format = output_ext
        
        # 根据输出格式自动选择编解码器
        output_format_lower = output_format.lower()
        
        # 确定视频编码器
        if output_format_lower == 'webm':
            # WebM 只支持 VP8, VP9, AV1
            video_codec = 'libvpx-vp9'  # 优先使用 VP9，如果不可用会自动降级
            audio_codec = 'libopus'  # WebM 使用 Opus 音频
        elif output_format_lower in ['mp4', 'm4v']:
            # MP4 使用 H.264 或 H.265
            video_codec = codec if codec else 'libx264'
            audio_codec = 'aac'
        elif output_format_lower == 'mkv':
            # MKV 支持多种编码器，默认使用 H.264
            video_codec = codec if codec else 'libx264'
            audio_codec = 'aac'
        elif output_format_lower in ['avi', 'mov']:
            # AVI 和 MOV 通常使用 H.264
            video_codec = codec if codec else 'libx264'
            audio_codec = 'aac'
        else:
            # 默认使用 H.264
            video_codec = codec if codec else 'libx264'
            audio_codec = 'aac'
        
        # 构建 ffmpeg 命令
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-c:v', video_codec,
            '-c:a', audio_codec,
            '-y'  # 覆盖输出文件
        ]
        
        # WebM 格式的特殊设置
        if output_format_lower == 'webm':
            cmd.extend([
                '-b:v', '0',  # 使用 CRF 模式
                '-crf', '30',  # VP9 质量设置（18-63，值越小质量越高）
                '-b:a', '128k'  # 音频比特率
            ])
        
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
                        'metadata:', 'duration:', 'bitrate:', 'using cpu',
                        'profile', 'options:', 'frame=', 'fps=', 'q=',
                        'size=', 'time=', 'speed=', 'elapsed'
                    ]):
                        continue
                    # 提取错误信息
                    if line and ('error' in line.lower() or 'failed' in line.lower() or 
                                'invalid' in line.lower() or 'could not' in line.lower() or
                                'not supported' in line.lower() or 'conversion failed' in line.lower()):
                        error_lines.append(line)
                
                error_msg = '\n'.join(error_lines) if error_lines else stderr[-500:]  # 如果没找到错误行，取最后500字符
                raise RuntimeError(f"FFmpeg 执行失败: {error_msg}")
                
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

