"""
导航栏组件
"""
import customtkinter as ctk
from typing import Optional


class NavigationBar:
    """导航栏组件"""
    
    def __init__(self, parent, on_menu_select):
        """
        初始化导航栏
        
        Args:
            parent: 父容器
            on_menu_select: 菜单选择回调函数
        """
        self.parent = parent
        self.on_menu_select = on_menu_select
        self.expanded_menu = None
        self.expanded_submenu_frame = None
        self.menu_buttons = {}  # 存储菜单按钮及其位置信息
        
        # 创建导航栏框架
        self.nav_frame = ctk.CTkFrame(parent)
        self.nav_frame.pack(fill="x", padx=0, pady=0)
        
        # 导航按钮容器
        self.nav_buttons_frame = ctk.CTkFrame(self.nav_frame)
        self.nav_buttons_frame.pack(fill="x", padx=10, pady=10)
        
        # 下拉菜单容器（使用绝对定位，不影响布局）
        # 初始创建时设置一个默认尺寸，后续会根据内容调整
        self.dropdown_frame = ctk.CTkFrame(
            parent, 
            fg_color=("gray90", "gray13"),
            width=200,
            height=50
        )
        # 初始隐藏，使用place布局
        
        # 创建菜单项
        self.video_menu = self.create_menu_item(
            "视频处理",
            ["视频压缩", "转格式"],
            lambda item: on_menu_select("video", item)
        )
        
        self.audio_menu = self.create_menu_item(
            "音频处理",
            ["音频压缩", "转格式"],
            lambda item: on_menu_select("audio", item)
        )
        
        self.image_menu = self.create_menu_item(
            "图片处理",
            ["图片压缩", "转格式", "调整大小"],
            lambda item: on_menu_select("image", item)
        )
        
        # 文件信息按钮
        self.info_btn = ctk.CTkButton(
            self.nav_buttons_frame,
            text="文件信息",
            command=lambda: on_menu_select("info", None),
            width=120,
            height=35
        )
        self.info_btn.pack(side="left", padx=5)
        
        # 存储所有菜单按钮引用
        self.all_menu_buttons = {
            'video': self.video_menu,
            'audio': self.audio_menu,
            'image': self.image_menu,
            'info': self.info_btn
        }
    
    def create_menu_item(self, menu_name, sub_items, callback):
        """创建带下拉菜单的导航项"""
        # 主菜单按钮
        menu_btn = ctk.CTkButton(
            self.nav_buttons_frame,
            text=menu_name + " ▼",
            command=lambda: self.toggle_menu(menu_name, sub_items, callback, menu_btn),
            width=120,
            height=35
        )
        menu_btn.pack(side="left", padx=5)
        
        # 存储菜单按钮信息
        self.menu_buttons[menu_name] = {
            'button': menu_btn,
            'sub_items': sub_items,
            'callback': callback
        }
        
        return menu_btn
    
    def toggle_menu(self, menu_name, sub_items, callback, menu_btn):
        """切换菜单展开/收起"""
        # 如果点击的是当前已展开的菜单，则收起
        if self.expanded_menu == menu_name and self.dropdown_frame.winfo_viewable():
            self.hide_dropdown()
        else:
            # 收起其他已展开的菜单
            if self.expanded_submenu_frame:
                self.hide_dropdown()
            
            # 计算按钮位置（相对于父窗口）
            menu_btn.update_idletasks()  # 确保按钮位置已更新
            
            # 获取按钮相对于父窗口的位置
            button_x = menu_btn.winfo_rootx() - self.parent.winfo_rootx()
            button_y = menu_btn.winfo_rooty() - self.parent.winfo_rooty() + menu_btn.winfo_height()
            
            # 计算下拉菜单尺寸
            dropdown_width = len(sub_items) * 120 + 20  # 每个按钮宽度 + 边距
            dropdown_height = 50  # 固定高度
            
            # 销毁旧的 dropdown_frame（如果存在）
            if self.dropdown_frame.winfo_exists():
                self.dropdown_frame.destroy()
            
            # 重新创建下拉框架，在构造函数中设置尺寸（CustomTkinter 要求）
            self.dropdown_frame = ctk.CTkFrame(
                self.parent, 
                fg_color=("gray90", "gray13"),
                width=dropdown_width,
                height=dropdown_height
            )
            
            # 创建子菜单框架
            self.expanded_submenu_frame = ctk.CTkFrame(self.dropdown_frame)
            self.expanded_submenu_frame.pack(fill="both", expand=True, padx=5, pady=5)
            
            # 创建子菜单项
            for item in sub_items:
                sub_btn = ctk.CTkButton(
                    self.expanded_submenu_frame,
                    text=item,
                    command=lambda i=item, cb=callback: self.on_submenu_click(i, cb),
                    width=110,
                    height=30,
                    fg_color="gray20",
                    hover_color="gray30"
                )
                sub_btn.pack(side="left", padx=5, pady=5)
            
            # 使用place布局显示下拉菜单（绝对定位，不影响其他布局）
            self.dropdown_frame.place(
                x=button_x,
                y=button_y
            )
            
            # 提升层级，确保显示在最上层
            self.dropdown_frame.lift()
            self.expanded_menu = menu_name
    
    def hide_dropdown(self):
        """隐藏下拉菜单"""
        if self.dropdown_frame:
            self.dropdown_frame.place_forget()
        self.expanded_submenu_frame = None
        self.expanded_menu = None
    
    def on_submenu_click(self, item_name, callback):
        """子菜单项点击事件"""
        # 收起菜单
        self.hide_dropdown()
        
        # 调用回调函数
        callback(item_name)
    
    def set_enabled(self, enabled: bool, file_type: Optional[str] = None):
        """
        启用/禁用导航菜单
        
        Args:
            enabled: 是否启用
            file_type: 文件类型 ('video', 'audio', 'image')，用于启用对应的菜单
        """
        if not enabled:
            # 禁用所有菜单
            for btn in self.all_menu_buttons.values():
                btn.configure(state="disabled")
        else:
            # 根据文件类型启用对应的菜单
            if file_type == 'video':
                self.all_menu_buttons['video'].configure(state="normal")
                self.all_menu_buttons['audio'].configure(state="disabled")
                self.all_menu_buttons['image'].configure(state="disabled")
            elif file_type == 'audio':
                self.all_menu_buttons['video'].configure(state="disabled")
                self.all_menu_buttons['audio'].configure(state="normal")
                self.all_menu_buttons['image'].configure(state="disabled")
            elif file_type == 'image':
                self.all_menu_buttons['video'].configure(state="disabled")
                self.all_menu_buttons['audio'].configure(state="disabled")
                self.all_menu_buttons['image'].configure(state="normal")
            
            # 文件信息按钮始终启用
            self.all_menu_buttons['info'].configure(state="normal")

