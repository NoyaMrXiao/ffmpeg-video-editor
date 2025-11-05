"""
视频播放器组件
使用 OpenCV 和 PIL 在应用内播放视频
"""
import customtkinter as ctk
import tkinter as tk
from pathlib import Path
import threading
import time


class VideoPlayer:
    """应用内视频播放器"""
    
    def __init__(self, parent, video_path: str, max_width: int = 400, max_height: int = 300, min_height: int = 250):
        """
        初始化视频播放器
        
        Args:
            parent: 父容器
            video_path: 视频文件路径
            max_width: 最大显示宽度
            max_height: 最大显示高度
            min_height: 最小显示高度
        """
        self.parent = parent
        self.video_path = video_path
        self.max_width = max_width
        self.max_height = max_height
        self.min_height = min_height
        
        self.cap = None
        self.is_playing = False
        self.is_paused = False
        self.current_frame = None
        self.fps = 30.0  # 默认帧率
        self.frame_count = 0
        self.total_frames = 0
        
        # 创建主框架
        self.frame = ctk.CTkFrame(parent)
        self.frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 视频显示区域（自适应大小，但设置最小高度）
        self.video_frame = ctk.CTkFrame(self.frame)
        self.video_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 使用 tk.Canvas 显示视频帧（更好的显示控制）
        self.video_canvas = tk.Canvas(
            self.video_frame,
            bg=self.frame._apply_appearance_mode(ctk.ThemeManager.theme["CTkFrame"]["fg_color"]),
            highlightthickness=0,
            width=max_width,
            height=self.min_height
        )
        self.video_canvas.pack(fill="both", expand=True)
        
        # 在 canvas 上添加文本标签（用于显示加载状态）
        self.video_canvas.create_text(
            max_width // 2,
            self.min_height // 2,
            text="加载视频中...",
            fill="gray",
            font=("Arial", 12)
        )
        
        # 存储当前显示的图片引用（防止被垃圾回收）
        self.current_photo = None
        
        # 控制按钮
        self.control_frame = ctk.CTkFrame(self.frame)
        self.control_frame.pack(fill="x", padx=5, pady=3)
        
        self.play_btn = ctk.CTkButton(
            self.control_frame,
            text="播放",
            command=self.toggle_play,
            width=80,
            height=30
        )
        self.play_btn.pack(side="left", padx=5)
        
        self.stop_btn = ctk.CTkButton(
            self.control_frame,
            text="停止",
            command=self.stop,
            width=80,
            height=30
        )
        self.stop_btn.pack(side="left", padx=5)
        
        # 进度信息
        self.progress_label = ctk.CTkLabel(
            self.control_frame,
            text="0:00 / 0:00",
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(side="left", padx=10)
        
        # 初始化视频
        self.init_video()
    
    def init_video(self):
        """初始化视频"""
        try:
            import cv2
            from PIL import Image, ImageTk
            
            self.cap = cv2.VideoCapture(self.video_path)
            if not self.cap.isOpened():
                self.video_canvas.delete("all")
                self.video_canvas.create_text(
                    self.max_width // 2,
                    self.min_height // 2,
                    text="无法打开视频文件",
                    fill="red",
                    font=("Arial", 12)
                )
                return
            
            # 获取视频信息
            self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = self.total_frames / self.fps if self.fps > 0 else 0
            
            # 重置到开头
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            
            # 显示第一帧
            ret, frame = self.cap.read()
            if ret:
                self.display_frame(frame)
                self.update_progress(0, duration)
            
        except ImportError:
            self.video_canvas.delete("all")
            self.video_canvas.create_text(
                self.max_width // 2,
                self.min_height // 2,
                text="需要安装 opencv-python 库以支持视频预览",
                fill="orange",
                font=("Arial", 11),
                width=self.max_width - 20
            )
        except Exception as e:
            self.video_canvas.delete("all")
            self.video_canvas.create_text(
                self.max_width // 2,
                self.min_height // 2,
                text=f"加载视频失败: {str(e)}",
                fill="red",
                font=("Arial", 11),
                width=self.max_width - 20
            )
    
    def display_frame(self, frame):
        """显示视频帧"""
        try:
            import cv2
            from PIL import Image, ImageTk
            
            # 获取 canvas 的实际大小
            self.video_canvas.update_idletasks()
            canvas_width = self.video_canvas.winfo_width()
            canvas_height = self.video_canvas.winfo_height()
            
            # 如果 canvas 还没有大小，使用默认值
            if canvas_width <= 1:
                canvas_width = self.max_width
            if canvas_height <= 1:
                canvas_height = self.min_height
            
            # 调整帧大小以适应 canvas
            height, width = frame.shape[:2]
            scale = min(canvas_width / width, canvas_height / height, 1.0)
            new_width = int(width * scale)
            new_height = int(height * scale)
            
            if scale < 1.0:
                frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)
            
            # 转换颜色空间 (BGR -> RGB)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 转换为 PIL Image
            img = Image.fromarray(frame_rgb)
            
            # 转换为 PhotoImage
            photo = ImageTk.PhotoImage(image=img)
            
            # 清除 canvas 上的旧内容
            self.video_canvas.delete("all")
            
            # 计算居中位置
            x = (canvas_width - new_width) // 2
            y = (canvas_height - new_height) // 2
            
            # 在 canvas 上显示图片
            self.video_canvas.create_image(x, y, anchor=tk.NW, image=photo)
            
            # 保持引用防止被垃圾回收
            self.current_photo = photo
            
        except Exception as e:
            print(f"显示帧失败: {str(e)}")
    
    def toggle_play(self):
        """切换播放/暂停"""
        if not self.cap:
            return
        
        if self.is_playing:
            self.is_paused = not self.is_paused
            self.play_btn.configure(text="暂停" if not self.is_paused else "播放")
        else:
            self.is_playing = True
            self.is_paused = False
            self.play_btn.configure(text="暂停")
            self.play_video()
    
    def play_video(self):
        """播放视频"""
        if not self.cap or not self.is_playing:
            return
        
        def play_thread():
            try:
                import cv2
                
                frame_delay = 1.0 / self.fps if self.fps > 0 else 1.0 / 30.0
                
                while self.is_playing and self.cap:
                    if not self.is_paused:
                        ret, frame = self.cap.read()
                        if not ret:
                            # 视频播放完毕，重新开始
                            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                            self.frame_count = 0
                            ret, frame = self.cap.read()
                            if not ret:
                                break
                        
                        # 在主线程中更新显示
                        self.video_canvas.after(0, lambda f=frame: self.display_frame(f))
                        
                        # 更新进度
                        current_time = self.frame_count / self.fps if self.fps > 0 else 0
                        duration = self.total_frames / self.fps if self.fps > 0 else 0
                        self.video_canvas.after(0, lambda t=current_time, d=duration: self.update_progress(t, d))
                        
                        self.frame_count += 1
                    
                    time.sleep(frame_delay)
                
            except Exception as e:
                print(f"播放视频失败: {str(e)}")
        
        # 在后台线程中播放
        threading.Thread(target=play_thread, daemon=True).start()
    
    def stop(self):
        """停止播放"""
        self.is_playing = False
        self.is_paused = False
        self.play_btn.configure(text="播放")
        
        if self.cap:
            try:
                import cv2
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                self.frame_count = 0
                # 显示第一帧
                ret, frame = self.cap.read()
                if ret:
                    self.display_frame(frame)
                    duration = self.total_frames / self.fps if self.fps > 0 else 0
                    self.update_progress(0, duration)
            except Exception as e:
                print(f"停止播放失败: {str(e)}")
    
    def update_progress(self, current_time: float, duration: float):
        """更新进度显示"""
        def format_time(seconds):
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}:{secs:02d}"
        
        self.progress_label.configure(text=f"{format_time(current_time)} / {format_time(duration)}")
    
    def destroy(self):
        """销毁播放器"""
        self.is_playing = False
        if self.cap:
            self.cap.release()
        self.frame.destroy()

