"""
视频编辑器 GUI 界面
使用 customtkinter 创建现代化桌面应用
"""
import customtkinter as ctk
import tkinter.filedialog as filedialog
from pathlib import Path
import threading
from video_processor import VideoProcessor


class VideoEditorApp(ctk.CTk):
    """视频编辑器主应用"""

    def __init__(self):
        super().__init__()

        # 配置窗口
        self.title("FFmpeg 视频编辑器")
        self.geometry("1000x700")

        # 设置主题
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # 初始化视频处理器
        try:
            self.processor = VideoProcessor()
        except RuntimeError as e:
            self.show_error(str(e))
            self.processor = None

        # 当前选择的文件
        self.input_file = None

        # 当前展开的菜单
        self.expanded_menu = None

        # 创建界面
        self.create_widgets()

    def create_widgets(self):
        """创建界面组件"""

        # 主标题栏
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=0, pady=0)

        title_label = ctk.CTkLabel(
            header_frame,
            text="FFmpeg 视频编辑器",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=15)

        # 导航栏
        self.create_navigation_bar()

        # 主内容区域
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # 默认显示欢迎界面
        self.show_welcome_screen()

        # 底部状态栏
        self.create_status_bar()

    def create_navigation_bar(self):
        """创建导航栏"""
        self.nav_frame = ctk.CTkFrame(self)
        self.nav_frame.pack(fill="x", padx=0, pady=0)

        # 导航按钮容器
        nav_buttons_frame = ctk.CTkFrame(self.nav_frame)
        nav_buttons_frame.pack(fill="x", padx=10, pady=10)

        # 视频处理菜单
        self.video_menu_frame = self.create_menu_item(
            nav_buttons_frame,
            "视频处理",
            ["视频压缩", "转格式"],
            self.show_video_operations
        )

        # 音频处理菜单
        self.audio_menu_frame = self.create_menu_item(
            nav_buttons_frame,
            "音频处理",
            ["音频压缩", "转格式"],
            self.show_audio_operations
        )

        # 文件信息菜单
        info_btn = ctk.CTkButton(
            nav_buttons_frame,
            text="文件信息",
            command=self.show_file_info,
            width=120,
            height=35
        )
        info_btn.pack(side="left", padx=5)

    def create_menu_item(self, parent, menu_name, sub_items, callback):
        """创建带下拉菜单的导航项"""
        # 外层容器
        menu_wrapper = ctk.CTkFrame(parent)
        menu_wrapper.pack(side="left", padx=5)

        # 主菜单按钮容器
        menu_container = ctk.CTkFrame(menu_wrapper)
        menu_container.pack(fill="x")

        # 主菜单按钮
        menu_btn = ctk.CTkButton(
            menu_container,
            text=menu_name + " ▼",
            command=lambda: self.toggle_menu(menu_wrapper, menu_name),
            width=120,
            height=35
        )
        menu_btn.pack()

        # 子菜单容器（初始隐藏）
        submenu_frame = ctk.CTkFrame(menu_wrapper)
        # 初始隐藏，不打包

        # 创建子菜单项
        for item in sub_items:
            sub_btn = ctk.CTkButton(
                submenu_frame,
                text=item,
                command=lambda i=item, cb=callback: self.on_submenu_click(
                    i, cb),
                width=110,
                height=30,
                fg_color="gray20",
                hover_color="gray30"
            )
            sub_btn.pack(pady=2)

        # 将子菜单框架存储到菜单容器中，方便后续访问
        menu_wrapper.submenu_frame = submenu_frame

        return menu_wrapper

    def toggle_menu(self, menu_wrapper, menu_name):
        """切换菜单展开/收起"""
        # 获取子菜单框架
        submenu_frame = menu_wrapper.submenu_frame

        # 如果当前菜单已展开，则收起
        if submenu_frame.winfo_viewable():
            submenu_frame.pack_forget()
            self.expanded_menu = None
        else:
            # 收起其他已展开的菜单
            if self.expanded_menu and self.expanded_menu != menu_wrapper:
                other_submenu = self.expanded_menu.submenu_frame
                if other_submenu.winfo_viewable():
                    other_submenu.pack_forget()

            # 展开当前菜单
            submenu_frame.pack(fill="x", padx=5, pady=5)
            self.expanded_menu = menu_wrapper

    def on_submenu_click(self, item_name, callback):
        """子菜单项点击事件"""
        # 收起菜单
        if self.expanded_menu:
            submenu_frame = self.expanded_menu.submenu_frame
            submenu_frame.pack_forget()
            self.expanded_menu = None

        # 调用回调函数
        callback(item_name)

    def clear_content(self):
        """清空内容区域"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_welcome_screen(self):
        """显示欢迎界面"""
        self.clear_content()

        welcome_label = ctk.CTkLabel(
            self.content_frame,
            text="欢迎使用 FFmpeg 视频编辑器",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        welcome_label.pack(pady=50)

        desc_label = ctk.CTkLabel(
            self.content_frame,
            text="请从导航栏选择功能开始使用",
            font=ctk.CTkFont(size=18)
        )
        desc_label.pack(pady=20)

        # 文件选择按钮
        select_btn = ctk.CTkButton(
            self.content_frame,
            text="选择文件",
            command=self.select_file,
            width=200,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        select_btn.pack(pady=30)

        self.file_label = ctk.CTkLabel(
            self.content_frame,
            text="未选择文件",
            font=ctk.CTkFont(size=14)
        )
        self.file_label.pack(pady=10)

    def show_file_info(self):
        """显示文件信息界面"""
        self.clear_content()

        if not self.input_file:
            self.show_error_screen("请先选择文件")
            return

        info_label = ctk.CTkLabel(
            self.content_frame,
            text="文件信息",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        info_label.pack(pady=20)

        self.info_text = ctk.CTkTextbox(
            self.content_frame,
            height=400,
            font=ctk.CTkFont(size=14)
        )
        self.info_text.pack(pady=20, padx=20, fill="both", expand=True)

        self.load_video_info()

    def show_video_operations(self, operation: str):
        """显示视频处理操作界面"""
        self.clear_content()

        if not self.input_file:
            self.show_error_screen("请先选择文件")
            return

        if operation == "视频压缩":
            self.show_video_compress_ui()
        elif operation == "转格式":
            self.show_video_convert_ui()

    def show_video_compress_ui(self):
        """显示视频压缩界面"""
        title_label = ctk.CTkLabel(
            self.content_frame,
            text="视频压缩",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)

        # 质量选择
        quality_frame = ctk.CTkFrame(self.content_frame)
        quality_frame.pack(pady=20)

        ctk.CTkLabel(
            quality_frame,
            text="压缩质量:",
            font=ctk.CTkFont(size=16)
        ).pack(pady=10)

        self.quality_var = ctk.StringVar(value="medium")
        qualities = [("低质量（高压缩）", "low"),
                     ("中等质量", "medium"),
                     ("高质量（低压缩）", "high")]

        for text, value in qualities:
            radio = ctk.CTkRadioButton(
                quality_frame,
                text=text,
                variable=self.quality_var,
                value=value
            )
            radio.pack(pady=5)

        # 压缩按钮
        compress_btn = ctk.CTkButton(
            self.content_frame,
            text="开始压缩",
            command=self.compress_video,
            width=200,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        compress_btn.pack(pady=30)

    def show_video_convert_ui(self):
        """显示视频格式转换界面"""
        title_label = ctk.CTkLabel(
            self.content_frame,
            text="视频格式转换",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)

        # 格式选择
        format_frame = ctk.CTkFrame(self.content_frame)
        format_frame.pack(pady=20)

        ctk.CTkLabel(
            format_frame,
            text="目标格式:",
            font=ctk.CTkFont(size=16)
        ).pack(pady=10)

        self.format_var = ctk.StringVar(value="mp4")
        formats = ["mp4", "avi", "mov", "mkv", "webm"]

        format_grid = ctk.CTkFrame(format_frame)
        format_grid.pack(pady=10)

        for i, fmt in enumerate(formats):
            radio = ctk.CTkRadioButton(
                format_grid,
                text=fmt.upper(),
                variable=self.format_var,
                value=fmt
            )
            radio.grid(row=i // 3, column=i % 3, padx=15, pady=5)

        # 转换按钮
        convert_btn = ctk.CTkButton(
            self.content_frame,
            text="开始转换",
            command=self.convert_format,
            width=200,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        convert_btn.pack(pady=30)

    def show_audio_operations(self, operation: str):
        """显示音频处理操作界面"""
        self.clear_content()

        if not self.input_file:
            self.show_error_screen("请先选择文件")
            return

        if operation == "音频压缩":
            self.show_audio_compress_ui()
        elif operation == "转格式":
            self.show_audio_convert_ui()

    def show_audio_compress_ui(self):
        """显示音频压缩界面"""
        title_label = ctk.CTkLabel(
            self.content_frame,
            text="音频压缩",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)

        # 质量选择
        quality_frame = ctk.CTkFrame(self.content_frame)
        quality_frame.pack(pady=20)

        ctk.CTkLabel(
            quality_frame,
            text="压缩质量:",
            font=ctk.CTkFont(size=16)
        ).pack(pady=10)

        self.audio_quality_var = ctk.StringVar(value="medium")
        qualities = [("低质量（高压缩）", "low"),
                     ("中等质量", "medium"),
                     ("高质量（低压缩）", "high")]

        for text, value in qualities:
            radio = ctk.CTkRadioButton(
                quality_frame,
                text=text,
                variable=self.audio_quality_var,
                value=value
            )
            radio.pack(pady=5)

        # 压缩按钮
        compress_btn = ctk.CTkButton(
            self.content_frame,
            text="开始压缩",
            command=self.compress_audio,
            width=200,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        compress_btn.pack(pady=30)

    def show_audio_convert_ui(self):
        """显示音频格式转换界面"""
        title_label = ctk.CTkLabel(
            self.content_frame,
            text="音频格式转换",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)

        # 格式选择
        format_frame = ctk.CTkFrame(self.content_frame)
        format_frame.pack(pady=20)

        ctk.CTkLabel(
            format_frame,
            text="目标格式:",
            font=ctk.CTkFont(size=16)
        ).pack(pady=10)

        self.audio_format_var = ctk.StringVar(value="mp3")
        formats = ["mp3", "wav", "aac", "flac", "ogg"]

        format_grid = ctk.CTkFrame(format_frame)
        format_grid.pack(pady=10)

        for i, fmt in enumerate(formats):
            radio = ctk.CTkRadioButton(
                format_grid,
                text=fmt.upper(),
                variable=self.audio_format_var,
                value=fmt
            )
            radio.grid(row=i // 3, column=i % 3, padx=15, pady=5)

        # 转换按钮
        convert_btn = ctk.CTkButton(
            self.content_frame,
            text="开始转换",
            command=self.convert_audio_format,
            width=200,
            height=40,
            font=ctk.CTkFont(size=16)
        )
        convert_btn.pack(pady=30)

    def show_error_screen(self, message: str):
        """显示错误提示界面"""
        error_label = ctk.CTkLabel(
            self.content_frame,
            text=message,
            font=ctk.CTkFont(size=18),
            text_color="red"
        )
        error_label.pack(pady=50)

        select_btn = ctk.CTkButton(
            self.content_frame,
            text="选择文件",
            command=self.select_file,
            width=200,
            height=40
        )
        select_btn.pack(pady=20)

    def create_status_bar(self):
        """创建状态栏"""
        status_frame = ctk.CTkFrame(self)
        status_frame.pack(fill="x", padx=0, pady=0)

        self.status_label = ctk.CTkLabel(
            status_frame,
            text="就绪",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(side="left", padx=10, pady=5)

        self.progress_bar = ctk.CTkProgressBar(status_frame, width=300)
        self.progress_bar.pack(side="right", padx=10, pady=5)
        self.progress_bar.set(0)

    def select_file(self):
        """选择文件"""
        file_path = filedialog.askopenfilename(
            title="选择文件",
            filetypes=[
                ("视频文件", "*.mp4 *.avi *.mov *.mkv *.webm *.flv"),
                ("音频文件", "*.mp3 *.wav *.aac *.flac *.ogg"),
                ("所有文件", "*.*")
            ]
        )

        if file_path:
            self.input_file = file_path
            file_name = Path(file_path).name
            self.file_label.configure(text=f"已选择: {file_name}")
            self.status_label.configure(text=f"已选择文件: {file_name}")

    def load_video_info(self):
        """加载并显示视频信息"""
        if not self.input_file or not self.processor:
            return

        try:
            self.status_label.configure(text="正在获取文件信息...")
            info = self.processor.get_video_info(self.input_file)

            # 格式化显示信息
            info_text = f"""文件: {Path(self.input_file).name}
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
            self.status_label.configure(text="就绪")

        except Exception as e:
            self.show_error(f"获取文件信息失败: {str(e)}")
            self.info_text.delete("1.0", "end")
            self.info_text.insert("1.0", f"错误: {str(e)}")

    def convert_format(self):
        """转换视频格式"""
        if not self.input_file:
            self.show_error("请先选择视频文件")
            return

        if not self.processor:
            self.show_error("视频处理器未初始化")
            return

        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            defaultextension=f".{self.format_var.get()}",
            filetypes=[(f"{self.format_var.get().upper()} 文件",
                        f"*.{self.format_var.get()}")]
        )

        if not output_path:
            return

        # 在后台线程中执行转换
        thread = threading.Thread(
            target=self._convert_format_thread,
            args=(output_path,),
            daemon=True
        )
        thread.start()

    def _convert_format_thread(self, output_path: str):
        """格式转换线程"""
        try:
            self.status_label.configure(text="正在转换格式...")
            self.progress_bar.set(0.5)

            success = self.processor.convert_format(
                self.input_file,
                output_path,
                self.format_var.get()
            )

            if success:
                self.progress_bar.set(1.0)
                self.status_label.configure(text=f"转换完成！已保存到: {output_path}")
                self.show_success("格式转换成功！")
            else:
                raise Exception("转换失败")

        except Exception as e:
            self.show_error(f"转换失败: {str(e)}")
        finally:
            self.progress_bar.set(0)

    def compress_video(self):
        """压缩视频"""
        if not self.input_file:
            self.show_error("请先选择视频文件")
            return

        if not self.processor:
            self.show_error("视频处理器未初始化")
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
            args=(output_path,),
            daemon=True
        )
        thread.start()

    def _compress_video_thread(self, output_path: str):
        """视频压缩线程"""
        try:
            self.status_label.configure(text="正在压缩视频...")
            self.progress_bar.set(0.5)

            success = self.processor.compress_video(
                self.input_file,
                output_path,
                self.quality_var.get()
            )

            if success:
                self.progress_bar.set(1.0)
                self.status_label.configure(text=f"压缩完成！已保存到: {output_path}")
                self.show_success("视频压缩成功！")
            else:
                raise Exception("压缩失败")

        except Exception as e:
            self.show_error(f"压缩失败: {str(e)}")
        finally:
            self.progress_bar.set(0)

    def convert_audio_format(self):
        """转换音频格式"""
        if not self.input_file:
            self.show_error("请先选择文件")
            return

        if not self.processor:
            self.show_error("处理器未初始化")
            return

        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            defaultextension=f".{self.audio_format_var.get()}",
            filetypes=[(f"{self.audio_format_var.get().upper()} 文件",
                        f"*.{self.audio_format_var.get()}")]
        )

        if not output_path:
            return

        # 在后台线程中执行转换
        thread = threading.Thread(
            target=self._convert_audio_format_thread,
            args=(output_path,),
            daemon=True
        )
        thread.start()

    def _convert_audio_format_thread(self, output_path: str):
        """音频格式转换线程"""
        try:
            self.status_label.configure(text="正在转换音频格式...")
            self.progress_bar.set(0.5)

            success = self.processor.convert_audio_format(
                self.input_file,
                output_path,
                self.audio_format_var.get()
            )

            if success:
                self.progress_bar.set(1.0)
                self.status_label.configure(text=f"转换完成！已保存到: {output_path}")
                self.show_success("音频格式转换成功！")
            else:
                raise Exception("转换失败")

        except Exception as e:
            self.show_error(f"转换失败: {str(e)}")
        finally:
            self.progress_bar.set(0)

    def compress_audio(self):
        """压缩音频"""
        if not self.input_file:
            self.show_error("请先选择文件")
            return

        if not self.processor:
            self.show_error("处理器未初始化")
            return

        # 选择输出文件
        output_path = filedialog.asksaveasfilename(
            title="保存为",
            defaultextension=".mp3",
            filetypes=[("MP3 文件", "*.mp3")]
        )

        if not output_path:
            return

        # 在后台线程中执行压缩
        thread = threading.Thread(
            target=self._compress_audio_thread,
            args=(output_path,),
            daemon=True
        )
        thread.start()

    def _compress_audio_thread(self, output_path: str):
        """音频压缩线程"""
        try:
            self.status_label.configure(text="正在压缩音频...")
            self.progress_bar.set(0.5)

            success = self.processor.compress_audio(
                self.input_file,
                output_path,
                self.audio_quality_var.get()
            )

            if success:
                self.progress_bar.set(1.0)
                self.status_label.configure(text=f"压缩完成！已保存到: {output_path}")
                self.show_success("音频压缩成功！")
            else:
                raise Exception("压缩失败")

        except Exception as e:
            self.show_error(f"压缩失败: {str(e)}")
        finally:
            self.progress_bar.set(0)

    def show_error(self, message: str):
        """显示错误消息"""
        self.status_label.configure(text=f"错误: {message}")
        print(f"错误: {message}")

    def show_success(self, message: str):
        """显示成功消息"""
        self.status_label.configure(text=message)
        print(f"成功: {message}")


def main():
    """主函数"""
    app = VideoEditorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
