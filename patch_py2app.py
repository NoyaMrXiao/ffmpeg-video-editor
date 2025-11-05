"""
临时补丁：修改 py2app 的代码签名函数以跳过签名错误
"""
import py2app.util

# 保存原始函数
_original_codesign_adhoc = py2app.util.codesign_adhoc

def _patched_codesign_adhoc(bundle):
    """修改后的代码签名函数，在签名失败时只打印警告而不抛出异常"""
    try:
        return _original_codesign_adhoc(bundle)
    except RuntimeError as e:
        if "Cannot sign bundle" in str(e):
            print(f"⚠️  警告: 代码签名失败，跳过签名: {e}")
            print("   应用将作为未签名应用打包，用户首次运行时可能需要允许运行")
            return
        raise

# 应用补丁
py2app.util.codesign_adhoc = _patched_codesign_adhoc

