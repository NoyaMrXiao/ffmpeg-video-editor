"""
py2app 自定义设置
用于修复 Tcl/Tk 相关问题
"""
from py2app.recipes import tkinter

# 重写 tkinter recipe 的 check 函数，跳过版本检查
_original_check = tkinter.check

def _patched_check(mf):
    """跳过 tkinter 版本检查的补丁函数"""
    try:
        return _original_check(mf)
    except Exception as e:
        # 如果版本检查失败，仍然继续
        print(f"警告: tkinter 版本检查失败: {e}")
        print("继续打包，将在运行时处理 tkinter...")
        return None

# 应用补丁
tkinter.check = _patched_check

